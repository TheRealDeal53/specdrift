"""Build the evidence data files behind the SpecDrift results page.

    engine/.venv/bin/python eval/build_evidence.py

Reads only what the evaluation produced: eval/<lib>/report.json (scan reports),
eval/<lib>/corpus.json, eval/<lib>/scan-cold.log (first, uncached scan), eval/results/ltr.json
(ranking metrics), eval/results.json (resolver vs grep) and eval/audit.json. Recall curves
are recomputed here with the same rankers and the same leave-one-library-out training.
Writes eval/evidence/*.json, each {"rows": [...], "meta": [...]}, with this script's text in
meta so every number can be traced to the code that produced it.
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "evidence"
LIBS = ["networkx", "numpy", "pandas"]
REG = {"BROKEN", "BEHAVIOR_CHANGE"}
RANKERS = ["random", "exact-symbol", "bm25", "dense", "hybrid", "learned"]
SELF = Path(__file__).read_text()


def meta(inputs: str) -> list[dict]:
    return [{"label": "build_evidence.py", "value": SELF, "type": "code", "lang": "python"},
            {"label": "Input", "value": inputs}]


def write(name: str, rows: list[dict], inputs: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta(inputs)}, ensure_ascii=False))
    print(f"{name}: {len(rows)} rows, {(OUT / f'{name}.json').stat().st_size // 1024} KB")


def category(kind: str, reason: str) -> str:
    if kind == "BROKEN":
        if "No module named" in reason:
            return "dependency no longer installed"
        if re.search(r"has no attribute|was removed|cannot import name", reason):
            return "removed or moved API"
        return "changed semantics raises"
    if re.search(r"datetime64\[|timedelta64\[|Timestamp\(", reason):
        return "datetime/timedelta resolution"
    if re.search(r"dtype: str|dtype='str'|, str\)|\bstr\b", reason):
        return "default string dtype"
    if "<class '" in reason:
        return "class module path in repr"
    return "value or structure change"


def first_difference(o: dict, n: dict) -> tuple[str, str]:
    """The first value that differs between the old and new run, as each printed it."""
    if n["status"] != "ok":
        return (o["stdout"][-300:] or "(ran without error)",
                f"{n['exc_type']} at line {n['exc_line']}: {n['exc_message']}"[:600])
    for (lo, vo), (_, vn) in zip(o["observations"], n["observations"]):
        if vo != vn:
            return f"line {lo}: {vo}"[:600], f"line {lo}: {vn}"[:600]
    if o["stdout"] != n["stdout"]:
        return o["stdout"][:600], n["stdout"][:600]
    return str(o["observations"])[:600], str(n["observations"])[:600]


def main() -> int:
    reports = {l: json.loads((ROOT / l / "report.json").read_text()) for l in LIBS}
    results = json.loads((ROOT / "results.json").read_text())

    libraries, regressions, repairs = [], [], []
    for l, r in reports.items():
        kinds = [v["kind"] for v in r["verdicts"]]
        count = lambda *ks: sum(1 for k in kinds if k in ks)  # noqa: E731
        corpus = json.loads((ROOT / l / "corpus.json").read_text())
        cold = (ROOT / l / "scan-cold.log").read_text()
        wall = float(re.search(r"^real ([\d.]+)", cold, re.M).group(1))
        executions = sum(len(v["old"]) + len(v["new"]) for v in r["verdicts"])
        verified = [x for x in r["repairs"] if x["status"] == "PENDING_REVIEW"]
        libraries.append({
            "library": l, "release_pair": f"{l} {r['old']['version']} → {r['new']['version']}",
            "old_version": r["old"]["version"], "new_version": r["new"]["version"],
            "examples": len(r["verdicts"]), "statements": corpus["statements"], "executions": executions,
            "api_changes": sum(1 for c in r["api_changes"] if c["kind"] != "ADDED"),
            "broken": count("BROKEN"), "behavior_change": count("BEHAVIOR_CHANGE"),
            "regressions": count("BROKEN", "BEHAVIOR_CHANGE"), "cosmetic": count("COSMETIC_CHANGE"),
            "flaky": count("FLAKY"), "env_or_preexisting": count("ENV_FAILURE", "PREEXISTING_FAILURE", "TIMEOUT"),
            "passed": count("PASS", "FIXED"), "verified_repairs": len(verified),
            "cold_scan_seconds": wall, "workers": 8,
            "examples_per_hour": round(len(r["verdicts"]) / wall * 3600),
            "executions_per_hour": round(executions / wall * 3600),
        })
        code = {e["id"]: e["code"] for e in r["examples"]}
        for v in r["verdicts"]:
            if v["kind"] not in REG:
                continue
            was, now = first_difference(v["old"][0], v["new"][0])
            regressions.append({"id": v["example_id"], "library": l, "kind": v["kind"],
                                "category": category(v["kind"], v["reason"]), "reason": v["reason"][:400],
                                "old_release": was, "new_release": now, "code": code[v["example_id"]][:1500]})
        for x in verified:
            a = x["accepted"]
            repairs.append({"id": x["example_id"], "library": l, "change": a["rationale"],
                            "check": a["reasons"][-1], "diff": a["diff"][:3000]})

    ltr = json.loads((ROOT / "results" / "ltr.json").read_text())
    ranking = []
    for s in ltr["suites"]:
        lib = s["suite"].split()[0]
        for label, d in s["labels"].items():
            for name, m in d["rankers"].items():
                ranking.append({"key": f"{lib}|{label}|{name}", "library": lib, "label": label, "ranker": name,
                                "relevant": d["relevant"], "ap": round(m["ap"], 3),
                                "exec_share_90": m["exec_share_for_90%"], "exec_share_95": m["exec_share_for_95%"],
                                "exec_pct_90": round(m["exec_share_for_90%"] * 100),
                                "exec_pct_95": round(m["exec_share_for_95%"] * 100),
                                "recall_at_25pct_time": round(m["recall@25%time"], 3)})

    linkage = []
    for l in LIBS:
        lk = results["suites"][l]["linkage"]
        for method in ("resolver", "grep"):
            st = lk[method]
            linkage.append({"key": f"{l}|{method}", "library": l,
                            "method": "AST symbol resolver" if method == "resolver" else "name grep",
                            "flagged": st["flagged"], "precision_pct": round(st["precision_regression"] * 100),
                            "crash_recall_pct": round(st["recall_broken"] * 100)})

    audit = json.loads((ROOT / "audit.json").read_text())
    audit_rows = [{"id": i["id"], "library": i["suite"], "kind": i["kind"], "category": i["category"],
                   "genuine": "yes" if i["genuine"] else "no", "reason": i["reason"][:300]} for i in audit["items"]]

    write("libraries", libraries, "eval/<lib>/report.json, eval/<lib>/corpus.json, eval/<lib>/scan-cold.log")
    write("regressions", regressions, "eval/<lib>/report.json: every BROKEN and BEHAVIOR_CHANGE verdict")
    write("repairs", repairs, "eval/<lib>/report.json: every repair with status PENDING_REVIEW (verified)")
    write("ranking", ranking, "eval/results/ltr.json (specdrift ltr, leave-one-library-out)")
    write("linkage", linkage, "eval/results.json (eval/analyze.py linkage)")
    write("audit", audit_rows, f"eval/audit.json — {audit['by']}; seed {audit['seed']} from {audit['population']} regressions")
    write("curves", curves(), "recomputed from eval/<lib>/suite.toml with engine/specdrift/ltr_eval.py rankers")
    return 0


def curves() -> list[dict]:
    """Recall of crashes / of all regressions after running the first x% of examples in each
    ranker's order. Random is the mean of 20 seeds; learned is trained on the other two libraries."""
    sys.path.insert(0, str(REPO / "engine"))
    from specdrift.ltr_eval import SuiteData
    from specdrift.ranking.learned import LearnedRanker, LogisticModel
    from specdrift.ranking.rankers import build_ranker

    suites = [SuiteData(ROOT / l / "suite.toml") for l in LIBS]
    grid = [i / 100 for i in range(101)]
    rows = []
    for lib, held in zip(LIBS, suites):
        n = len(held.kinds)
        for label in ("broken", "regression"):
            rel = held.labels[label]
            train = [s for s in suites if s is not held]
            model = LogisticModel.fit([s.features[e] for s in train for e in s.kinds],
                                      [int(e in s.labels[label]) for s in train for e in s.kinds])
            orders = {name: [build_ranker(name).rank(held.inp).order] for name in RANKERS[1:-1]}
            orders["random"] = [build_ranker("random", s).rank(held.inp).order for s in range(20)]
            orders["learned"] = [LearnedRanker(model).rank(held.inp).order]
            for name in RANKERS:
                curves_ = []
                for order in orders[name]:
                    found, cum = 0, [0]
                    for e in order:
                        found += e in rel
                        cum.append(found)
                    curves_.append([cum[int(x * n)] / len(rel) for x in grid])
                for i, x in enumerate(grid):
                    rows.append({"library": lib, "label": label, "ranker": name, "share_run": round(x, 2),
                                 "recall": round(statistics.mean(c[i] for c in curves_), 4)})
    return rows


if __name__ == "__main__":
    sys.exit(main())
