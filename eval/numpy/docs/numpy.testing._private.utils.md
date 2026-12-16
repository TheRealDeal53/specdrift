# numpy.testing._private.utils

Docstring examples shipped in numpy 1.26.4.

## numpy.ma.testutils.assert_allclose

```python
>>> import numpy as np
>>> x = [1e-5, 1e-3, 1e-1]
>>> y = np.arccos(np.cos(x))
>>> np.testing.assert_allclose(x, y, rtol=1e-5, atol=0)
```

## numpy.ma.testutils.assert_array_almost_equal_nulp

```python
>>> import numpy as np
>>> x = np.array([1., 1e-10, 1e-20])
>>> eps = np.finfo(x.dtype).eps
>>> np.testing.assert_array_almost_equal_nulp(x, x*eps/2 + x)
>>> np.testing.assert_array_almost_equal_nulp(x, x*eps + x)
Traceback (most recent call last):
   ...
AssertionError: X and Y are not equal to 1 ULP (max is 2)
```

## numpy.ma.testutils.assert_raises

```python
>>> import numpy as np
>>> from numpy.testing import assert_raises
>>> with assert_raises(ZeroDivisionError):
...     1 / 0
>>> def div(x, y):
...     return x / y
>>> assert_raises(ZeroDivisionError, div, 1, 0)
```
