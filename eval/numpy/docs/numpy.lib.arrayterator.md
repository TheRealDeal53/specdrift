# numpy.lib.arrayterator

Docstring examples shipped in numpy 1.26.4.

## numpy.lib.Arrayterator

```python
>>> import numpy as np
>>> a = np.arange(3 * 4 * 5 * 6).reshape(3, 4, 5, 6)
>>> a_itor = np.lib.Arrayterator(a, 2)
>>> a_itor.shape
(3, 4, 5, 6)
```

## numpy.lib.Arrayterator.flat

```python
>>> import numpy as np
>>> a = np.arange(3 * 4 * 5 * 6).reshape(3, 4, 5, 6)
>>> a_itor = np.lib.Arrayterator(a, 2)
>>> for subarr in a_itor.flat:
...     if not subarr:
...         print(subarr, type(subarr))
0 <class 'numpy.int64'>
```
