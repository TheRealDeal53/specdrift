# pandas.core.flags

Docstring examples shipped in pandas 2.3.3.

## pandas.Flags

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame()
>>> df.flags
<Flags(allows_duplicate_labels=True)>
>>> df.flags.allows_duplicate_labels = False
>>> df.flags
<Flags(allows_duplicate_labels=False)>
>>> df.flags['allows_duplicate_labels'] = True
>>> df.flags
<Flags(allows_duplicate_labels=True)>
```

## pandas.Flags.allows_duplicate_labels

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"A": [1, 2]}, index=['a', 'a'])
>>> df.flags.allows_duplicate_labels
True
>>> df.flags.allows_duplicate_labels = False
Traceback (most recent call last):
     ...
pandas.errors.DuplicateLabelError: Index has duplicates.
      positions
label
a        [0, 1]
```
