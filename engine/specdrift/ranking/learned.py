"""Learning-to-rank over historical verdicts.

Each example becomes a small feature vector: how it touches the API diff (direct uses of
removed / re-signatured / doc-changed symbols, weak owner-class matches, the call-graph
distance to the nearest change), how well it matches the change text (BM25 and dense
scores, as within-suite percentiles so suites of different sizes are comparable), and its
shape (statements, documented outputs, distinct API calls).

A logistic model is trained pointwise on verdicts from *other* release pairs and scores the
new one; examples run in descending predicted probability of being a regression. Pure
Python (no numpy) so the engine keeps zero runtime dependencies.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from ..apidiff import ADDED, DEPRECATED, DOC_CHANGED, REMOVED
from .rankers import BM25Ranker, DenseRanker, Ranked, RankingInput, _sort

FEATURES = [
    "direct_removed", "direct_signature", "direct_doc", "direct_any", "weak_owner",
    "graph_distance", "frac_uses_changed", "bm25_pct", "dense_pct",
    "log_statements", "log_expected_outputs", "log_distinct_calls", "bias",
]


def _percentiles(scores: dict[str, float]) -> dict[str, float]:
    order = sorted(scores, key=lambda e: scores[e])
    n = max(1, len(order) - 1)
    return {e: i / n for i, e in enumerate(order)}


def _distance(uses: set[str], changed: set[str]) -> float:
    """0 = uses a changed symbol, 1 = shares its owner (class/module), 2 = same top-level
    subpackage, 3 = nothing in common. Normalized to [0, 1]."""
    if not uses:
        return 1.0
    if uses & changed:
        return 0.0
    owners = {c.rsplit(".", 1)[0] for c in changed if "." in c}
    if any(u in owners or u.rsplit(".", 1)[0] in owners for u in uses):
        return 1 / 3
    subs = {".".join(c.split(".")[:2]) for c in changed}
    if any(".".join(u.split(".")[:2]) in subs for u in uses):
        return 2 / 3
    return 1.0


def extract_features(inp: RankingInput) -> dict[str, list[float]]:
    kinds: dict[str, set[str]] = {}
    for c in inp.changes:
        if c.kind != ADDED:
            kinds.setdefault(c.symbol, set()).add(c.kind)
    changed = set(kinds)
    bm25 = _percentiles(BM25Ranker().rank(inp).scores)
    dense = _percentiles(DenseRanker().rank(inp).scores)
    out = {}
    for e in inp.examples:
        ms = inp.graph.matches(e.id, changed)
        direct = {m.symbol for m in ms if m.weight >= 1.0}
        weak = {m.symbol for m in ms if m.weight < 1.0} - direct
        uses = inp.graph.example_uses.get(e.id, set())
        k = lambda pred: sum(1 for s in direct if pred(kinds.get(s, set())))  # noqa: E731
        statements = sum(1 for ln in e.code.splitlines() if ln.strip() and not ln.startswith((" ", "\t")))
        calls = {u.qualname for u in inp.graph.resolved[e.id].uses if u.kind == "call"} if e.id in inp.graph.resolved else set()
        out[e.id] = [
            math.log1p(k(lambda ks: REMOVED in ks)),
            math.log1p(k(lambda ks: bool(ks - {REMOVED, DOC_CHANGED, DEPRECATED}))),
            math.log1p(k(lambda ks: bool(ks & {DOC_CHANGED, DEPRECATED}))),
            math.log1p(len(direct)),
            math.log1p(len(weak)),
            _distance(uses, changed),
            (len({u for u in uses if any(u == s or u.startswith(s + ".") for s in direct)}) / len(uses)) if uses else 0.0,
            bm25.get(e.id, 0.0),
            dense.get(e.id, 0.0),
            math.log1p(statements),
            math.log1p(len(e.expected)),
            math.log1p(len(calls)),
            1.0,
        ]
    return out


@dataclass
class LogisticModel:
    weights: list[float] = field(default_factory=lambda: [0.0] * len(FEATURES))
    mean: list[float] = field(default_factory=lambda: [0.0] * len(FEATURES))
    std: list[float] = field(default_factory=lambda: [1.0] * len(FEATURES))

    def _z(self, x: Sequence[float]) -> list[float]:
        return [(v - m) / s if i < len(x) - 1 else 1.0 for i, (v, m, s) in enumerate(zip(x, self.mean, self.std))]

    def predict(self, x: Sequence[float]) -> float:
        z = sum(w * v for w, v in zip(self.weights, self._z(x)))
        return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))

    @classmethod
    def fit(cls, X: list[list[float]], y: list[int], l2: float = 1.0, epochs: int = 400, lr: float = 0.5) -> "LogisticModel":
        """Full-batch gradient descent, standardized features, class-balanced weights."""
        n, d = len(X), len(FEATURES)
        m = cls()
        m.mean = [sum(r[j] for r in X) / n for j in range(d)]
        m.std = [max(1e-9, math.sqrt(sum((r[j] - m.mean[j]) ** 2 for r in X) / n)) for j in range(d)]
        m.mean[-1], m.std[-1] = 0.0, 1.0
        Z = [m._z(r) for r in X]
        pos = max(1, sum(y))
        neg = max(1, n - pos)
        sw = [n / (2 * pos) if t else n / (2 * neg) for t in y]
        w = [0.0] * d
        for _ in range(epochs):
            grad = [0.0] * d
            for zi, ti, si in zip(Z, y, sw):
                p = 1 / (1 + math.exp(-max(-30.0, min(30.0, sum(a * b for a, b in zip(w, zi))))))
                g = (p - ti) * si
                for j in range(d):
                    grad[j] += g * zi[j]
            for j in range(d):
                reg = l2 * w[j] if j < d - 1 else 0.0
                w[j] -= lr * (grad[j] / n + reg / n)
        m.weights = w
        return m

    def to_dict(self) -> dict:
        return {"features": FEATURES, "weights": self.weights, "mean": self.mean, "std": self.std}

    @classmethod
    def from_dict(cls, d: dict) -> "LogisticModel":
        if d.get("features") != FEATURES:
            raise ValueError("model was trained with a different feature set")
        return cls(d["weights"], d["mean"], d["std"])


class LearnedRanker:
    name = "learned"

    def __init__(self, model: LogisticModel | None = None, path: str | Path | None = None):
        if model is None:
            if path is None:
                raise ValueError("LearnedRanker needs a model (train one with `specdrift ltr`)")
            model = LogisticModel.from_dict(json.loads(Path(path).read_text()))
        self.model = model

    def rank(self, inp: RankingInput) -> Ranked:
        feats = extract_features(inp)
        scores = {eid: self.model.predict(x) for eid, x in feats.items()}
        return Ranked(_sort([e.id for e in inp.examples], scores), scores)
