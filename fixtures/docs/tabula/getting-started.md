# Getting started with tabula

tabula stores rows as dicts and keeps an explicit integer index.

## Creating a table

Build a table directly from records and check its size.

```python
import tabula

t = tabula.Table.from_records([{"name": "ada", "age": 36}, {"name": "alan", "age": 41}])
assert len(t) == 2
t
```

## Loading CSV text

`load_csv` parses CSV text with a header row. Numbers are converted for you.

```python
import tabula

csv = """name,age
ada,36
alan,41
grace,85"""
people = tabula.load_csv(csv)
assert people.column("age") == [36, 41, 85]
people
```

The same function works when imported directly, and with a custom separator.

```python
from tabula import load_csv

t = load_csv("city;pop\nseattle;737015\ntacoma;219346", sep=";")
t.column("city")
```

## Selecting a column

```python
import tabula as tb

t = tb.Table([{"x": 1}, {"x": 2}, {"x": 3}])
t.column("x")
```

## Sorting

Sort rows by a column. The original index travels with each row.

```python
import tabula

t = tabula.Table.from_records([{"n": 3}, {"n": 1}, {"n": 2}])
s = t.sort(by="n")
assert s.column("n") == [1, 2, 3]
s.index
```

Descending order:

```python
from tabula import Table

t = Table([{"n": 3}, {"n": 1}, {"n": 2}])
t.sort(by="n", reverse=True).column("n")
```

## Previewing rows

`head` returns the first rows without sorting them.

```python
import tabula

t = tabula.Table([{"i": i} for i in range(10)])
t.head(3)
```
