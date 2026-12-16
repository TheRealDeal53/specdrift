# numpy.exceptions

Docstring examples shipped in numpy 1.26.4.

## numpy.AxisError

```python
>>> import numpy as np
>>> array_1d = np.arange(10)
>>> np.cumsum(array_1d, axis=1)
Traceback (most recent call last):
   ...
numpy.exceptions.AxisError: axis 1 is out of bounds for array of dimension 1
>>> np.cumsum(array_1d, axis=-2)
Traceback (most recent call last):
   ...
numpy.exceptions.AxisError: axis -2 is out of bounds for array of dimension 1
>>> print(np.AxisError(2, 1, msg_prefix='error'))
error: axis 2 is out of bounds for array of dimension 1
>>> print(np.AxisError('Custom error message'))
Custom error message
```

## numpy.exceptions.DTypePromotionError

```python
>>> import numpy as np
>>> np.result_type(np.dtype("M8[s]"), np.complex128)
DTypePromotionError: The DType <class 'numpy.dtype[datetime64]'> could not
be promoted by <class 'numpy.dtype[complex128]'>. This means that no common
DType exists for the given inputs. For example they cannot be stored in a
single array unless the dtype is `object`. The full list of DTypes is:
(<class 'numpy.dtype[datetime64]'>, <class 'numpy.dtype[complex128]'>)
>>> dtype1 = np.dtype([("field1", np.float64), ("field2", np.int64)])
>>> dtype2 = np.dtype([("field1", np.float64)])
>>> np.promote_types(dtype1, dtype2)
DTypePromotionError: field names `('field1', 'field2')` and `('field1',)`
mismatch.
```
