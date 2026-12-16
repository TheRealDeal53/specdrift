"""Verdicts and queue wait for a Go-worker run, read back from the executions topic.

    engine/.venv/bin/python eval/k8s_analyze.py --run k8s1 --suite eval/numpy/suite.toml
"""
import argparse, json, sys, time, uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "engine"))
from confluent_kafka import Consumer  # noqa: E402
from specdrift.config import SuiteConfig  # noqa: E402
from specdrift.models import ExecResult  # noqa: E402
from specdrift.pipeline import Pipeline  # noqa: E402
from specdrift.verdict import classify  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--suite", required=True)
ap.add_argument("--out"); a = ap.parse_args()
suite = Path(a.suite)
by_id = {e.id: e for e in Pipeline(SuiteConfig.load(suite)).prepare().examples}
report = {v["example_id"]: v["kind"] for v in json.loads((suite.parent / "report.json").read_text())["verdicts"]}
c = Consumer({"bootstrap.servers": "127.0.0.1:59092", "group.id": f"an-{uuid.uuid4().hex[:6]}", "auto.offset.reset": "earliest"})
c.subscribe(["specdrift.executions"])
runs, meta, last = {}, {}, time.time()
while time.time() - last < 15:
    m = c.poll(1.0)
    if m is None or m.error():
        continue
    last = time.time()
    x = json.loads(m.value())
    if not x["job"].startswith(a.run + ":"):
        continue
    d = x.get("result") or {"status": x["status"]}
    runs.setdefault(x["job"], {})[(x["side"], x["repeat"])] = ExecResult(d.get("status", x["status"]), x["wall_s"], x.get("stdout", ""), "",
        d.get("exc_type"), d.get("exc_message"), d.get("exc_line"), d.get("observations", []))
    meta[x["job"]] = (x["started"] - x["enqueued"], x["worker"])
c.close()
verdicts = {}
for job, s in runs.items():
    if len(s) == 4:
        eid = job.split(":", 1)[1]
        verdicts[eid] = classify(by_id[eid], [s[("old", 0)], s[("old", 1)]], [s[("new", 0)], s[("new", 1)]]).kind.value
waits = sorted(w for w, _ in meta.values())
agree = sum(1 for e, k in verdicts.items() if report.get(e) == k)
out = {"jobs": len(runs), "complete": len(verdicts), "by_kind": Counter(verdicts.values()),
       "agree_with_python_scan": agree, "disagree": [(e, k, report.get(e)) for e, k in verdicts.items() if report.get(e) != k][:10],
       "queue_wait_s": {"p50": waits[len(waits) // 2], "p95": waits[int(0.95 * (len(waits) - 1))], "max": waits[-1]},
       "workers": len({w for _, w in meta.values()})}
print(json.dumps(out, indent=1, default=str))
if a.out:
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
