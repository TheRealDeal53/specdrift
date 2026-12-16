"""Summarize the real-library evaluation from the scan reports (eval/*/report.json).

    engine/.venv/bin/python eval/analyze.py            # writes eval/results.json + eval/results.md
    engine/.venv/bin/python eval/analyze.py --sample 40 # also prints a seeded audit sample

Everything here is computed from executed verdicts; nothing is hand-entered except the
audit judgments in eval/audit.json.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUITES = ["networkx", "numpy", "pandas"]
REGRESSION = {"BROKEN", "BEHAVIOR_CHANGE"}


def ident_tokens(code: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", code))


def cold_timing(name: str, examples: int, executions: int) -> dict:
    """Wall-clock of the first (uncached) scan, from eval/<suite>/scan-cold.log."""
    log = (ROOT / name / "scan-cold.log").read_text()
    wall = float(re.search(r"^real ([\d.]+)", log, re.M).group(1))
    exec_s = float(re.search(r"executed in ([\d.]+)s", log).group(1))
    return {"cold_wall_seconds": wall, "cold_execution_seconds": exec_s, "workers": 8,
            "examples_per_hour": round(examples / wall * 3600), "executions_per_hour": round(executions / wall * 3600)}


def linkage(report: dict) -> dict:
    """Which examples does each method tie to a changed (non-added) API symbol, and how
    many of those actually regressed? `resolver` = the AST symbol graph (direct uses, with
    import aliases, attribute chains and re-exports resolved to canonical names); `grep` =
    the changed symbol's leaf name appears as an identifier anywhere in the example."""
    changed = [c for c in report["api_changes"] if c["kind"] != "ADDED"]
    leaves = {c["symbol"].rsplit(".", 1)[-1] for c in changed}
    verdicts = {v["example_id"]: v for v in report["verdicts"]}
    code = {e["id"]: e["code"] for e in report["examples"]}
    flagged_resolver = {eid for eid, v in verdicts.items() if v.get("matched_symbols")}
    flagged_grep = {eid for eid, c in code.items() if ident_tokens(c) & leaves}
    regressed = {eid for eid, v in verdicts.items() if v["kind"] in REGRESSION}
    broken = {eid for eid, v in verdicts.items() if v["kind"] == "BROKEN"}

    def stats(flagged: set[str]) -> dict:
        return {
            "flagged": len(flagged),
            "precision_regression": round(len(flagged & regressed) / len(flagged), 4) if flagged else None,
            "recall_regression": round(len(flagged & regressed) / len(regressed), 4) if regressed else None,
            "recall_broken": round(len(flagged & broken) / len(broken), 4) if broken else None,
        }

    return {"resolver": stats(flagged_resolver), "grep": stats(flagged_grep),
            "broken_found_only_by_resolver": len((flagged_resolver - flagged_grep) & broken),
            "broken_found_only_by_grep": len((flagged_grep - flagged_resolver) & broken)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=0, help="print a seeded random sample of regressions to audit")
    ap.add_argument("--seed", type=int, default=20261213)
    args = ap.parse_args()

    results = {"suites": {}, "totals": Counter()}
    pool = []
    for name in SUITES:
        rp = ROOT / name / "report.json"
        if not rp.exists():
            print(f"missing {rp}", file=sys.stderr)
            continue
        r = json.loads(rp.read_text())
        s = r["summary"]
        corpus = json.loads((ROOT / name / "corpus.json").read_text())
        kinds = Counter(v["kind"] for v in r["verdicts"])
        repairs = Counter(x["status"] for x in r["repairs"])
        accepted_from = Counter(x["accepted"]["source"] for x in r["repairs"] if x.get("accepted"))
        executions = sum(len(v["old"]) + len(v["new"]) for v in r["verdicts"])
        entry = {
            "suite": r["suite"],
            "old_version": r["old"]["version"], "new_version": r["new"]["version"],
            "docstrings": corpus["docstrings"], "statements": corpus["statements"],
            "examples": s["examples"], "executions": executions,
            "verdicts": dict(kinds),
            "regressions": kinds["BROKEN"] + kinds["BEHAVIOR_CHANGE"],
            "flaky_or_env": kinds["FLAKY"] + kinds["ENV_FAILURE"] + kinds["TIMEOUT"],
            "api_changes": Counter(c["kind"] for c in r["api_changes"]),
            "repairs": dict(repairs), "accepted_from": dict(accepted_from),
            **cold_timing(name, s["examples"], executions),
            "linkage": linkage(r),
        }
        results["suites"][name] = entry
        for k in ("docstrings", "statements", "examples", "executions", "regressions", "flaky_or_env"):
            results["totals"][k] += entry[k]
        results["totals"]["broken"] += kinds["BROKEN"]
        results["totals"]["behavior_change"] += kinds["BEHAVIOR_CHANGE"]
        results["totals"]["verified_repairs"] += repairs.get("PENDING_REVIEW", 0)
        for v in r["verdicts"]:
            if v["kind"] in REGRESSION:
                ex = next(e for e in r["examples"] if e["id"] == v["example_id"])
                pool.append({"suite": name, "id": v["example_id"], "kind": v["kind"], "reason": v["reason"],
                             "code": ex["code"]})

    results["totals"] = dict(results["totals"])
    audit_path = ROOT / "audit.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        judged = [a for a in audit["items"] if a.get("genuine") is not None]
        results["audit"] = {"sampled": len(judged), "genuine": sum(1 for a in judged if a["genuine"]),
                            "seed": audit.get("seed"), "by": audit.get("by")}
    (ROOT / "results.json").write_text(json.dumps(results, indent=1, default=dict))
    print(json.dumps(results, indent=1, default=dict))

    if args.sample:
        rng = random.Random(args.seed)
        for item in rng.sample(pool, min(args.sample, len(pool))):
            print("=" * 100)
            print(item["suite"], item["kind"], item["id"])
            print(item["reason"][:400])
            print(item["code"][:900])
    return 0


if __name__ == "__main__":
    sys.exit(main())
