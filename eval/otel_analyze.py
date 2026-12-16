"""Where a check's wall time goes, from the OpenTelemetry spans the Kafka workers exported.

    engine/.venv/bin/python eval/otel_analyze.py <spans.jsonl>   # writes eval/results/otel.json
"""
import json, sys
from collections import defaultdict
from pathlib import Path

spans = [json.loads(l) for l in open(sys.argv[1])]
by_trace = defaultdict(list)
for s in spans:
    by_trace[s["trace_id"]].append(s)
phase = defaultdict(float)
check_total = 0.0
n = 0
for tid, ss in by_trace.items():
    check = [s for s in ss if s["name"] == "check"]
    if not check:
        continue
    n += 1
    check_total += (check[0]["end"] - check[0]["start"]) / 1e9
    for s in ss:
        if s["name"] in ("prepare", "startup", "harness_setup", "import", "run", "load_example", "classify", "publish"):
            phase[s["name"]] += (s["end"] - s["start"]) / 1e9
setup = phase["prepare"] + phase["startup"] + phase["harness_setup"] + phase["import"]
out = {"checks": n, "spans": len(spans), "total_s": check_total,
       "share": {k: v / check_total for k, v in sorted(phase.items(), key=lambda x: -x[1])},
       "environment_setup_share": setup / check_total, "example_run_share": phase["run"] / check_total}
out["unaccounted_share"] = 1 - sum(out["share"].values())
Path(__file__).resolve().parent.joinpath("results", "otel.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
