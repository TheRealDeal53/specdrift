"""Queue-driven autoscaler for the Go workers (the KEDA pattern, in 60 lines).

Every few seconds: read the consumer group's lag on specdrift.jobs, set replicas to
ceil(lag / target_per_pod) within [min, max], and scale down only after the lag has stayed
below the current capacity for a stabilization window, so pods are not thrashed.

    engine/.venv/bin/python deploy/autoscaler.py --log eval/results/k8s_timeline.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import time

from confluent_kafka import Consumer, TopicPartition


def lag(broker: str, group: str, topic: str) -> int:
    c = Consumer({"bootstrap.servers": broker, "group.id": group, "enable.auto.commit": False})
    try:
        parts = [TopicPartition(topic, p) for p in c.list_topics(topic, timeout=10).topics[topic].partitions]
        total = 0
        for tp in c.committed(parts, timeout=10):
            lo, hi = c.get_watermark_offsets(tp, timeout=10)
            total += hi - (tp.offset if tp.offset >= 0 else lo)
        return total
    finally:
        c.close()


def kubectl(*args) -> str:
    return subprocess.run(["kubectl", "--context", "kind-specdrift", *args], capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--broker", default="127.0.0.1:59092")
    ap.add_argument("--group", default="specdrift-go-workers")
    ap.add_argument("--topic", default="specdrift.jobs")
    ap.add_argument("--deployment", default="specdrift-go-worker")
    ap.add_argument("--target-per-pod", type=int, default=25)
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--max", type=int, default=8)
    ap.add_argument("--interval", type=float, default=5)
    ap.add_argument("--stabilize", type=float, default=30)
    ap.add_argument("--stop-after-idle", type=float, default=0, help="exit after this long at min replicas with no lag")
    ap.add_argument("--log")
    a = ap.parse_args()
    current = int(kubectl("get", "deploy", a.deployment, "-o", "jsonpath={.spec.replicas}") or a.min)
    low_since, idle_since = None, None
    while True:
        l = lag(a.broker, a.group, a.topic)
        want = max(a.min, min(a.max, math.ceil(l / a.target_per_pod)))
        now = time.time()
        if want > current:
            current = want
            kubectl("scale", "deploy", a.deployment, f"--replicas={current}")
            low_since = None
        elif want < current:
            low_since = low_since or now
            if now - low_since >= a.stabilize:
                current = want
                kubectl("scale", "deploy", a.deployment, f"--replicas={current}")
                low_since = None
        else:
            low_since = None
        ready = kubectl("get", "deploy", a.deployment, "-o", "jsonpath={.status.readyReplicas}") or "0"
        row = {"t": now, "lag": l, "replicas": current, "ready": int(ready)}
        if a.log:
            with open(a.log, "a") as fh:
                fh.write(json.dumps(row) + "\n")
        print(row, flush=True)
        idle_since = (idle_since or now) if (l == 0 and current == a.min) else None
        if a.stop_after_idle and idle_since and now - idle_since >= a.stop_after_idle:
            break
        time.sleep(a.interval)


if __name__ == "__main__":
    main()
