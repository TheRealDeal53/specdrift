# pandas.core.nanops

Docstring examples shipped in pandas 2.3.3.

## pandas.core.nanops.nanall

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, 2, np.nan])
>>> nanops.nanall(s.values)
True
>>> from pandas.core import nanops
>>> s = pd.Series([1, 0])
>>> nanops.nanall(s.values)
False
```

## pandas.core.nanops.nanany

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, 2])
>>> nanops.nanany(s.values)
True
>>> from pandas.core import nanops
>>> s = pd.Series([np.nan])
>>> nanops.nanany(s.values)
False
```

## pandas.core.nanops.nanargmax

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> arr = np.array([1, 2, 3, np.nan, 4])
>>> nanops.nanargmax(arr)
4
>>> arr = np.array(range(12), dtype=np.float64).reshape(4, 3)
>>> arr[2:, 2] = np.nan
>>> arr
array([[ 0.,  1.,  2.],
       [ 3.,  4.,  5.],
       [ 6.,  7., nan],
       [ 9., 10., nan]])
>>> nanops.nanargmax(arr, axis=1)
array([2, 2, 1, 1])
```

## pandas.core.nanops.nanargmin

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> arr = np.array([1, 2, 3, np.nan, 4])
>>> nanops.nanargmin(arr)
0
>>> arr = np.array(range(12), dtype=np.float64).reshape(4, 3)
>>> arr[2:, 0] = np.nan
>>> arr
array([[ 0.,  1.,  2.],
       [ 3.,  4.,  5.],
       [nan,  7.,  8.],
       [nan, 10., 11.]])
>>> nanops.nanargmin(arr, axis=1)
array([0, 0, 1, 1])
```

## pandas.core.nanops.nankurt

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 1, 3, 2])
>>> nanops.nankurt(s.values)
-1.2892561983471076
```

## pandas.core.nanops.nanmean

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, 2, np.nan])
>>> nanops.nanmean(s.values)
1.5
```

## pandas.core.nanops.nanmedian

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 2, 2])
>>> nanops.nanmedian(s.values)
2.0
```

## pandas.core.nanops.nanprod

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, 2, 3, np.nan])
>>> nanops.nanprod(s.values)
6.0
```

## pandas.core.nanops.nansem

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 2, 3])
>>> nanops.nansem(s.values)
 0.5773502691896258
```

## pandas.core.nanops.nanskew

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 1, 2])
>>> nanops.nanskew(s.values)
1.7320508075688787
```

## pandas.core.nanops.nanstd

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 2, 3])
>>> nanops.nanstd(s.values)
1.0
```

## pandas.core.nanops.nansum

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, 2, np.nan])
>>> nanops.nansum(s.values)
3.0
```

## pandas.core.nanops.nanvar

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core import nanops
>>> s = pd.Series([1, np.nan, 2, 3])
>>> nanops.nanvar(s.values)
1.0
```
