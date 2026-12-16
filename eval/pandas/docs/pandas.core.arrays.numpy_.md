# pandas.core.arrays.numpy_

Docstring examples shipped in pandas 2.3.3.

## pandas.arrays.NumpyExtensionArray

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.arrays.NumpyExtensionArray(np.array([0, 1, 2, 3]))
<NumpyExtensionArray>
[0, 1, 2, 3]
Length: 4, dtype: int64
```

## pandas.arrays.NumpyExtensionArray.astype

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
>>> arr1 = arr.astype('Float64')
>>> arr1
<FloatingArray>
[1.0, 2.0, 3.0]
Length: 3, dtype: Float64
>>> arr1.dtype
Float64Dtype()
>>> arr2 = arr.astype('float64')
>>> arr2
array([1., 2., 3.])
>>> arr2.dtype
dtype('float64')
```

## pandas.arrays.NumpyExtensionArray.isna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, np.nan, np.nan])
>>> arr.isna()
array([False, False,  True,  True])
```
