"""tabula: a deliberately tiny table library used as a SpecDrift fixture.

Version 2.0. Breaking changes are listed in CHANGELOG.md.
"""

from .table import Table, concat
from .io import read_csv
from .stats import mean, sample

__all__ = ["Table", "concat", "read_csv", "mean", "sample"]
__version__ = "2.0.0"
