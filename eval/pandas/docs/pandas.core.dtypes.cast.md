# pandas.core.dtypes.cast

Docstring examples shipped in pandas 2.3.3.

## pandas.core.construction.maybe_cast_to_integer_array

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Series([-1], dtype="uint64")
Traceback (most recent call last):
     ...
OverflowError: Trying to coerce negative values to unsigned integers
>>> maybe_cast_to_integer_array([1, 2, 3.5], dtype=np.dtype("int64"))
Traceback (most recent call last):
     ...
ValueError: Trying to coerce float values to integers
```

## pandas.core.dtypes.cast.infer_dtype_from_array

```python
>>> import numpy as np
>>> import pandas as pd
>>> np.asarray([1, '1'])
array(['1', '1'], dtype='<U21')
>>> infer_dtype_from_array([1, '1'])
(dtype('O'), [1, '1'])
```
