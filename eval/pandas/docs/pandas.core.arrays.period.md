# pandas.core.arrays.period

Docstring examples shipped in pandas 2.3.3.

## pandas.arrays.PeriodArray

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.arrays.PeriodArray(pd.PeriodIndex(['2023-01-01',
...                                       '2023-01-02'], freq='D'))
<PeriodArray>
['2023-01-01', '2023-01-02']
Length: 2, dtype: period[D]
```

## pandas.arrays.PeriodArray.asfreq

```python
>>> import numpy as np
>>> import pandas as pd
>>> pidx = pd.period_range('2010-01-01', '2015-01-01', freq='Y')
>>> pidx
PeriodIndex(['2010', '2011', '2012', '2013', '2014', '2015'],
dtype='period[Y-DEC]')
>>> pidx.asfreq('M')
PeriodIndex(['2010-12', '2011-12', '2012-12', '2013-12', '2014-12',
'2015-12'], dtype='period[M]')
>>> pidx.asfreq('M', how='S')
PeriodIndex(['2010-01', '2011-01', '2012-01', '2013-01', '2014-01',
'2015-01'], dtype='period[M]')
```

## pandas.arrays.PeriodArray.astype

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

## pandas.arrays.PeriodArray.day

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(['2020-01-31', '2020-02-28'], freq='D')
>>> idx.day
Index([31, 28], dtype='int64')
```

## pandas.arrays.PeriodArray.dayofyear

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01-10", "2023-02-01", "2023-03-01"], freq="D")
>>> idx.dayofyear
Index([10, 32, 60], dtype='int64')
>>> idx = pd.PeriodIndex(["2023", "2024", "2025"], freq="Y")
>>> idx
PeriodIndex(['2023', '2024', '2025'], dtype='period[Y-DEC]')
>>> idx.dayofyear
Index([365, 366, 365], dtype='int64')
```

## pandas.arrays.PeriodArray.daysinmonth

```python
>>> import numpy as np
>>> import pandas as pd
>>> period = pd.period_range('2020-1-1 00:00', '2020-3-1 00:00', freq='M')
>>> s = pd.Series(period)
>>> s
0   2020-01
1   2020-02
2   2020-03
dtype: period[M]
>>> s.dt.days_in_month
0    31
1    29
2    31
dtype: int64
>>> idx = pd.PeriodIndex(["2023-01", "2023-02", "2023-03"], freq="M")
>>> idx.days_in_month   # It can be also entered as `daysinmonth`
Index([31, 28, 31], dtype='int64')
```

## pandas.arrays.PeriodArray.fillna

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([np.nan, np.nan, 2, 3, np.nan, np.nan])
>>> arr.fillna(0)
<IntegerArray>
[0, 0, 2, 3, 0, 0]
Length: 6, dtype: Int64
```

## pandas.arrays.PeriodArray.hour

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01-01 10:00", "2023-01-01 11:00"], freq='h')
>>> idx.hour
Index([10, 11], dtype='int64')
```

## pandas.arrays.PeriodArray.is_leap_year

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023", "2024", "2025"], freq="Y")
>>> idx.is_leap_year
array([False,  True, False])
```

## pandas.arrays.PeriodArray.minute

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01-01 10:30:00",
...                       "2023-01-01 11:50:00"], freq='min')
>>> idx.minute
Index([30, 50], dtype='int64')
```

## pandas.arrays.PeriodArray.month

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01", "2023-02", "2023-03"], freq="M")
>>> idx.month
Index([1, 2, 3], dtype='int64')
```

## pandas.arrays.PeriodArray.quarter

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01", "2023-02", "2023-03"], freq="M")
>>> idx.quarter
Index([1, 1, 1], dtype='int64')
```

## pandas.arrays.PeriodArray.searchsorted

```python
>>> import numpy as np
>>> import pandas as pd
>>> arr = pd.array([1, 2, 3, 5])
>>> arr.searchsorted([4])
array([3])
```

## pandas.arrays.PeriodArray.second

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01-01 10:00:30",
...                       "2023-01-01 10:00:31"], freq='s')
>>> idx.second
Index([30, 31], dtype='int64')
```

## pandas.arrays.PeriodArray.to_timestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01", "2023-02", "2023-03"], freq="M")
>>> idx.to_timestamp()
DatetimeIndex(['2023-01-01', '2023-02-01', '2023-03-01'],
dtype='datetime64[ns]', freq='MS')
```

## pandas.arrays.PeriodArray.week

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01", "2023-02", "2023-03"], freq="M")
>>> idx.week  # It can be written `weekofyear`
Index([5, 9, 13], dtype='int64')
```

## pandas.arrays.PeriodArray.weekday

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023-01-01", "2023-01-02", "2023-01-03"], freq="D")
>>> idx.weekday
Index([6, 0, 1], dtype='int64')
```

## pandas.arrays.PeriodArray.year

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.PeriodIndex(["2023", "2024", "2025"], freq="Y")
>>> idx.year
Index([2023, 2024, 2025], dtype='int64')
```

## pandas.core.arrays.period_array

```python
>>> import numpy as np
>>> import pandas as pd
>>> period_array([pd.Period('2017', freq='Y'),
...               pd.Period('2018', freq='Y')])
<PeriodArray>
['2017', '2018']
Length: 2, dtype: period[Y-DEC]
>>> period_array([pd.Period('2017', freq='Y'),
...               pd.Period('2018', freq='Y'),
...               pd.NaT])
<PeriodArray>
['2017', '2018', 'NaT']
Length: 3, dtype: period[Y-DEC]
>>> period_array([2000, 2001, 2002], freq='D')
<PeriodArray>
['2000-01-01', '2001-01-01', '2002-01-01']
Length: 3, dtype: period[D]
>>> period_array(['2000-Q1', '2000-Q2', '2000-Q3', '2000-Q4'], freq='Q')
<PeriodArray>
['2000Q1', '2000Q2', '2000Q3', '2000Q4']
Length: 4, dtype: period[Q-DEC]
```
