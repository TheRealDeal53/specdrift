# pandas.core.util.hashing

Docstring examples shipped in pandas 2.3.3.

## pandas.core.util.hashing.hash_array

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.util.hash_array(np.array([1, 2, 3]))
array([ 6238072747940578789, 15839785061582574730,  2185194620014831856],
  dtype=uint64)
```

## pandas.core.util.hashing.hash_pandas_object

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.util.hash_pandas_object(pd.Series([1, 2, 3]))
0    14639053686158035780
1     3869563279212530728
2      393322362522515241
dtype: uint64
```
