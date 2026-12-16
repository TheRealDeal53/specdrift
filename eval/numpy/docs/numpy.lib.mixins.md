# numpy.lib.mixins

Docstring examples shipped in numpy 1.26.4.

## numpy.lib.mixins.NDArrayOperatorsMixin

```python
>>> import numpy as np
>>> x = ArrayLike([1, 2, 3])
>>> x - 1
ArrayLike(array([0, 1, 2]))
>>> 1 - x
ArrayLike(array([ 0, -1, -2]))
>>> np.arange(3) - x
ArrayLike(array([-1, -1, -1]))
>>> x - np.arange(3)
ArrayLike(array([1, 1, 1]))
```
