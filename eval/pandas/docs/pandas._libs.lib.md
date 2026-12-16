# pandas._libs.lib

Docstring examples shipped in pandas 2.3.3.

## pandas.core.base.is_scalar

```python
>>> import numpy as np
>>> import pandas as pd
>>> import datetime
>>> dt = datetime.datetime(2018, 10, 3)
>>> pd.api.types.is_scalar(dt)
True
>>> pd.api.types.is_scalar([2, 3])
False
>>> pd.api.types.is_scalar({0: 1, 2: 3})
False
>>> pd.api.types.is_scalar((0, 2))
False
>>> from fractions import Fraction
>>> pd.api.types.is_scalar(Fraction(3, 5))
True
```

## pandas.core.frame.is_float

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.api.types.is_float(1.0)
True
>>> pd.api.types.is_float(1)
False
```

## pandas.core.frame.is_iterator

```python
>>> import numpy as np
>>> import pandas as pd
>>> import datetime
>>> from pandas.api.types import is_iterator
>>> is_iterator((x for x in []))
True
>>> is_iterator([1, 2, 3])
False
>>> is_iterator(datetime.datetime(2017, 1, 1))
False
>>> is_iterator("foo")
False
>>> is_iterator(1)
False
```

## pandas.core.indexing.item_from_zerodim

```python
>>> import numpy as np
>>> import pandas as pd
>>> item_from_zerodim(1)
1
>>> item_from_zerodim('foobar')
'foobar'
>>> item_from_zerodim(np.array(1))
1
>>> item_from_zerodim(np.array([1]))
array([1])
```

## pandas.core.nanops.is_complex

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.api.types.is_complex(1 + 1j)
True
>>> pd.api.types.is_complex(1)
False
```

## pandas.io.common.is_bool

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.api.types.is_bool(True)
True
>>> pd.api.types.is_bool(1)
False
```

## pandas.io.common.is_integer

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.api.types.is_integer(1)
True
>>> pd.api.types.is_integer(1.0)
False
```

## pandas.io.sql.is_list_like

```python
>>> import numpy as np
>>> import pandas as pd
>>> import datetime
>>> from pandas.api.types import is_list_like
>>> is_list_like([1, 2, 3])
True
>>> is_list_like({1, 2, 3})
True
>>> is_list_like(datetime.datetime(2017, 1, 1))
False
>>> is_list_like("foo")
False
>>> is_list_like(1)
False
>>> is_list_like(np.array([2]))
True
>>> is_list_like(np.array(2))
False
```

## pandas.io.stata.infer_dtype

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.api.types import infer_dtype
>>> infer_dtype(['foo', 'bar'])
'string'
>>> infer_dtype(['a', np.nan, 'b'], skipna=True)
'string'
>>> infer_dtype(['a', np.nan, 'b'], skipna=False)
'mixed'
>>> infer_dtype([b'foo', b'bar'])
'bytes'
>>> infer_dtype([1, 2, 3])
'integer'
>>> infer_dtype([1, 2, 3.5])
'mixed-integer-float'
>>> infer_dtype([1.0, 2.0, 3.5])
'floating'
>>> infer_dtype(['a', 1])
'mixed-integer'
>>> from decimal import Decimal
>>> infer_dtype([Decimal(1), Decimal(2.0)])
'decimal'
>>> infer_dtype([True, False])
'boolean'
>>> infer_dtype([True, False, np.nan])
'boolean'
>>> infer_dtype([pd.Timestamp('20130101')])
'datetime'
>>> import datetime
>>> infer_dtype([datetime.date(2013, 1, 1)])
'date'
>>> infer_dtype([np.datetime64('2013-01-01')])
'datetime64'
>>> infer_dtype([datetime.timedelta(0, 1, 1)])
'timedelta'
>>> infer_dtype(pd.Series(list('aabc')).astype('category'))
'categorical'
```
