# pandas.tseries.frequencies

Docstring examples shipped in pandas 2.3.3.

## pandas.infer_freq

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.date_range(start='2020/12/01', end='2020/12/30', periods=30)
>>> pd.infer_freq(idx)
'D'
```
