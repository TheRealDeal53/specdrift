# pandas.core.arrays.arrow.array

Docstring examples shipped in pandas 2.3.3.

## pandas.arrays.ArrowExtensionArray

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 1, None], dtype="int64[pyarrow]")
<ArrowExtensionArray>
[1, 1, <NA>]
Length: 3, dtype: int64[pyarrow]
```

## pandas.arrays.ArrowExtensionArray.all

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([True, True, pd.NA], dtype="boolean[pyarrow]").all()
True
>>> pd.array([1, 1, pd.NA], dtype="boolean[pyarrow]").all()
True
>>> pd.array([True, False, pd.NA], dtype="boolean[pyarrow]").all()
False
>>> pd.array([], dtype="boolean[pyarrow]").all()
True
>>> pd.array([pd.NA], dtype="boolean[pyarrow]").all()
True
>>> pd.array([pd.NA], dtype="float64[pyarrow]").all()
True
>>> pd.array([True, True, pd.NA], dtype="boolean[pyarrow]").all(skipna=False)
<NA>
>>> pd.array([1, 1, pd.NA], dtype="boolean[pyarrow]").all(skipna=False)
<NA>
>>> pd.array([True, False, pd.NA], dtype="boolean[pyarrow]").all(skipna=False)
False
>>> pd.array([1, 0, pd.NA], dtype="boolean[pyarrow]").all(skipna=False)
False
```

## pandas.arrays.ArrowExtensionArray.any

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([True, False, True], dtype="boolean[pyarrow]").any()
True
>>> pd.array([True, False, pd.NA], dtype="boolean[pyarrow]").any()
True
>>> pd.array([False, False, pd.NA], dtype="boolean[pyarrow]").any()
False
>>> pd.array([], dtype="boolean[pyarrow]").any()
False
>>> pd.array([pd.NA], dtype="boolean[pyarrow]").any()
False
>>> pd.array([pd.NA], dtype="float64[pyarrow]").any()
False
>>> pd.array([True, False, pd.NA], dtype="boolean[pyarrow]").any(skipna=False)
True
>>> pd.array([1, 0, pd.NA], dtype="boolean[pyarrow]").any(skipna=False)
True
>>> pd.array([False, False, pd.NA], dtype="boolean[pyarrow]").any(skipna=False)
<NA>
>>> pd.array([0, 0, pd.NA], dtype="boolean[pyarrow]").any(skipna=False)
<NA>
```

## pandas.arrays.ArrowExtensionArray.argmax

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmax()
3
```

## pandas.arrays.ArrowExtensionArray.argmin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmin()
1
```

## pandas.arrays.ArrowExtensionArray.argsort

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argsort()
array([1, 2, 0, 4, 3])
```

## pandas.arrays.ArrowExtensionArray.duplicated

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array([1, 1, 2, 3, 3], dtype="Int64").duplicated()
array([False,  True, False, False,  True])
```

## pandas.arrays.ArrowExtensionArray.equals

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr1 = pd.array([1, 2, np.nan])
>>> arr2 = pd.array([1, 2, np.nan])
>>> arr1.equals(arr2)
True
```

## pandas.arrays.ArrowExtensionArray.factorize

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

## pandas.arrays.ArrowExtensionArray.fillna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([np.nan, np.nan, 2, 3, np.nan, np.nan])
>>> arr.fillna(0)
<IntegerArray>
[0, 0, 2, 3, 0, 0]
Length: 6, dtype: Int64
```

## pandas.arrays.ArrowExtensionArray.isin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.isin([1])
<BooleanArray>
[True, False, False]
Length: 3, dtype: boolean
```

## pandas.arrays.ArrowExtensionArray.searchsorted

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 5])
>>> arr.searchsorted([4])
array([3])
```
