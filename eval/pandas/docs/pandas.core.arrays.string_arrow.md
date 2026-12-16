# pandas.core.arrays.string_arrow

Docstring examples shipped in pandas 2.3.3.

## pandas.arrays.ArrowStringArray

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array(['This is', 'some text', None, 'data.'], dtype="string[pyarrow]")
<ArrowStringArray>
['This is', 'some text', <NA>, 'data.']
Length: 4, dtype: string
```

## pandas.arrays.ArrowStringArray.astype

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

## pandas.arrays.ArrowStringArray.insert

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.insert(2, -1)
<IntegerArray>
[1, 2, -1, 3]
Length: 4, dtype: Int64
```

## pandas.arrays.ArrowStringArray.isin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.isin([1])
<BooleanArray>
[True, False, False]
Length: 3, dtype: boolean
```

## pandas.core.groupby.groupby.ArrowStringArrayNumpySemantics

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.array(['This is', 'some text', None, 'data.'], dtype="string[pyarrow]")
<ArrowStringArray>
['This is', 'some text', <NA>, 'data.']
Length: 4, dtype: string
```
