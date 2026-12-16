"""Run the local-model repair agent on every crash the deterministic rules could not fix.

    engine/.venv/bin/python eval/agent_run.py [--model qwen2.5:7b]   # writes eval/results/agent.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "engine"))
from specdrift.config import SuiteConfig  # noqa: E402
from specdrift.models import VerdictKind  # noqa: E402
from specdrift.pipeline import Pipeline  # noqa: E402
from specdrift.repair.agent import RepairAgent  # noqa: E402
from specdrift.repair.local_llm import LangChainOllamaProposer  # noqa: E402
from specdrift.repair.verifier import RepairVerifier  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--fallback", default="qwen2.5-coder:1.5b")
    args = ap.parse_args()
    llm = LangChainOllamaProposer(args.model, args.fallback)
    rows_path = ROOT / "results" / "agent_rows.jsonl"   # resumable: one line per finished example
    rows = [json.loads(l) for l in rows_path.read_text().splitlines()] if rows_path.exists() else []
    done = {r["example"] for r in rows}
    t_start = time.time()
    for lib in ["networkx", "numpy", "pandas"]:
        pipe = Pipeline(SuiteConfig.load(ROOT / lib / "suite.toml"))
        p = pipe.prepare()
        report = json.loads((ROOT / lib / "report.json").read_text())
        broken = [v["example_id"] for v in report["verdicts"] if v["kind"] == "BROKEN"]
        by_id = {e.id: e for e in p.examples}
        rules = RepairAgent(RepairVerifier(pipe.sandbox, p.envs["new"]), p.changes, p.index, p.surfaces, p.examples)
        withllm = RepairAgent(RepairVerifier(pipe.sandbox, p.envs["new"]), p.changes, p.index, p.surfaces, p.examples, llm=llm)
        withllm.proposers = []          # rules already tried; the model only sees what they left
        for eid in broken:
            if eid in done:
                continue
            ex = by_id[eid]
            v = pipe.verify_example(ex)
            if v.kind != VerdictKind.BROKEN:
                continue
            if rules.repair(ex, v).status == "PENDING_REVIEW":
                continue
            t0 = time.time()
            r = withllm.repair(ex, v).to_dict()
            o = r["llm"]
            row = {"lib": lib, "example": eid, "status": r["status"], "seconds": round(time.time() - t0, 1),
                   **{k: o[k] for k in ("turns", "tool_patches", "text_fallback_patches", "bad_tool_calls")}, "agent_status": o["status"],
                   "accepted_code": r["accepted"]["code"] if r["accepted"] else None,
                   "original_code": ex.code, "error": v.new[0].exc_message[:200]}
            rows.append(row)
            with rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            print(f"{lib} {eid}: {r['status']} ({row['seconds']}s, tool={row['tool_patches']}, text={row['text_fallback_patches']}, bad={row['bad_tool_calls']})", flush=True)
    acc = [r for r in rows if r["status"] == "PENDING_REVIEW"]
    no_tool = [r for r in rows if r["tool_patches"] == 0]
    recovered = [r for r in no_tool if r["text_fallback_patches"] > 0]
    summary = {"model": args.model, "fallback_model": args.fallback, "attempted": len(rows), "accepted": len(acc),
               "runs_with_no_tool_patch": len(no_tool), "recovered_by_text_fallback": len(recovered),
               "accepted_via_text_fallback": sum(1 for r in recovered if r["status"] == "PENDING_REVIEW"),
               "seconds_per_accepted": round(sum(r["seconds"] for r in rows) / max(len(acc), 1), 1),
               "tokens": llm.usage, "cost_usd": 0.0}
    (ROOT / "results" / "agent.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
