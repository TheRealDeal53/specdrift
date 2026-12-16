# tabula 2.0.0

## Breaking changes

- `load_csv` has been renamed to `read_csv`. The arguments are unchanged.
- `Table.sort(by, reverse=False)` now takes `key` and `descending` instead.
- `Table.append` has been removed. Use the new `tabula.concat([t1, t2], ignore_index=...)`
  to combine tables; build a one-row table with `Table.from_records([row])` first.
- `mean` no longer rounds its result to two decimal places; it returns full precision.

## Additions

- `Table.to_records()` returns the rows as a list of dicts.
