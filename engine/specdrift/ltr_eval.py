"""Leave-one-release-pair-out evaluation of example prioritization.

For each suite: build the oracle (every example executed on both releases, from the
evidence cache), then rank with every strategy. The learned ranker for a suite is trained
only on the *other* suites, so it never sees the verdicts it is scored on.

Reported per held-out suite and ranker:
  * average precision and NDCG@10 against the oracle;
  * regression recall after spending 10% / 25% / 50% of the full execution time;
  * share of executions (and of execution time) needed to reach 90% / 95% / 100% recall.
Relevance is the executed verdict, for two label sets: every regression (BROKEN or
BEHAVIOR_CHANGE) and BROKEN only.
"""

from __future__ import annotations

import json
import math
import statistics
import time
from pathlib import Path

from .config import SuiteConfig
from .evaluate import ndcg_at_k, recall_at_budget
from .models import VerdictKind
from .pipeline import Pipeline
from .ranking.learned import FEATURES, LearnedRanker, LogisticModel, extract_features
from .ranking.rankers import RankingInput, build_ranker

BASELINES = ("random", "exact-symbol", "bm25", "dense", "hybrid")
FRACTIONS = (0.1, 0.25, 0.5)
TARGETS = (0.9, 0.95, 1.0)


def average_precision(order: list[str], relevant: set[str]) -> float:
    if not relevant:
        return 0.0
    hits, total = 0, 0.0
    for i, e in enumerate(order, 1):
        if e in relevant:
            hits += 1
            total += hits / i
    return total / len(relevant)


def _needed(order: list[str], cost: dict[str, float], relevant: set[str], target: float) -> tuple[float, float]:
    """(share of executions, share of execution time) to reach `target` recall."""
    need = math.ceil(target * len(relevant))
    total_t = sum(cost.values())
    spent, found = 0.0, 0
    for i, e in enumerate(order, 1):
        spent += cost[e]
        found += e in relevant
        if found >= need:
            return i / len(order), spent / total_t
    return 1.0, 1.0


def _metrics(order: list[str], cost: dict[str, float], relevant: set[str]) -> dict:
    total = sum(cost.values())
    rel = {e: 1.0 for e in relevant}
    m = {"ap": average_precision(order, relevant), "ndcg@10": ndcg_at_k(order, rel, 10)}
    for f in FRACTIONS:
        m[f"recall@{int(f * 100)}%time"] = recall_at_budget(order, cost, relevant, total * f)["recall"]
    for t in TARGETS:
        ex, tm = _needed(order, cost, relevant, t)
        m[f"exec_share_for_{int(t * 100)}%"] = ex
        m[f"time_share_for_{int(t * 100)}%"] = tm
    return m


def _mean(dicts: list[dict]) -> dict:
    return {k: round(statistics.mean(d[k] for d in dicts), 4) for k in dicts[0]}


class SuiteData:
    def __init__(self, config: Path):
        self.pipe = Pipeline(SuiteConfig.load(config))
        p = self.pipe.prepare()
        self.name = self.pipe.cfg.name
        self.inp = RankingInput(p.examples, p.changes, p.graph, self.pipe.cfg.changelog)
        verdicts = {e.id: self.pipe.verify_example(e) for e in p.examples}
        self.kinds = {eid: v.kind for eid, v in verdicts.items()}
        self.cost = {eid: max(1e-6, sum(r.duration_s for r in v.old + v.new)) for eid, v in verdicts.items()}
        self.labels = {
            "regression": {e for e, k in self.kinds.items() if k.is_regression},
            "broken": {e for e, k in self.kinds.items() if k == VerdictKind.BROKEN},
        }
        t = time.perf_counter()
        self.features = extract_features(self.inp)
        self.feature_seconds = time.perf_counter() - t


def run(configs: list[Path], seeds: int = 20) -> dict:
    suites = [SuiteData(c) for c in configs]
    out = {"features": FEATURES, "suites": [], "summary": {}}
    for held in suites:
        entry = {"suite": held.name, "examples": len(held.kinds),
                 "verdicts": {k.value: sum(1 for x in held.kinds.values() if x == k) for k in VerdictKind
                              if any(x == k for x in held.kinds.values())},
                 "total_execution_seconds": round(sum(held.cost.values()), 2),
                 "feature_seconds": round(held.feature_seconds, 2), "labels": {}}
        orders = {}
        for name in BASELINES:
            if name == "random":
                orders[name] = [build_ranker("random", s).rank(held.inp).order for s in range(seeds)]
            else:
                orders[name] = [build_ranker(name).rank(held.inp).order]
        for label in ("regression", "broken"):
            train = [s for s in suites if s is not held]
            X = [s.features[e] for s in train for e in s.kinds]
            y = [int(e in s.labels[label]) for s in train for e in s.kinds]
            model = LogisticModel.fit(X, y)
            orders_l = dict(orders)
            orders_l["learned"] = [LearnedRanker(model).rank(held.inp).order]
            relevant = held.labels[label]
            entry["labels"][label] = {
                "relevant": len(relevant),
                "trained_on": [s.name for s in train],
                "weights": dict(zip(FEATURES, (round(w, 3) for w in model.weights))),
                "rankers": {n: _mean([_metrics(o, held.cost, relevant) for o in os_]) for n, os_ in orders_l.items()},
            }
        out["suites"].append(entry)
    for label in ("regression", "broken"):
        names = list(out["suites"][0]["labels"][label]["rankers"])
        out["summary"][label] = {n: _mean([s["labels"][label]["rankers"][n] for s in out["suites"]
                                           if s["labels"][label]["relevant"]]) for n in names}
    return out


def to_markdown(r: dict) -> str:
    lines = ["# Example prioritization: leave-one-release-pair-out", ""]
    for s in r["suites"]:
        lines += [f"## {s['suite']}", "",
                  f"{s['examples']} examples, {s['total_execution_seconds']}s to execute everything on both releases. "
                  f"Verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(s["verdicts"].items())), ""]
        for label, d in s["labels"].items():
            lines += [f"**{label}** ({d['relevant']} relevant; learned ranker trained on {', '.join(d['trained_on'])})", "",
                      "| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |",
                      "|---|---|---|---|---|---|---|---|---|"]
            for n, m in d["rankers"].items():
                lines.append(f"| {n} | {m['ap']:.3f} | {m['ndcg@10']:.3f} | {m['recall@10%time']:.2f} | "
                             f"{m['recall@25%time']:.2f} | {m['recall@50%time']:.2f} | {m['exec_share_for_90%']:.0%} | "
                             f"{m['exec_share_for_95%']:.0%} | {m['time_share_for_95%']:.0%} |")
            lines.append("")
    lines += ["## Mean over held-out suites", ""]
    for label, d in r["summary"].items():
        lines += [f"**{label}**", "", "| ranker | AP | recall @10% time | @25% | executions for 90% | for 95% |", "|---|---|---|---|---|---|"]
        for n, m in d.items():
            lines.append(f"| {n} | {m['ap']:.3f} | {m['recall@10%time']:.2f} | {m['recall@25%time']:.2f} | "
                         f"{m['exec_share_for_90%']:.0%} | {m['exec_share_for_95%']:.0%} |")
        lines.append("")
    lines.append("_Random is the mean of 20 seeds. Costs are measured wall-clock seconds per example on this machine._")
    return "\n".join(lines) + "\n"


def write(r: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ltr.json").write_text(json.dumps(r, indent=1))
    (out_dir / "ltr.md").write_text(to_markdown(r))
