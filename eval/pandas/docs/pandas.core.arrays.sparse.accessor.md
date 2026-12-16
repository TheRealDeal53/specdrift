# pandas.core.arrays.sparse.accessor

Docstring examples shipped in pandas 2.3.3.

## pandas.core.arrays.sparse.SparseAccessor

```python
>>> import numpy as np
>>> import pandas as pd
>>> ser = pd.Series([0, 0, 2, 2, 2], dtype="Sparse[int]")
>>> ser.sparse.density
0.6
>>> ser.sparse.sp_values
array([2, 2, 2])
```

## pandas.core.arrays.sparse.SparseAccessor.from_coo

```python
>>> import numpy as np
>>> import pandas as pd
>>> from scipy import sparse
>>> A = sparse.coo_matrix(
...     ([3.0, 1.0, 2.0], ([1, 0, 0], [0, 2, 3])), shape=(3, 4)
... )
>>> A
<COOrdinate sparse matrix of dtype 'float64'
    with 3 stored elements and shape (3, 4)>
>>> A.todense()
matrix([[0., 0., 1., 2.],
[3., 0., 0., 0.],
[0., 0., 0., 0.]])
>>> ss = pd.Series.sparse.from_coo(A)
>>> ss
0  2    1.0
   3    2.0
1  0    3.0
dtype: Sparse[float64, nan]
```

## pandas.core.arrays.sparse.SparseAccessor.to_coo

```python
>>> import numpy as np
>>> import pandas as pd
>>> s = pd.Series([3.0, np.nan, 1.0, 3.0, np.nan, np.nan])
>>> s.index = pd.MultiIndex.from_tuples(
...     [
...         (1, 2, "a", 0),
...         (1, 2, "a", 1),
...         (1, 1, "b", 0),
...         (1, 1, "b", 1),
...         (2, 1, "b", 0),
...         (2, 1, "b", 1)
...     ],
...     names=["A", "B", "C", "D"],
... )
>>> s
A  B  C  D
1  2  a  0    3.0
         1    NaN
   1  b  0    1.0
         1    3.0
2  1  b  0    NaN
         1    NaN
dtype: float64
>>> ss = s.astype("Sparse")
>>> ss
A  B  C  D
1  2  a  0    3.0
         1    NaN
   1  b  0    1.0
         1    3.0
2  1  b  0    NaN
         1    NaN
dtype: Sparse[float64, nan]
>>> A, rows, columns = ss.sparse.to_coo(
...     row_levels=["A", "B"], column_levels=["C", "D"], sort_labels=True
... )
>>> A
<COOrdinate sparse matrix of dtype 'float64'
    with 3 stored elements and shape (3, 4)>
>>> A.todense()
matrix([[0., 0., 1., 3.],
[3., 0., 0., 0.],
[0., 0., 0., 0.]])
>>> rows
[(1, 1), (1, 2), (2, 1)]
>>> columns
[('a', 0), ('a', 1), ('b', 0), ('b', 1)]
```

## pandas.core.arrays.sparse.SparseAccessor.to_dense

```python
>>> import numpy as np
>>> import pandas as pd
>>> series = pd.Series(pd.arrays.SparseArray([0, 1, 0]))
>>> series
0    0
1    1
2    0
dtype: Sparse[int64, 0]
>>> series.sparse.to_dense()
0    0
1    1
2    0
dtype: int64
```

## pandas.core.arrays.sparse.SparseFrameAccessor.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.eye(3, dtype=float)
>>> pd.DataFrame.sparse.from_spmatrix(mat)
     0    1    2
0  1.0    0    0
1    0  1.0    0
2    0    0  1.0
```

## pandas.core.arrays.sparse.accessor.SparseAccessor.from_coo

```python
>>> import numpy as np
>>> import pandas as pd
>>> from scipy import sparse
>>> A = sparse.coo_matrix(
...     ([3.0, 1.0, 2.0], ([1, 0, 0], [0, 2, 3])), shape=(3, 4)
... )
>>> A
<COOrdinate sparse matrix of dtype 'float64'
    with 3 stored elements and shape (3, 4)>
>>> A.todense()
matrix([[0., 0., 1., 2.],
[3., 0., 0., 0.],
[0., 0., 0., 0.]])
>>> ss = pd.Series.sparse.from_coo(A)
>>> ss
0  2    1.0
   3    2.0
1  0    3.0
dtype: Sparse[float64, nan]
```

## pandas.core.arrays.sparse.accessor.SparseFrameAccessor.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.eye(3, dtype=float)
>>> pd.DataFrame.sparse.from_spmatrix(mat)
     0    1    2
0  1.0    0    0
1    0  1.0    0
2    0    0  1.0
```

## pandas.core.frame.SparseFrameAccessor

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"a": [1, 2, 0, 0],
...                   "b": [3, 0, 0, 4]}, dtype="Sparse[int]")
>>> df.sparse.density
0.5
```

## pandas.core.frame.SparseFrameAccessor.density

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"A": pd.arrays.SparseArray([0, 1, 0, 1])})
>>> df.sparse.density
0.5
```

## pandas.core.frame.SparseFrameAccessor.from_spmatrix

```python
>>> import numpy as np
>>> import pandas as pd
>>> import scipy.sparse
>>> mat = scipy.sparse.eye(3, dtype=float)
>>> pd.DataFrame.sparse.from_spmatrix(mat)
     0    1    2
0  1.0    0    0
1    0  1.0    0
2    0    0  1.0
```

## pandas.core.frame.SparseFrameAccessor.to_coo

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"A": pd.arrays.SparseArray([0, 1, 0, 1])})
>>> df.sparse.to_coo()
<COOrdinate sparse matrix of dtype 'int64'
    with 2 stored elements and shape (4, 1)>
```

## pandas.core.frame.SparseFrameAccessor.to_dense

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"A": pd.arrays.SparseArray([0, 1, 0])})
>>> df.sparse.to_dense()
   A
0  0
1  1
2  0
```
