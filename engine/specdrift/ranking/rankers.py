from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Sequence

from ..apidiff import ADDED, ApiChange
from ..models import Example
from ..symbols import SymbolGraph
from .text import BM25, Encoder, HashingEncoder, cosine, max_sim_sparse, tokenize


@dataclass
class RankingInput:
    examples: Sequence[Example]
    changes: Sequence[ApiChange]
    graph: SymbolGraph
    changelog: str = ""

    def query_text(self) -> str:
        parts = [c.query_text() for c in self.changes if c.kind != ADDED]
        if self.changelog:
            parts.append(self.changelog)
        return "\n".join(parts)

    def changed_symbols(self) -> list[str]:
        return [c.symbol for c in self.changes if c.kind != ADDED]

    def severity(self) -> dict[str, float]:
        """Most severe change per symbol, by how likely that kind of change breaks a caller."""
        out: dict[str, float] = {}
        for c in self.changes:
            w = SEVERITY.get(c.kind, 0.0)
            if w > out.get(c.symbol, 0.0):
                out[c.symbol] = w
        return out


# A removed name always breaks a caller; a signature, return-type or kind change breaks
# some; a deprecation or docstring edit rarely does. Fixed a priori, not fitted.
SEVERITY = {"REMOVED": 1.0, "SIGNATURE_CHANGED": 0.5, "KIND_CHANGED": 0.5, "RETURN_CHANGED": 0.4,
            "DEPRECATED": 0.3, "DOC_CHANGED": 0.1}


def example_text(e: Example) -> str:
    return f"{e.heading}\n{e.context}\n{e.code}"


@dataclass
class Ranked:
    order: list[str]
    scores: dict[str, float] = field(default_factory=dict)
    explanations: dict[str, list[str]] = field(default_factory=dict)


def _sort(ids: Sequence[str], scores: dict[str, float]) -> list[str]:
    pos = {e: i for i, e in enumerate(ids)}
    return sorted(ids, key=lambda e: (-scores.get(e, 0.0), pos[e]))


class RandomRanker:
    name = "random"

    def __init__(self, seed: int = 0):
        self.seed = seed

    def rank(self, inp: RankingInput) -> Ranked:
        ids = [e.id for e in inp.examples]
        random.Random(self.seed).shuffle(ids)
        return Ranked(ids, {e: 0.0 for e in ids})


class ExactSymbolRanker:
    """Dependency-only ranking: examples that statically reference a changed symbol first."""

    name = "exact-symbol"

    def rank(self, inp: RankingInput) -> Ranked:
        changed = inp.changed_symbols()
        severity = inp.severity()
        scores, why = {}, {}
        for e in inp.examples:
            ms = inp.graph.matches(e.id, changed)
            # Each changed symbol the example uses directly adds its change's severity;
            # merely using the owning class (e.g. Table when Table.sort changed) is weak
            # evidence and only breaks ties, so it can never outrank a direct use.
            direct = {m.symbol for m in ms if m.weight >= 1.0}
            weak = {m.symbol for m in ms if m.weight < 1.0} - direct
            scores[e.id] = sum(severity.get(s, 0.1) for s in direct) + (0.01 if weak else 0.0)
            why[e.id] = sorted({f"{m.used_as} -> {m.symbol}" for m in ms})
        return Ranked(_sort([e.id for e in inp.examples], scores), scores, why)


class BM25Ranker:
    name = "bm25"

    def rank(self, inp: RankingInput) -> Ranked:
        docs = [tokenize(example_text(e)) for e in inp.examples]
        bm = BM25(docs)
        raw = bm.score(tokenize(inp.query_text()))
        scores = {e.id: s for e, s in zip(inp.examples, raw)}
        return Ranked(_sort([e.id for e in inp.examples], scores), scores)


class DenseRanker:
    def __init__(self, encoder: Encoder | None = None):
        self.encoder = encoder or HashingEncoder()
        self.name = f"dense[{self.encoder.name}]"

    def rank(self, inp: RankingInput) -> Ranked:
        # Score each example by its best-matching change description (max-sim), which
        # avoids one long concatenated query drowning out individual changes.
        queries = [c.query_text() for c in inp.changes if c.kind != ADDED]
        if inp.changelog:
            queries += [p for p in inp.changelog.split("\n- ") if p.strip()]
        if not queries:
            return RandomRanker().rank(inp)
        texts = [example_text(e) for e in inp.examples]
        if hasattr(self.encoder, "encode_sparse"):
            sims = max_sim_sparse(self.encoder.encode_sparse(texts), self.encoder.encode_sparse(queries))
            scores = {e.id: s for e, s in zip(inp.examples, sims)}
        else:
            qv = self.encoder.encode(queries)
            dv = self.encoder.encode(texts)
            scores = {e.id: max(cosine(d, q) for q in qv) for e, d in zip(inp.examples, dv)}
        return Ranked(_sort([e.id for e in inp.examples], scores), scores)


class HybridRanker:
    """Reciprocal Rank Fusion over several rankers (Cormack et al., 2009)."""

    def __init__(self, components: Sequence, k: int = 60):
        self.components, self.k = list(components), k
        self.name = "hybrid(" + "+".join(c.name for c in self.components) + ")"

    def rank(self, inp: RankingInput) -> Ranked:
        fused: dict[str, float] = {e.id: 0.0 for e in inp.examples}
        why: dict[str, list[str]] = {e.id: [] for e in inp.examples}
        for comp in self.components:
            r = comp.rank(inp)
            for pos, eid in enumerate(r.order):
                if r.scores.get(eid, 0.0) <= 0.0:
                    continue   # a zero score is "no evidence", not a rank
                fused[eid] += 1.0 / (self.k + pos + 1)
                why[eid].append(f"{comp.name}#{pos + 1}")
            for eid, ex in r.explanations.items():
                why[eid].extend(ex)
        return Ranked(_sort([e.id for e in inp.examples], fused), fused, why)


def _hybrid() -> HybridRanker:
    return HybridRanker([ExactSymbolRanker(), BM25Ranker(), DenseRanker()])


RANKERS: dict[str, Callable[[], object]] = {
    "random": RandomRanker,
    "exact-symbol": ExactSymbolRanker,
    "bm25": BM25Ranker,
    "dense": DenseRanker,
    "hybrid": _hybrid,
}


def build_ranker(name: str, seed: int = 0):
    if name == "random":
        return RandomRanker(seed)
    if name == "dense-st":
        from .text import SentenceTransformerEncoder  # optional dependency
        return DenseRanker(SentenceTransformerEncoder())
    if name not in RANKERS:
        raise ValueError(f"unknown ranker {name!r}; choose from {sorted(RANKERS)}")
    return RANKERS[name]()
