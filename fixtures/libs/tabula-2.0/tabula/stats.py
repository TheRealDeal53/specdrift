import random
from typing import List, Optional, Sequence

from .table import Table


def mean(values: Sequence[float]) -> float:
    """Arithmetic mean (full precision)."""
    return sum(values) / len(values)


def sample(table: Table, n: int, seed: Optional[int] = None) -> List[dict]:
    """Return n random rows. Pass `seed` for reproducible output."""
    rng = random.Random(seed)
    return rng.sample(table.rows, n)
