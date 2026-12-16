# pandas.core.arrays.sparse.array

Docstring examples shipped in pandas 2.3.3.

## pandas.arrays.SparseArray

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.arrays import SparseArray
>>> arr = SparseArray([0, 0, 1, 2])
>>> arr
[0, 0, 1, 2]
Fill: 0
IntIndex
Indices: array([2, 3], dtype=int32)
```

## pandas.arrays.SparseArray.argmax

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmax()
3
```

## pandas.arrays.SparseArray.argmin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmin()
1
```

## pandas.arrays.SparseArray.astype

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.arrays.SparseArray([0, 0, 1, 2])
>>> arr
[0, 0, 1, 2]
Fill: 0
IntIndex
Indices: array([2, 3], dtype=int32)
>>> arr.astype(SparseDtype(np.dtype('int32')))
[0, 0, 1, 2]
Fill: 0
IntIndex
Indices: array([2, 3], dtype=int32)
>>> arr.astype(SparseDtype(np.dtype('float64')))
... # doctest: +NORMALIZE_WHITESPACE
[nan, nan, 1.0, 2.0]
Fill: nan
IntIndex
Indices: array([2, 3], dtype=int32)
>>> arr.astype(SparseDtype("float64", fill_value=0.0))
... # doctest: +NORMALIZE_WHITESPACE
[0.0, 0.0, 1.0, 2.0]
Fill: 0.0
IntIndex
Indices: array([2, 3], dtype=int32)
```

## pandas.arrays.SparseArray.copy

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr2 = arr.copy()
>>> arr[0] = 2
>>> arr2
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.arrays.SparseArray.density

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.arrays import SparseArray
>>> s = SparseArray([0, 0, 1, 1, 1], fill_value=0)
>>> s.density
0.6
```

## pandas.arrays.SparseArray.duplicated

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 1, 2, 3, 3], dtype="Int64").duplicated()
array([False,  True, False, False,  True])
```

## pandas.arrays.SparseArray.factorize

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx1 = pd.PeriodIndex(["2014-01", "2014-01", "2014-02", "2014-02",
...                       "2014-03", "2014-03"], freq="M")
>>> arr, idx = idx1.factorize()
>>> arr
array([0, 0, 1, 1, 2, 2])
>>> idx
PeriodIndex(['2014-01', '2014-02', '2014-03'], dtype='period[M]')
```

## pandas.arrays.SparseArray.fill_value

```python
>>> import numpy as np
>>> import pandas as pd
>>> ser = pd.Series([0, 0, 2, 2, 2], dtype="Sparse[int]")
>>> ser.sparse.fill_value
0
>>> spa_dtype = pd.SparseDtype(dtype=np.int32, fill_value=2)
>>> ser = pd.Series([0, 0, 2, 2, 2], dtype=spa_dtype)
>>> ser.sparse.fill_value
2
```

## pandas.arrays.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.arrays.SparseArray.isna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, np.nan, np.nan])
>>> arr.isna()
array([False, False,  True,  True])
```

## pandas.arrays.SparseArray.map

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.arrays.SparseArray([0, 1, 2])
>>> arr.map(lambda x: x + 10)
[10, 11, 12]
Fill: 10
IntIndex
Indices: array([1, 2], dtype=int32)
>>> arr.map({0: 10, 1: 11, 2: 12})
[10, 11, 12]
Fill: 10
IntIndex
Indices: array([1, 2], dtype=int32)
>>> arr.map(pd.Series([10, 11, 12], index=[0, 1, 2]))
[10, 11, 12]
Fill: 10
IntIndex
Indices: array([1, 2], dtype=int32)
```

## pandas.arrays.SparseArray.npoints

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.arrays import SparseArray
>>> s = SparseArray([0, 0, 1, 1, 1], fill_value=0)
>>> s.npoints
3
```

## pandas.arrays.SparseArray.searchsorted

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 5])
>>> arr.searchsorted([4])
array([3])
```

## pandas.arrays.SparseArray.shift

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.shift(2)
<IntegerArray>
[<NA>, <NA>, 1]
Length: 3, dtype: Int64
```

## pandas.arrays.SparseArray.sp_values

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.arrays import SparseArray
>>> s = SparseArray([0, 0, 1, 0, 2], fill_value=0)
>>> s.sp_values
array([1, 2])
```

## pandas.arrays.SparseArray.unique

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 1, 2, 3])
>>> arr.unique()
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.core.arrays.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.arrays.sparse.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.arrays.sparse.accessor.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.arrays.sparse.array.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.groupby.groupby.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.reshape.encoding.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```

## pandas.core.sparse.api.SparseArray.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.coo_matrix((4, 1))
>>> pd.arrays.SparseArray.from_spmatrix(mat)
[0.0, 0.0, 0.0, 0.0]
Fill: 0.0
IntIndex
Indices: array([], dtype=int32)
```
