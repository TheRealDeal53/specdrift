# pandas._libs.tslibs.nattype

Docstring examples shipped in pandas 2.3.3.

## pandas.NaT

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.DataFrame([pd.Timestamp("2023"), np.nan], columns=["col_1"])
        col_1
0  2023-01-01
1         NaT
```

## pandas.api.typing.NaTType

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.DataFrame([pd.Timestamp("2023"), np.nan], columns=["col_1"])
        col_1
0  2023-01-01
1         NaT
```

## pandas.api.typing.NaTType.as_unit

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 00:00:00.01')
>>> ts
Timestamp('2023-01-01 00:00:00.010000')
>>> ts.unit
'ms'
>>> ts = ts.as_unit('s')
>>> ts
Timestamp('2023-01-01 00:00:00')
>>> ts.unit
's'
```

## pandas.api.typing.NaTType.astimezone

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651', tz='UTC')
>>> ts
Timestamp('2020-03-14 15:32:52.192548651+0000', tz='UTC')
>>> ts.tz_convert(tz='Asia/Tokyo')
Timestamp('2020-03-15 00:32:52.192548651+0900', tz='Asia/Tokyo')
>>> ts.astimezone(tz='Asia/Tokyo')
Timestamp('2020-03-15 00:32:52.192548651+0900', tz='Asia/Tokyo')
>>> pd.NaT.tz_convert(tz='Asia/Tokyo')
NaT
```

## pandas.api.typing.NaTType.ceil

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.ceil(freq='h') # hour
Timestamp('2020-03-14 16:00:00')
>>> ts.ceil(freq='min') # minute
Timestamp('2020-03-14 15:33:00')
>>> ts.ceil(freq='s') # seconds
Timestamp('2020-03-14 15:32:53')
>>> ts.ceil(freq='us') # microseconds
Timestamp('2020-03-14 15:32:52.192549')
>>> ts.ceil(freq='5min')
Timestamp('2020-03-14 15:35:00')
>>> ts.ceil(freq='1h30min')
Timestamp('2020-03-14 16:30:00')
>>> pd.NaT.ceil()
NaT
>>> ts_tz = pd.Timestamp("2021-10-31 01:30:00").tz_localize("Europe/Amsterdam")
>>> ts_tz.ceil("h", ambiguous=False)
Timestamp('2021-10-31 02:00:00+0100', tz='Europe/Amsterdam')
>>> ts_tz.ceil("h", ambiguous=True)
Timestamp('2021-10-31 02:00:00+0200', tz='Europe/Amsterdam')
```

## pandas.api.typing.NaTType.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.api.typing.NaTType.ctime

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00.00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.ctime()
'Sun Jan  1 10:00:00 2023'
```

## pandas.api.typing.NaTType.date

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00.00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.date()
datetime.date(2023, 1, 1)
```

## pandas.api.typing.NaTType.day_name

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.day_name()
'Saturday'
>>> pd.NaT.day_name()
nan
```

## pandas.api.typing.NaTType.dst

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2000-06-01 00:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2000-06-01 00:00:00+0200', tz='Europe/Brussels')
>>> ts.dst()
datetime.timedelta(seconds=3600)
```

## pandas.api.typing.NaTType.floor

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.floor(freq='h') # hour
Timestamp('2020-03-14 15:00:00')
>>> ts.floor(freq='min') # minute
Timestamp('2020-03-14 15:32:00')
>>> ts.floor(freq='s') # seconds
Timestamp('2020-03-14 15:32:52')
>>> ts.floor(freq='ns') # nanoseconds
Timestamp('2020-03-14 15:32:52.192548651')
>>> ts.floor(freq='5min')
Timestamp('2020-03-14 15:30:00')
>>> ts.floor(freq='1h30min')
Timestamp('2020-03-14 15:00:00')
>>> pd.NaT.floor()
NaT
>>> ts_tz = pd.Timestamp("2021-10-31 03:30:00").tz_localize("Europe/Amsterdam")
>>> ts_tz.floor("2h", ambiguous=False)
Timestamp('2021-10-31 02:00:00+0100', tz='Europe/Amsterdam')
>>> ts_tz.floor("2h", ambiguous=True)
Timestamp('2021-10-31 02:00:00+0200', tz='Europe/Amsterdam')
```

## pandas.api.typing.NaTType.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.api.typing.NaTType.isocalendar

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.isocalendar()
datetime.IsoCalendarDate(year=2022, week=52, weekday=7)
```

## pandas.api.typing.NaTType.isoweekday

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.isoweekday()
7
```

