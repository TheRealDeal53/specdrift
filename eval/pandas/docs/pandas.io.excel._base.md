# pandas.io.excel._base

Docstring examples shipped in pandas 2.3.3.

## pandas.ExcelFile.parse

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2, 3], [4, 5, 6]], columns=['A', 'B', 'C'])
```

## pandas.ExcelWriter

```python
>>> import numpy as np
>>> import pandas as pd
>>> import io
>>> df = pd.DataFrame([["ABC", "XYZ"]], columns=["Foo", "Bar"])
>>> buffer = io.BytesIO()
>>> with pd.ExcelWriter(buffer) as writer:
...     df.to_excel(writer)
```
