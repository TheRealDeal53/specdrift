# pandas._libs.tslibs.np_datetime

Docstring examples shipped in pandas 2.3.3.

## pandas.core.arrays.datetimelike.compare_mismatched_resolutions

```python
>>> import numpy as np
>>> import pandas as pd
>>> left = np.array([500], dtype="M8[Y]")
>>> right = np.array([0], dtype="M8[ns]")
>>> left < right  # <- wrong!
array([ True])
```

## pandas.errors.OutOfBoundsDatetime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.to_datetime("08335394550")
Traceback (most recent call last):
OutOfBoundsDatetime: Parsing "08335394550" to datetime overflows,
at position 0
```

## pandas.errors.OutOfBoundsTimedelta

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.date_range(start="1/1/1700", freq="B", periods=100000)
Traceback (most recent call last):
OutOfBoundsTimedelta: Cannot cast 139999 days 00:00:00
to unit='ns' without overflow.
```
