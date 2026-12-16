# Statistics helpers

## Averages

`mean` summarises a list of numbers.

```python
from tabula import mean

mean([1, 2, 4])
```

Averages of a column work the same way:

```python
import tabula

t = tabula.Table([{"score": 90}, {"score": 85}, {"score": 78}])
print("average score:", tabula.mean(t.column("score")))
```

Exact halves are unaffected by rounding:

```python
import tabula

assert tabula.mean([1, 2]) == 1.5
```

## Random samples

Draw rows at random. Without a seed the result differs between runs.

```python
import tabula

t = tabula.Table([{"i": i} for i in range(100)])
tabula.sample(t, 3)
```

Pass a seed for reproducible docs:

```python
import tabula

t = tabula.Table([{"i": i} for i in range(100)])
tabula.sample(t, 3, seed=7)
```

## Plotting

tabula does not plot, but its columns work with matplotlib.

```python
import matplotlib.pyplot as plt
import tabula

t = tabula.Table([{"x": 1, "y": 2}, {"x": 2, "y": 4}])
plt.plot(t.column("x"), t.column("y"))
```

## Interactive session

```pycon
>>> import tabula
>>> t = tabula.Table([{"v": 2}, {"v": 4}])
>>> t.column("v")
[2, 4]
>>> len(t)
2
```
