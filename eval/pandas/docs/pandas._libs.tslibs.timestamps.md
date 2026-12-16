# pandas._libs.tslibs.timestamps

Docstring examples shipped in pandas 2.3.3.

## pandas.Timestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp('2017-01-01T12')
Timestamp('2017-01-01 12:00:00')
>>> pd.Timestamp(1513393355.5, unit='s')
Timestamp('2017-12-16 03:02:35.500000')
>>> pd.Timestamp(1513393355, unit='s', tz='US/Pacific')
Timestamp('2017-12-15 19:02:35-0800', tz='US/Pacific')
>>> pd.Timestamp(2017, 1, 1, 12)
Timestamp('2017-01-01 12:00:00')
>>> pd.Timestamp(year=2017, month=1, day=1, hour=12)
Timestamp('2017-01-01 12:00:00')
```

## pandas.Timestamp.astimezone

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

## pandas.Timestamp.ceil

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

## pandas.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.Timestamp.ctime

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00.00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.ctime()
'Sun Jan  1 10:00:00 2023'
```

## pandas.Timestamp.date

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00.00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.date()
datetime.date(2023, 1, 1)
```

## pandas.Timestamp.dst

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2000-06-01 00:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2000-06-01 00:00:00+0200', tz='Europe/Brussels')
>>> ts.dst()
datetime.timedelta(seconds=3600)
```

## pandas.Timestamp.floor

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

## pandas.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.Timestamp.isocalendar

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.isocalendar()
datetime.IsoCalendarDate(year=2022, week=52, weekday=7)
```

## pandas.Timestamp.isoweekday

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.isoweekday()
7
```

## pandas.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.Timestamp.replace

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

## pandas.Timestamp.round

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

## pandas.Timestamp.strftime

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52.192548651')
>>> ts.strftime('%Y-%m-%d %X')
'2020-03-14 15:32:52'
```

## pandas.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.Timestamp.time

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00')
>>> ts
Timestamp('2023-01-01 10:00:00')
>>> ts.time()
datetime.time(10, 0)
```

## pandas.Timestamp.timetuple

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

## pandas.Timestamp.timetz

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.timetz()
datetime.time(10, 0, tzinfo=<DstTzInfo 'Europe/Brussels' CET+1:00:00 STD>)
```

## pandas.Timestamp.to_julian_date

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2020-03-14T15:32:52')
>>> ts.to_julian_date()
2458923.147824074
```

## pandas.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.Timestamp.toordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:50')
>>> ts
Timestamp('2023-01-01 10:00:50')
>>> ts.toordinal()
738521
```

## pandas.Timestamp.tz

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp(1584226800, unit='s', tz='Europe/Stockholm')
>>> ts.tz
<DstTzInfo 'Europe/Stockholm' CET+1:00:00 STD>
```

## pandas.Timestamp.tz_localize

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

## pandas.Timestamp.tzname

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.tzname()
'CET'
```

## pandas.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.Timestamp.utcoffset

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01 10:00:00', tz='Europe/Brussels')
>>> ts
Timestamp('2023-01-01 10:00:00+0100', tz='Europe/Brussels')
>>> ts.utcoffset()
datetime.timedelta(seconds=3600)
```

## pandas.Timestamp.utctimetuple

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

## pandas.Timestamp.weekday

```python
>>> import numpy as np
>>> import pandas as pd
>>> ts = pd.Timestamp('2023-01-01')
>>> ts
Timestamp('2023-01-01  00:00:00')
>>> ts.weekday()
6
```

## pandas.core.api.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.api.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.api.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.api.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.api.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.api.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.arrays.arrow.array.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.arrays.arrow.array.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.arrays.arrow.array.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.arrays.arrow.array.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.arrays.arrow.array.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.arrays.arrow.array.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.arrays.datetimelike.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.arrays.datetimelike.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.arrays.datetimelike.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.arrays.datetimelike.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.arrays.datetimelike.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.arrays.datetimelike.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.arrays.datetimes.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.arrays.datetimes.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.arrays.datetimes.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.arrays.datetimes.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.arrays.datetimes.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.arrays.datetimes.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.computation.ops.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.computation.ops.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.computation.ops.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.computation.ops.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.computation.ops.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.computation.ops.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.computation.pytables.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.computation.pytables.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.computation.pytables.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.computation.pytables.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.computation.pytables.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.computation.pytables.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.computation.scope.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.computation.scope.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.computation.scope.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.computation.scope.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.computation.scope.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.computation.scope.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.dtypes.cast.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.dtypes.cast.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.dtypes.cast.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.dtypes.cast.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.dtypes.cast.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.dtypes.cast.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.dtypes.dtypes.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.dtypes.dtypes.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.dtypes.dtypes.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.dtypes.dtypes.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.dtypes.dtypes.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.dtypes.dtypes.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.generic.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.generic.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.generic.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.generic.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.generic.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.generic.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.groupby.groupby.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.groupby.groupby.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.groupby.groupby.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.groupby.groupby.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.groupby.groupby.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.groupby.groupby.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.indexes.datetimes.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.indexes.datetimes.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.indexes.datetimes.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.indexes.datetimes.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.indexes.datetimes.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.indexes.datetimes.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.indexes.interval.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.indexes.interval.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.indexes.interval.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.indexes.interval.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.indexes.interval.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.indexes.interval.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.internals.managers.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.internals.managers.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.internals.managers.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.internals.managers.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.internals.managers.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.internals.managers.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.methods.describe.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.methods.describe.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.methods.describe.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.methods.describe.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.methods.describe.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.methods.describe.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.ops.array_ops.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.ops.array_ops.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.ops.array_ops.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.ops.array_ops.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.ops.array_ops.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.ops.array_ops.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.resample.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.resample.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.resample.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.resample.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.resample.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.resample.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.core.reshape.tile.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.core.reshape.tile.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.core.reshape.tile.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.core.reshape.tile.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.core.reshape.tile.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.core.reshape.tile.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.io.formats.format.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.io.formats.format.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.io.formats.format.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.io.formats.format.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.io.formats.format.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.io.formats.format.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.io.sas.sas7bdat.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.io.sas.sas7bdat.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.io.sas.sas7bdat.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.io.sas.sas7bdat.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.io.sas.sas7bdat.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.io.sas.sas7bdat.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```

## pandas.io.stata.Timestamp.combine

```python
>>> import numpy as np
>>> import pandas as pd
>>> from datetime import date, time
>>> pd.Timestamp.combine(date(2020, 3, 14), time(15, 30, 15))
Timestamp('2020-03-14 15:30:15')
```

## pandas.io.stata.Timestamp.fromordinal

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.fromordinal(737425)
Timestamp('2020-01-01 00:00:00')
```

## pandas.io.stata.Timestamp.now

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.now()
NaT
```

## pandas.io.stata.Timestamp.strptime

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.strptime("2023-01-01", "%d/%m/%y")
Traceback (most recent call last):
NotImplementedError
```

## pandas.io.stata.Timestamp.today

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.NaT.today()
NaT
```

## pandas.io.stata.Timestamp.utcfromtimestamp

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Timestamp.utcfromtimestamp(1584199972)
Timestamp('2020-03-14 15:32:52+0000', tz='UTC')
```
