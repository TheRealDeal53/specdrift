"""Ranking benchmark: verified regressions found per second of execution.

1. Oracle pass: execute every example on both releases (cached by execution key) to get
   ground-truth verdicts and per-example execution cost.
2. Rank with each strategy and replay the oracle costs in ranked order under fixed time
   budgets. Ground truth is "the full run says BROKEN or BEHAVIOR_CHANGE", so retrieval
   relevance is never confused with actual failure.
3. Random ranking is averaged over many seeds.
"""

from __future__ import annotations

import statistics
from pathlib import Path

from .evaluate import ndcg_at_k, recall_at_budget, time_to_recall
from .models import VerdictKind
from .pipeline import Pipeline

DEFAULT_RANKERS = ("random", "exact-symbol", "bm25", "dense", "hybrid")
DEFAULT_FRACTIONS = (0.1, 0.25, 0.5)


def run_bench(pipe: Pipeline, rankers=DEFAULT_RANKERS, fractions=DEFAULT_FRACTIONS, random_seeds: int = 50,
              k: int = 10) -> dict:
    p = pipe.prepare()
    oracle = {e.id: pipe.verify_example(e) for e in p.examples}
    cost = {eid: sum(r.duration_s for r in v.old + v.new) for eid, v in oracle.items()}
    relevant = {eid for eid, v in oracle.items() if v.kind.is_regression}
    relevance = {eid: (1.0 if eid in relevant else 0.0) for eid in oracle}
    total = sum(cost.values())
    budgets = [round(total * f, 4) for f in fractions]

    results = []
    for name in rankers:
        seeds = range(random_seeds) if name == "random" else [0]
        per_seed = []
        for seed in seeds:
            order = pipe.rank(name, seed=seed).order
            per_seed.append({
                "ndcg": ndcg_at_k(order, relevance, k),
                "recall": [recall_at_budget(order, cost, relevant, b)["recall"] for b in budgets],
                "t_full": time_to_recall(order, cost, relevant, 1.0),
                "order": order,
            })
        results.append({
            "ranker": pipe.rank(name).__class__.__name__ and name,
            "runs": len(per_seed),
            f"ndcg@{k}": round(statistics.mean(r["ndcg"] for r in per_seed), 4),
            "recall_at_budget": {f"{int(f * 100)}%": round(statistics.mean(r["recall"][i] for r in per_seed), 4)
                                 for i, f in enumerate(fractions)},
            "seconds_to_full_recall": round(statistics.mean(r["t_full"] for r in per_seed if r["t_full"] is not None), 4),
            "fraction_of_time_to_full_recall": round(statistics.mean(
                r["t_full"] / total for r in per_seed if r["t_full"] is not None), 4) if total else None,
            "order": per_seed[0]["order"] if len(per_seed) == 1 else None,
        })
    return {
        "suite": pipe.cfg.name,
        "examples": len(oracle),
        "regressions": len(relevant),
        "total_execution_seconds": round(total, 4),
        "budgets_s": dict(zip([f"{int(f * 100)}%" for f in fractions], budgets)),
        "verdicts": {eid: v.kind.value for eid, v in oracle.items()},
        "results": results,
        "caveat": ("Single small fixture suite; numbers describe this suite only and are not a "
                   "general claim. Execution cost is wall-clock time measured on this machine."),
    }


def bench_markdown(b: dict) -> str:
    fr = list(b["budgets_s"].keys())
    lines = [
        f"# Ranking benchmark: {b['suite']}",
        "",
        f"{b['examples']} examples, {b['regressions']} verified regressions, "
        f"{b['total_execution_seconds']}s to execute everything.",
        "",
        "| ranker | NDCG@10 | " + " | ".join(f"recall @ {f} time" for f in fr) + " | time to 100% recall |",
        "|---|---|" + "---|" * len(fr) + "---|",
    ]
    for r in b["results"]:
        name = r["ranker"] + (f" (mean of {r['runs']} seeds)" if r["runs"] > 1 else "")
        lines.append(f"| {name} | {r['ndcg@10']:.3f} | " +
                     " | ".join(f"{r['recall_at_budget'][f]:.2f}" for f in fr) +
                     f" | {r['fraction_of_time_to_full_recall']:.0%} |")
    kinds: dict[str, int] = {}
    for k in b["verdicts"].values():
        kinds[k] = kinds.get(k, 0) + 1
    lines += ["", "Verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())), "", f"_{b['caveat']}_", ""]
    return "\n".join(lines)


def write_bench(b: dict, out_dir: Path) -> None:
    import json
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "bench.json").write_text(json.dumps(b, indent=1))
    (out_dir / "bench.md").write_text(bench_markdown(b))


__all__ = ["run_bench", "bench_markdown", "write_bench", "VerdictKind"]
