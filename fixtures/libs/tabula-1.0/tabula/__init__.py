"""tabula: a deliberately tiny table library used as a SpecDrift fixture.

Version 1.0. See ../tabula-2.0 for the release that introduces the
compatibility changes SpecDrift is expected to detect.
"""

from .table import Table
from .io import load_csv
from .stats import mean, sample

__all__ = ["Table", "load_csv", "mean", "sample"]
__version__ = "1.0.0"