## pandas.api.typing.NaTType.month_name

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.month_name()
'March'
>>> pd.NaT.month_name()
nan
```

## pandas.api.typing.NaTType.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.api.typing.NaTType.replace

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651', tz='UTC')
>>> ts
Timestamp('2020-03-14 15:32:52.192548651+0000', tz='UTC')
>>> ts.replace(year=1999, hour=10)
Timestamp('1999-03-14 10:32:52.192548651+0000', tz='UTC')
>>> import pytz
>>> ts.replace(tzinfo=pytz.timezone('US/Pacific'))
Timestamp('2020-03-14 15:32:52.192548651-0700', tz='US/Pacific')
>>> pd.NaT.replace(tzinfo=pytz.timezone('US/Pacific'))
NaT
```

## pandas.api.typing.NaTType.round

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.round(freq='h') # hour
Timestamp('2020-03-14 16:00:00')
>>> ts.round(freq='min') # minute
Timestamp('2020-03-14 15:33:00')
>>> ts.round(freq='s') # seconds
Timestamp('2020-03-14 15:32:52')
>>> ts.round(freq='ms') # milliseconds
Timestamp('2020-03-14 15:32:52.193000')
>>> ts.round(freq='5min')
Timestamp('2020-03-14 15:35:00')
>>> ts.round(freq='1h30min')
Timestamp('2020-03-14 15:00:00')
>>> pd.NaT.round()
NaT
>>> ts_tz = pd.Timestamp("2021-10-31 01:30:00").tz_localize("Europe/Amsterdam")
>>> ts_tz.round("h", ambiguous=False)
Timestamp('2021-10-31 02:00:00+0100', tz='Europe/Amsterdam')
>>> ts_tz.round("h", ambiguous=True)
Timestamp('2021-10-31 02:00:00+0200', tz='Europe/Amsterdam')
```

## pandas.api.typing.NaTType.strftime

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.strftime('%Y-%m-%d %X')
'2020-03-14 15:32:52'
```

## pandas.api.typing.NaTType.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.api.typing.NaTType.time

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.time()
datetime.time(10, 0)
```

## pandas.api.typing.NaTType.timestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548')
>>> ts.timestamp()
1584199972.192548
```

## pandas.api.typing.NaTType.timetuple

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.timetuple()
time.struct_time(tm_year=2023, tm_mon=1, tm_mday=1,
tm_hour=10, tm_min=0, tm_sec=0, tm_wday=6, tm_yday=1, tm_isdst=-1)
```

## pandas.api.typing.NaTType.timetz

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.timetz()
datetime.time(10, 0, tzinfo=<DstTzInfo 'Europe/Brussels' CET+1:00:00 STD>)
```

## pandas.api.typing.NaTType.to_pydatetime

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548')
>>> ts.to_pydatetime()
datetime.datetime(2020, 3, 14, 15, 32, 52, 192548)
>>> pd.NaT.to_pydatetime()
NaT
```

## pandas.api.typing.NaTType.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.api.typing.NaTType.toordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:50')
>>> ts
Timestamp('2023-01-01 10:00:50')
>>> ts.toordinal()
738521
```

## pandas.api.typing.NaTType.total_seconds

```python
>>> import numpy as np
>>> import pandas as pd
>>> td = pd.Timedelta('1min')
>>> td
Timedelta('0 days 00:01:00')
>>> td.total_seconds()
60.0
```

## pandas.api.typing.NaTType.tz_convert

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651', tz='UTC')
>>> ts
Timestamp('2020-03-14 15:32:52.192548651+0000', tz='UTC')
>>> ts.tz_convert(tz='Asia/Tokyo')
Timestamp('2020-03-15 00:32:52.192548651+0900', tz='Asia/Tokyo')
>>> ts.astimezone(tz='Asia/Tokyo')
Timestamp('2020-03-15 00:32:52.192548651+0900', tz='Asia/Tokyo')
>>> pd.NaT.tz_convert(tz='Asia/Tokyo')
NaT
```

## pandas.api.typing.NaTType.tz_localize

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts
Timestamp('2020-03-14 15:32:52.192548651')
>>> ts.tz_localize(tz='Europe/Stockholm')
Timestamp('2020-03-14 15:32:52.192548651+0100', tz='Europe/Stockholm')
>>> pd.NaT.tz_localize()
NaT
```

## pandas.api.typing.NaTType.tzname

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.tzname()
'CET'
```

## pandas.api.typing.NaTType.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.api.typing.NaTType.utcoffset

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.utcoffset()
datetime.timedelta(seconds=3600)
```

## pandas.api.typing.NaTType.utctimetuple

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.utctimetuple()
time.struct_time(tm_year=2023, tm_mon=1, tm_mday=1, tm_hour=9,
tm_min=0, tm_sec=0, tm_wday=6, tm_yday=1, tm_isdst=0)
```

## pandas.api.typing.NaTType.weekday

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01')
>>> ts
Timestamp('2023-01-01  00:00:00')
>>> ts.weekday()
6
```
