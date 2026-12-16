# pandas._libs.tslibs.parsing

Docstring examples shipped in pandas 2.3.3.

## pandas.tseries.api.guess_datetime_format

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.tseries.api import guess_datetime_format
>>> guess_datetime_format('09/13/2023')
'%m/%d/%Y'
>>> guess_datetime_format('2023|September|13')
```
