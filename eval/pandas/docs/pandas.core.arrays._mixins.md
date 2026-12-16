# pandas.core.arrays._mixins

Docstring examples shipped in pandas 2.3.3.

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.argmax

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmax()
3
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.argmin

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([3, 1, 2, 5, 4])
>>> arr.argmin()
1
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.equals

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr1 = pd.array([1, 2, np.nan])
>>> arr2 = pd.array([1, 2, np.nan])
>>> arr1.equals(arr2)
True
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.fillna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([np.nan, np.nan, 2, 3, np.nan, np.nan])
>>> arr.fillna(0)
<IntegerArray>
[0, 0, 2, 3, 0, 0]
Length: 6, dtype: Int64
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.searchsorted

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 5])
>>> arr.searchsorted([4])
array([3])
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.shift

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3])
>>> arr.shift(2)
<IntegerArray>
[<NA>, <NA>, 1]
Length: 3, dtype: Int64
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.unique

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 1, 2, 3])
>>> arr.unique()
<IntegerArray>
[1, 2, 3]
Length: 3, dtype: Int64
```

## pandas.core.arrays.numpy_.NDArrayBackedExtensionArray.view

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
