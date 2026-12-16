# pandas.core.arrays.base

Docstring examples shipped in pandas 2.3.3.

## pandas.core.base.ExtensionArray.argmax

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmax()
3
```

## pandas.core.base.ExtensionArray.argmin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmin()
1
```

## pandas.core.base.ExtensionArray.argsort

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argsort()
array([1, 2, 0, 4, 3])
```

## pandas.core.base.ExtensionArray.astype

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

## pandas.core.base.ExtensionArray.copy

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

## pandas.core.base.ExtensionArray.dropna

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 2, np.nan]).dropna()
<IntegerArray>
[1, 2]
Length: 2, dtype: Int64
```

## pandas.core.base.ExtensionArray.dtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 2, 3]).dtype
Int64Dtype()
```

## pandas.core.base.ExtensionArray.duplicated

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 1, 2, 3, 3], dtype="Int64").duplicated()
array([False,  True, False, False,  True])
```

## pandas.core.base.ExtensionArray.equals

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr1 = pd.array([1, 2, np.nan])
>>> arr2 = pd.array([1, 2, np.nan])
>>> arr1.equals(arr2)
True
```

## pandas.core.base.ExtensionArray.factorize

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

## pandas.core.base.ExtensionArray.fillna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([np.nan, np.nan, 2, 3, np.nan, np.nan])
>>> arr.fillna(0)
<IntegerArray>
[0, 0, 2, 3, 0, 0]
Length: 6, dtype: Int64
```

## pandas.core.base.ExtensionArray.insert

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.insert(2, -1)
<IntegerArray>
[1, 2, -1, 3]
Length: 4, dtype: Int64
```

## pandas.core.base.ExtensionArray.interpolate

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.arrays.NumpyExtensionArray(np.array([0, 1, np.nan, 3]))
>>> arr.interpolate(method="linear",
...                 limit=3,
...                 limit_direction="forward",
...                 index=pd.Index([1, 2, 3, 4]),
...                 fill_value=1,
...                 copy=False,
...                 axis=0,
...                 limit_area="inside"
...                 )
<NumpyExtensionArray>
[0.0, 1.0, 2.0, 3.0]
Length: 4, dtype: float64
```

## pandas.core.base.ExtensionArray.isin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.isin([1])
<BooleanArray>
[True, False, False]
Length: 3, dtype: boolean
```

## pandas.core.base.ExtensionArray.isna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, np.nan, np.nan])
>>> arr.isna()
array([False, False,  True,  True])
```

## pandas.core.base.ExtensionArray.nbytes

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 2, 3]).nbytes
27
```

## pandas.core.base.ExtensionArray.ndim

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.ndim
1
```

## pandas.core.base.ExtensionArray.ravel

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 2, 3]).ravel()
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.core.base.ExtensionArray.repeat

```python
>>> import numpy as np
>>> import pandas as pd
>>> cat = pd.Categorical(['a', 'b', 'c'])
>>> cat
['a', 'b', 'c']
Categories (3, object): ['a', 'b', 'c']
>>> cat.repeat(2)
['a', 'a', 'b', 'b', 'c', 'c']
Categories (3, object): ['a', 'b', 'c']
>>> cat.repeat([1, 2, 3])
['a', 'b', 'b', 'c', 'c', 'c']
Categories (3, object): ['a', 'b', 'c']
```

## pandas.core.base.ExtensionArray.searchsorted

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 5])
>>> arr.searchsorted([4])
array([3])
```

## pandas.core.base.ExtensionArray.shape

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.shape
(3,)
```

## pandas.core.base.ExtensionArray.shift

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.shift(2)
<IntegerArray>
[<NA>, <NA>, 1]
Length: 3, dtype: Int64
```

## pandas.core.base.ExtensionArray.tolist

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.tolist()
[1, 2, 3]
```

## pandas.core.base.ExtensionArray.transpose

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 2, 3]).transpose()
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.core.base.ExtensionArray.unique

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 1, 2, 3])
>>> arr.unique()
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.core.base.ExtensionArray.view

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr2 = arr.view()
>>> arr[0] = 2
>>> arr2
<IntegerArray>
[2, 2, 3]
Length: 3, dtype: Int64
```
