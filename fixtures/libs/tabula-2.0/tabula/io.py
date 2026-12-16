from .table import Table


def read_csv(text: str, sep: str = ",") -> Table:
    """Parse CSV text (header row first) into a Table. Numeric cells become ints or floats."""
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    header = [h.strip() for h in lines[0].split(sep)]
    rows = []
    for ln in lines[1:]:
        cells = [c.strip() for c in ln.split(sep)]
        rows.append({h: _coerce(c) for h, c in zip(header, cells)})
    return Table(rows)


def _coerce(cell):
    for cast in (int, float):
        try:
            return cast(cell)
        except ValueError:
            pass
    return cell
