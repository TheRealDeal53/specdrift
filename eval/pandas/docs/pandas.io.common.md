# pandas.io.common

Docstring examples shipped in pandas 2.3.3.

## pandas.io.common.dedup_names

```python
>>> import numpy as np
>>> import pandas as pd
>>> dedup_names(["x", "y", "x", "x"], is_potential_multiindex=False)
['x', 'y', 'x.1', 'x.2']
```
