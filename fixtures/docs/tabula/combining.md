# Combining tables

## Appending a single row

Appending a dict row needs `ignore_index=True`; the result is re-numbered 0..n-1.

```python
import tabula

t = tabula.Table.from_records([{"k": "a"}, {"k": "b"}])
t = t.append({"k": "c"}, ignore_index=True)
assert t.index == [0, 1, 2]
assert t.column("k") == ["a", "b", "c"]
```

## Appending another table

Without `ignore_index`, the index of each input is preserved.

```python
import tabula

left = tabula.Table([{"v": 1}, {"v": 2}])
right = tabula.Table([{"v": 3}])
both = left.append(right)
assert both.index == [0, 1, 0]
both
```

## Building tables in a loop

A common pattern is to accumulate rows one at a time.

```python
import tabula

acc = tabula.Table()
for i in range(3):
    acc = acc.append({"i": i, "sq": i * i}, ignore_index=True)
acc.column("sq")
```

## Records round trip

Rows are plain dicts, so they are easy to inspect.

```python
import tabula

t = tabula.Table([{"a": 1}, {"a": 2}])
[r["a"] * 10 for r in t.rows]
```
