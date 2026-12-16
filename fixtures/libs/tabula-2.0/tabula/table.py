from typing import Dict, List, Optional, Sequence


class Table:
    """An ordered collection of dict rows with an explicit row index."""

    def __init__(self, rows: Optional[Sequence[Dict]] = None, index: Optional[Sequence[int]] = None):
        self.rows: List[Dict] = [dict(r) for r in (rows or [])]
        self.index: List[int] = list(index) if index is not None else list(range(len(self.rows)))
        if len(self.index) != len(self.rows):
            raise ValueError("index length must match number of rows")

    @classmethod
    def from_records(cls, records: Sequence[Dict]) -> "Table":
        """Build a table from a list of dict records."""
        return cls(records)

    def __len__(self) -> int:
        return len(self.rows)

    def __repr__(self) -> str:
        return "Table(%d rows, index=%r)" % (len(self.rows), self.index)

    def column(self, name: str) -> List:
        """Return the values of one column, in row order."""
        return [r[name] for r in self.rows]

    def head(self, n: int = 5) -> "Table":
        """Return the first n rows."""
        return Table(self.rows[:n], self.index[:n])

    def sort(self, key: str, descending: bool = False) -> "Table":
        """Return a new table sorted by column `key`."""
        order = sorted(range(len(self.rows)), key=lambda i: self.rows[i][key], reverse=descending)
        return Table([self.rows[i] for i in order], [self.index[i] for i in order])

    def to_records(self) -> List[Dict]:
        """Return the rows as a list of dicts."""
        return [dict(r) for r in self.rows]


def concat(tables: Sequence[Table], ignore_index: bool = False) -> Table:
    """Concatenate tables. With ignore_index=True the result is re-indexed 0..n-1."""
    rows: List[Dict] = []
    index: List[int] = []
    for t in tables:
        rows.extend(t.rows)
        index.extend(t.index)
    if ignore_index:
        return Table(rows)
    return Table(rows, index)
