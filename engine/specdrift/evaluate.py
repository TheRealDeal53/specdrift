"""Ranking metrics: NDCG@k and regression recall under a fixed execution-time budget."""

from __future__ import annotations

import math
from typing import Mapping, Sequence


def dcg(gains: Sequence[float]) -> float:
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))


def ndcg_at_k(order: Sequence[str], relevance: Mapping[str, float], k: int = 10) -> float:
    gains = [relevance.get(e, 0.0) for e in order[:k]]
    ideal = sorted(relevance.values(), reverse=True)[:k]
    best = dcg(ideal)
    return dcg(gains) / best if best > 0 else 0.0


def recall_at_budget(order: Sequence[str], cost_s: Mapping[str, float], relevant: set[str],
                     budget_s: float) -> dict:
    """Execute examples in ranked order until the next one would exceed the budget."""
    spent, found, run = 0.0, 0, 0
    for eid in order:
        c = cost_s.get(eid, 0.0)
        if spent + c > budget_s:
            break
        spent += c
        run += 1
        found += eid in relevant
    return {
        "budget_s": budget_s,
        "executed": run,
        "time_used_s": round(spent, 4),
        "regressions_found": found,
        "recall": found / len(relevant) if relevant else 1.0,
    }


def time_to_recall(order: Sequence[str], cost_s: Mapping[str, float], relevant: set[str],
                   target: float = 1.0) -> float | None:
    """Execution seconds until `target` fraction of regressions has been found."""
    if not relevant:
        return 0.0
    need = math.ceil(target * len(relevant))
    spent, found = 0.0, 0
    for eid in order:
        spent += cost_s.get(eid, 0.0)
        found += eid in relevant
        if found >= need:
            return spent
    return None
