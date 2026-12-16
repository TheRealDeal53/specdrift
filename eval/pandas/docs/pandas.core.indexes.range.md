# pandas.core.indexes.range

Docstring examples shipped in pandas 2.3.3.

## pandas.RangeIndex

```python
>>> import numpy as np
>>> import pandas as pd
>>> list(pd.RangeIndex(5))
[0, 1, 2, 3, 4]
>>> list(pd.RangeIndex(-2, 4))
[-2, -1, 0, 1, 2, 3]
>>> list(pd.RangeIndex(0, 10, 2))
[0, 2, 4, 6, 8]
>>> list(pd.RangeIndex(2, -10, -3))
[2, -1, -4, -7]
>>> list(pd.RangeIndex(0))
[]
>>> list(pd.RangeIndex(1, 0))
[]
```

## pandas.RangeIndex.all

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.Index([1, 2, 3]).all()
True
>>> pd.Index([0, 1, 2]).all()
False
```

## pandas.RangeIndex.any

```python
>>> import numpy as np
>>> import pandas as pd
>>> index = pd.Index([0, 1, 2])
>>> index.any()
True
>>> index = pd.Index([0, 0, 0])
>>> index.any()
False
```

## pandas.RangeIndex.copy

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index(['a', 'b', 'c'])
>>> new_idx = idx.copy()
>>> idx is new_idx
False
```

## pandas.RangeIndex.delete

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index(['a', 'b', 'c'])
>>> idx.delete(1)
Index(['a', 'c'], dtype='object')
>>> idx = pd.Index(['a', 'b', 'c'])
>>> idx.delete([0, 2])
Index(['b'], dtype='object')
```

## pandas.RangeIndex.factorize

```python
>>> import numpy as np
>>> import pandas as pd
>>> codes, uniques = pd.factorize(np.array(['b', 'b', 'a', 'c', 'b'], dtype="O"))
>>> codes
array([0, 0, 1, 2, 0])
>>> uniques
array(['b', 'a', 'c'], dtype=object)
>>> codes, uniques = pd.factorize(np.array(['b', 'b', 'a', 'c', 'b'], dtype="O"),
...                               sort=True)
>>> codes
array([1, 1, 0, 2, 1])
>>> uniques
array(['a', 'b', 'c'], dtype=object)
>>> codes, uniques = pd.factorize(np.array(['b', None, 'a', 'c', 'b'], dtype="O"))
>>> codes
array([ 0, -1,  1,  2,  0])
>>> uniques
array(['b', 'a', 'c'], dtype=object)
>>> cat = pd.Categorical(['a', 'a', 'c'], categories=['a', 'b', 'c'])
>>> codes, uniques = pd.factorize(cat)
>>> codes
array([0, 0, 1])
>>> uniques
['a', 'c']
Categories (3, object): ['a', 'b', 'c']
>>> cat = pd.Series(['a', 'a', 'c'])
>>> codes, uniques = pd.factorize(cat)
>>> codes
array([0, 0, 1])
>>> uniques
Index(['a', 'c'], dtype='object')
>>> values = np.array([1, 2, 1, np.nan])
>>> codes, uniques = pd.factorize(values)  # default: use_na_sentinel=True
>>> codes
array([ 0,  1,  0, -1])
>>> uniques
array([1., 2.])
>>> codes, uniques = pd.factorize(values, use_na_sentinel=False)
>>> codes
array([0, 1, 0, 2])
>>> uniques
array([ 1.,  2., nan])
```

## pandas.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.RangeIndex.get_loc

```python
>>> import numpy as np
>>> import pandas as pd
>>> unique_index = pd.Index(list('abc'))
>>> unique_index.get_loc('b')
1
>>> monotonic_index = pd.Index(list('abbc'))
>>> monotonic_index.get_loc('b')
slice(1, 3, None)
>>> non_monotonic_index = pd.Index(list('abcb'))
>>> non_monotonic_index.get_loc('b')
array([False,  True, False,  True])
```

## pandas.RangeIndex.insert

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index(['a', 'b', 'c'])
>>> idx.insert(1, 'x')
Index(['a', 'x', 'b', 'c'], dtype='object')
```

## pandas.RangeIndex.sort_values

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index([10, 100, 1, 1000])
>>> idx
Index([10, 100, 1, 1000], dtype='int64')
>>> idx.sort_values()
Index([1, 10, 100, 1000], dtype='int64')
>>> idx.sort_values(ascending=False, return_indexer=True)
(Index([1000, 100, 10, 1], dtype='int64'), array([3, 1, 0, 2]))
```

## pandas.RangeIndex.start

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.RangeIndex(5)
>>> idx.start
0
>>> idx = pd.RangeIndex(2, -10, -3)
>>> idx.start
2
```

## pandas.RangeIndex.step

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.RangeIndex(5)
>>> idx.step
1
>>> idx = pd.RangeIndex(2, -10, -3)
>>> idx.step
-3
>>> idx = pd.RangeIndex(1, 0)
>>> idx.step
1
```

## pandas.RangeIndex.stop

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.RangeIndex(5)
>>> idx.stop
5
>>> idx = pd.RangeIndex(2, -10, -3)
>>> idx.stop
-10
```

## pandas.RangeIndex.symmetric_difference

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx1 = pd.Index([1, 2, 3, 4])
>>> idx2 = pd.Index([2, 3, 4, 5])
>>> idx1.symmetric_difference(idx2)
Index([1, 5], dtype='int64')
```

## pandas.RangeIndex.take

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index(['a', 'b', 'c'])
>>> idx.take([2, 2, 1, 2])
Index(['c', 'c', 'b', 'c'], dtype='object')
```

## pandas.RangeIndex.tolist

```python
>>> import numpy as np
>>> import pandas as pd
>>> s = pd.Series([1, 2, 3])
>>> s.to_list()
[1, 2, 3]
>>> idx = pd.Index([1, 2, 3])
>>> idx
Index([1, 2, 3], dtype='int64')
>>> idx.to_list()
[1, 2, 3]
```

## pandas.core.api.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.generic.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.groupby.groupby.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.indexes.api.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.indexes.datetimelike.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.indexes.range.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.core.reshape.reshape.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.io.parsers.readers.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.io.pytables.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```

## pandas.io.stata.RangeIndex.from_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.RangeIndex.from_range(range(5))
RangeIndex(start=0, stop=5, step=1)
>>> pd.RangeIndex.from_range(range(2, -10, -3))
RangeIndex(start=2, stop=-10, step=-3)
```
