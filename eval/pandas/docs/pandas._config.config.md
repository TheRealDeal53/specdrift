# pandas._config.config

Docstring examples shipped in pandas 2.3.3.

## pandas.errors.OptionError

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.options.context
Traceback (most recent call last):
OptionError: No such option
```

## pandas.option_context

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas import option_context
>>> with option_context('display.max_rows', 10, 'display.max_columns', 5):
...     pass
```

## pandas.set_option

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.set_option('display.max_columns', 4)
>>> df = pd.DataFrame([[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]])
>>> df
   0  1  ...  3   4
0  1  2  ...  4   5
1  6  7  ...  9  10
[2 rows x 5 columns]
>>> pd.reset_option('display.max_columns')
```
