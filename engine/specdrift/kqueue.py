"""Kafka work queue for checks: producers enqueue one message per example, workers verify.

Delivery is at-least-once: a worker commits its offset only after the verdict is published,
so a crash replays the message. Consumers are idempotent: the first worker to finish a job
claims `specdrift:done:<job>` in Redis with SET NX; a duplicate delivery finds the key and only
commits. Publishing the verdict happens before the claim is committed in the log, so a crash
between the two can at worst publish a verdict twice, which the results reader de-duplicates.

    python -m specdrift.kqueue enqueue eval/numpy/suite.toml --limit 400
    python -m specdrift.kqueue work --workers 8
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import tempfile
import time
import uuid
from pathlib import Path

BROKER = os.environ.get("SPECDRIFT_KAFKA", "127.0.0.1:59092")
REDIS = os.environ.get("SPECDRIFT_REDIS", "redis://localhost:56379/2")
JOBS, RESULTS = "specdrift.checks", "specdrift.verdicts"


def enqueue(suite: str, limit: int | None, run: str, duplicate_every: int = 0) -> int:
    from confluent_kafka import Producer
    from .config import SuiteConfig
    from .pipeline import Pipeline
    p = Pipeline(SuiteConfig.load(suite)).prepare()
    prod = Producer({"bootstrap.servers": BROKER, "enable.idempotence": True, "linger.ms": 5})
    n = 0
    for i, e in enumerate(p.examples[:limit]):
        msg = json.dumps({"job": f"{run}:{e.id}", "suite": str(Path(suite).resolve()), "example": e.id,
                          "enqueued": time.time()})
        prod.produce(JOBS, key=e.id, value=msg)
        n += 1
        if duplicate_every and i % duplicate_every == 0:   # simulate a producer retry delivering twice
            prod.produce(JOBS, key=e.id, value=msg)
            n += 1
    prod.flush()
    return n


def enqueue_raw(suite: str, limit: int | None, run: str, duplicate_every: int = 0) -> int:
    """Self-contained jobs for the Go worker: code and interpreter paths travel in the message."""
    from confluent_kafka import Producer
    from .config import SuiteConfig
    from .pipeline import Pipeline
    cfg = SuiteConfig.load(suite)
    p = Pipeline(cfg).prepare()
    prod = Producer({"bootstrap.servers": BROKER, "enable.idempotence": True, "linger.ms": 5})
    n = 0
    for i, e in enumerate(p.examples[:limit]):
        msg = json.dumps({"job": f"{run}:{e.id}", "example": e.id, "code": e.code, "suite": str(Path(suite).resolve()),
                          "python": {s: str(env.python) for s, env in p.envs.items()},
                          "repeats": cfg.repeats, "timeout_s": cfg.timeout_s, "enqueued": time.time()})
        for _ in range(2 if duplicate_every and i % duplicate_every == 0 else 1):
            prod.produce("specdrift.jobs", key=e.id, value=msg)
            n += 1
    prod.flush()
    return n


def classify_stream(suite: str, expect: int, idle_exit_s: float = 30) -> dict:
    """Read raw executions from the Go workers, group by job, classify with the Python verdict rules."""
    from confluent_kafka import Consumer
    from .config import SuiteConfig
    from .models import ExecResult
    from .pipeline import Pipeline
    from .verdict import classify
    by_id = {e.id: e for e in Pipeline(SuiteConfig.load(suite)).prepare().examples}
    cons = Consumer({"bootstrap.servers": BROKER, "group.id": f"specdrift-classify-{uuid.uuid4().hex[:6]}",
                     "auto.offset.reset": "earliest", "enable.auto.commit": True})
    cons.subscribe(["specdrift.executions"])
    runs: dict[str, dict] = {}
    verdicts: dict[str, str] = {}
    last = time.time()
    while len(verdicts) < expect and time.time() - last < idle_exit_s:
        m = cons.poll(1.0)
        if m is None or m.error():
            continue
        last = time.time()
        x = json.loads(m.value())
        d = x.get("result") or {"status": x["status"]}
        res = ExecResult(d.get("status", x["status"]), x["wall_s"], x.get("stdout", ""), "", d.get("exc_type"),
                         d.get("exc_message"), d.get("exc_line"), d.get("observations", []))
        slot = runs.setdefault(x["job"], {})
        slot[(x["side"], x["repeat"])] = res        # duplicates overwrite: idempotent
        if len(slot) == 4 and x["job"] not in verdicts:
            ex = by_id[x["job"].split(":", 1)[1]]
            v = classify(ex, [slot[("old", 0)], slot[("old", 1)]], [slot[("new", 0)], slot[("new", 1)]])
            verdicts[x["job"]] = v.kind.value
    cons.close()
    return verdicts


def work(worker_id: str, idle_exit_s: float, trace_file: Path | None, otlp: str | None) -> dict:
    import redis
    from confluent_kafka import Consumer, Producer
    from .config import SuiteConfig
    from .pipeline import Pipeline
    from .store import Store
    from . import tracing

    tracing.setup(f"specdrift-worker", trace_file, otlp)
    tracer = tracing.trace.get_tracer("specdrift.worker")
    r = redis.Redis.from_url(REDIS)
    cons = Consumer({"bootstrap.servers": BROKER, "group.id": "specdrift-workers", "enable.auto.commit": False,
                     "auto.offset.reset": "earliest", "max.poll.interval.ms": 600000})
    cons.subscribe([JOBS])
    prod = Producer({"bootstrap.servers": BROKER, "enable.idempotence": True})
    pipes: dict[str, Pipeline] = {}
    stats = {"worker": worker_id, "processed": 0, "duplicates_skipped": 0, "queue_wait_s": []}
    last = time.time()
    stop = {"flag": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(flag=True))
    while not stop["flag"]:
        msg = cons.poll(1.0)
        if msg is None:
            if time.time() - last > idle_exit_s:
                break
            continue
        if msg.error():
            continue
        last = time.time()
        job = json.loads(msg.value())
        if r.exists(f"specdrift:done:{job['job']}"):
            stats["duplicates_skipped"] += 1
            cons.commit(msg, asynchronous=False)
            continue
        stats["queue_wait_s"].append(time.time() - job["enqueued"])
        if job["suite"] not in pipes:
            cfg = SuiteConfig.load(job["suite"])
            # Uncached: a fresh execution store per worker, so every check really runs.
            pipes[job["suite"]] = Pipeline(cfg, store=Store(Path(tempfile.mkdtemp()) / "x.db"))
        pipe = pipes[job["suite"]]
        with tracer.start_as_current_span("check", attributes={"example": job["example"], "worker": worker_id}):
            with tracer.start_as_current_span("load_example"):
                ex = next(e for e in pipe.prepare().examples if e.id == job["example"])
            with tracer.start_as_current_span("verify"):
                runs = []
                for side in ("old", "new"):
                    for res in pipe.execute(ex, side):
                        tracing.record_execution(tracer, res, f"{side}")
                        runs.append(res)
            with tracer.start_as_current_span("classify"):
                from .verdict import classify
                v = classify(ex, runs[:len(runs) // 2], runs[len(runs) // 2:])
            with tracer.start_as_current_span("publish"):
                prod.produce(RESULTS, key=job["job"], value=json.dumps({"job": job["job"], "verdict": v.kind.value,
                                                                         "worker": worker_id, "done": time.time()}))
                prod.flush()
        if r.set(f"specdrift:done:{job['job']}", worker_id, nx=True, ex=86400):
            stats["processed"] += 1
        else:
            stats["duplicates_skipped"] += 1   # another worker finished the same job first
        cons.commit(msg, asynchronous=False)
    cons.close()
    tracing.trace.get_tracer_provider().shutdown()
    return stats


def main(argv=None):
    ap = argparse.ArgumentParser(prog="specdrift.kqueue")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("enqueue"); e.add_argument("suite"); e.add_argument("--limit", type=int)
    e.add_argument("--run", default=uuid.uuid4().hex[:8]); e.add_argument("--duplicate-every", type=int, default=0)
    er = sub.add_parser("enqueue-raw"); er.add_argument("suite"); er.add_argument("--limit", type=int)
    er.add_argument("--run", default=uuid.uuid4().hex[:8]); er.add_argument("--duplicate-every", type=int, default=0)
    c = sub.add_parser("classify"); c.add_argument("suite"); c.add_argument("--expect", type=int, required=True)
    c.add_argument("--out")
    w = sub.add_parser("work"); w.add_argument("--id", default=f"py-{os.getpid()}")
    w.add_argument("--idle-exit", type=float, default=20); w.add_argument("--trace-file")
    w.add_argument("--otlp")
    a = ap.parse_args(argv)
    if a.cmd == "enqueue-raw":
        print(json.dumps({"enqueued": enqueue_raw(a.suite, a.limit, a.run, a.duplicate_every), "run": a.run}))
        return
    if a.cmd == "classify":
        v = classify_stream(a.suite, a.expect)
        if a.out:
            Path(a.out).write_text(json.dumps(v))
        from collections import Counter
        print(json.dumps({"verdicts": len(v), "by_kind": Counter(v.values())}))
        return
    if a.cmd == "enqueue":
        print(json.dumps({"enqueued": enqueue(a.suite, a.limit, a.run, a.duplicate_every), "run": a.run}))
    else:
        s = work(a.id, a.idle_exit, Path(a.trace_file) if a.trace_file else None, a.otlp)
        w8 = s.pop("queue_wait_s")
        s["queue_wait_p95_s"] = sorted(w8)[int(0.95 * (len(w8) - 1))] if w8 else None
        print(json.dumps(s))


if __name__ == "__main__":
    main(sys.argv[1:])
