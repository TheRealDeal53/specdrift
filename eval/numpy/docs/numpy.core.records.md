# numpy.core.records

Docstring examples shipped in numpy 1.26.4.

## numpy.core.records

```python
>>> import numpy as np
>>> a = np.array([(1, 2.0), (1, 2.0)], dtype=[('x', np.int64), ('y', np.float64)])
>>> a
array([(1, 2.), (1, 2.)], dtype=[('x', '<i8'), ('y', '<f8')])
>>> a['x']
array([1, 1])
>>> a['y']
array([2., 2.])
>>> ar = np.rec.array(a)
>>> ar.x
array([1, 1])
>>> ar.y
array([2., 2.])
```
