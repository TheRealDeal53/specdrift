"""Decide which examples to execute first.

Every ranker maps (examples, api changes, changelog text) -> ordered example ids. The
interesting question is how many verified regressions each ordering finds per second
of execution, measured by :mod:`specdrift.evaluate`.
"""

from .rankers import (  # noqa: F401
    BM25Ranker,
    DenseRanker,
    ExactSymbolRanker,
    HybridRanker,
    RandomRanker,
    RankingInput,
    build_ranker,
    RANKERS,
)
