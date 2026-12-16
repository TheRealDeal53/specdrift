# pandas.core.groupby.indexing

Docstring examples shipped in pandas 2.3.3.

## pandas.core.groupby.indexing.GroupByPositionalSelector

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([["a", 1], ["a", 2], ["a", 3], ["b", 4], ["b", 5]],
...                   columns=["A", "B"])
>>> df.groupby("A")._positional_selector[1:2]
   A  B
1  a  2
4  b  5
>>> df.groupby("A")._positional_selector[1, -1]
   A  B
1  a  2
2  a  3
4  b  5
```
