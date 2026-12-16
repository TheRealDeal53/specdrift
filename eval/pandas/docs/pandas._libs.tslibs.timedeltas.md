# pandas._libs.tslibs.timedeltas

Docstring examples shipped in pandas 2.3.3.

## pandas.Timedelta

```python
>>> import numpy as np
>>> import pandas as pd
>>> td = pd.Timedelta(1, "d")
>>> td
Timedelta('1 days 00:00:00')
>>> td2 = pd.Timedelta(days=1)
>>> td2
Timedelta('1 days 00:00:00')
```

## pandas.Timedelta.ceil

```python
>>> import numpy as np
>>> import pandas as pd
>>> td = pd.Timedelta('1001ms')
>>> td
Timedelta('0 days 00:00:01.001000')
>>> td.ceil('s')
Timedelta('0 days 00:00:02')
```

## pandas.Timedelta.floor

```python
>>> import numpy as np
>>> import pandas as pd
>>> td = pd.Timedelta('1001ms')
>>> td
Timedelta('0 days 00:00:01.001000')
>>> td.floor('s')
Timedelta('0 days 00:00:01')
```

## pandas.Timedelta.round

```python
>>> import numpy as np
>>> import pandas as pd
>>> td = pd.Timedelta('1001ms')
>>> td
Timedelta('0 days 00:00:01.001000')
>>> td.round('s')
Timedelta('0 days 00:00:01')
```
