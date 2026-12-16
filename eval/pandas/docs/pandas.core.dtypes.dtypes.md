# pandas.core.dtypes.dtypes

Docstring examples shipped in pandas 2.3.3.

## pandas.ArrowDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> import pyarrow as pa
>>> pd.ArrowDtype(pa.int64())
int64[pyarrow]
>>> pd.ArrowDtype(pa.timestamp("s", tz="America/New_York"))
timestamp[s, tz=America/New_York][pyarrow]
>>> pd.ArrowDtype(pa.list_(pa.int64()))
list<item: int64>[pyarrow]
```

## pandas.CategoricalDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> t = pd.CategoricalDtype(categories=['b', 'a'], ordered=True)
>>> pd.Series(['a', 'b', 'a', 'c'], dtype=t)
0      a
1      b
2      a
3    NaN
dtype: category
Categories (2, object): ['b' < 'a']
>>> pd.CategoricalDtype(pd.DatetimeIndex([])).categories.dtype
dtype('<M8[ns]')
```

## pandas.CategoricalDtype.categories

```python
>>> import numpy as np
>>> import pandas as pd
>>> cat_type = pd.CategoricalDtype(categories=['a', 'b'], ordered=True)
>>> cat_type.categories
Index(['a', 'b'], dtype='object')
```

## pandas.CategoricalDtype.ordered

```python
>>> import numpy as np
>>> import pandas as pd
>>> cat_type = pd.CategoricalDtype(categories=['a', 'b'], ordered=True)
>>> cat_type.ordered
True
>>> cat_type = pd.CategoricalDtype(categories=['a', 'b'], ordered=False)
>>> cat_type.ordered
False
```

## pandas.DatetimeTZDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> from zoneinfo import ZoneInfo
>>> pd.DatetimeTZDtype(tz=ZoneInfo('UTC'))
datetime64[ns, UTC]
>>> pd.DatetimeTZDtype(tz=ZoneInfo('Europe/Paris'))
datetime64[ns, Europe/Paris]
```

## pandas.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.DatetimeTZDtype.tz

```python
>>> import numpy as np
>>> import pandas as pd
>>> from zoneinfo import ZoneInfo
>>> dtype = pd.DatetimeTZDtype(tz=ZoneInfo('America/Los_Angeles'))
>>> dtype.tz
zoneinfo.ZoneInfo(key='America/Los_Angeles')
```

## pandas.DatetimeTZDtype.unit

```python
>>> import numpy as np
>>> import pandas as pd
>>> from zoneinfo import ZoneInfo
>>> dtype = pd.DatetimeTZDtype(tz=ZoneInfo('America/Los_Angeles'))
>>> dtype.unit
'ns'
```

## pandas.IntervalDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalDtype(subtype='int64', closed='both')
interval[int64, both]
```

## pandas.IntervalDtype.subtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> dtype = pd.IntervalDtype(subtype='int64', closed='both')
>>> dtype.subtype
dtype('int64')
```

## pandas.PeriodDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.PeriodDtype(freq='D')
period[D]
>>> pd.PeriodDtype(freq=pd.offsets.MonthEnd())
period[M]
```

## pandas.PeriodDtype.freq

```python
>>> import numpy as np
>>> import pandas as pd
>>> dtype = pd.PeriodDtype(freq='D')
>>> dtype.freq
<Day>
```

## pandas.SparseDtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> ser = pd.Series([1, 0, 0], dtype=pd.SparseDtype(dtype=int, fill_value=0))
>>> ser
0    1
1    0
2    0
dtype: Sparse[int64, 0]
>>> ser.sparse.density
0.3333333333333333
```

## pandas.SparseDtype.update_dtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> SparseDtype(int, 0).update_dtype(float)
Sparse[float64, 0.0]
>>> SparseDtype(int, 1).update_dtype(SparseDtype(float, np.nan))
Sparse[float64, nan]
```

## pandas.api.types.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.algorithms.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.api.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.arrays.arrow.array.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.arrays.datetimelike.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.arrays.datetimes.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.arrays.numpy_.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.arrays.period.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.arrays.sparse.array.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.construction.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.dtypes.astype.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.dtypes.cast.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.dtypes.dtypes.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.dtypes.dtypes.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.dtypes.missing.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.generic.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.indexes.accessors.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.indexes.datetimes.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.indexes.interval.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.interchange.column.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.interchange.utils.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.internals.api.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.internals.blocks.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.internals.blocks.NumpyEADtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> import re
>>> @classmethod
... def construct_from_string(cls, string):
...     pattern = re.compile(r"^my_type\[(?P<arg_name>.+)\]$")
...     match = pattern.match(string)
...     if match:
...         return cls(**match.groupdict())
...     else:
...         raise TypeError(
...             f"Cannot construct a '{cls.__name__}' from '{string}'"
...         )
```

## pandas.core.internals.managers.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.methods.describe.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.missing.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.reshape.merge.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.reshape.tile.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.core.window.ewm.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.io.formats.format.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.io.pytables.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```

## pandas.io.sql.DatetimeTZDtype.construct_from_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> DatetimeTZDtype.construct_from_string('datetime64[ns, UTC]')
datetime64[ns, UTC]
```
