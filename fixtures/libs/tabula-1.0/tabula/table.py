from typing import Dict, List, Optional, Sequence, Union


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

    def sort(self, by: str, reverse: bool = False) -> "Table":
        """Return a new table sorted by column `by`."""
        order = sorted(range(len(self.rows)), key=lambda i: self.rows[i][by], reverse=reverse)
        return Table([self.rows[i] for i in order], [self.index[i] for i in order])

    def append(self, other: Union[Dict, "Table"], ignore_index: bool = False) -> "Table":
        """Return a new table with `other` (a dict row or a Table) appended.

        Appending a dict requires ignore_index=True because a dict has no index.
        """
        if isinstance(other, dict):
            if not ignore_index:
                raise TypeError("Can only append a dict if ignore_index=True")
            other = Table([other])
        rows = self.rows + other.rows
        if ignore_index:
            return Table(rows)
        return Table(rows, self.index + other.index)
