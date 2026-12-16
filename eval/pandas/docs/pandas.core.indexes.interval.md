# pandas.core.indexes.interval

Docstring examples shipped in pandas 2.3.3.

## pandas.IntervalIndex

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.interval_range(start=0, end=5)
IntervalIndex([(0, 1], (1, 2], (2, 3], (3, 4], (4, 5]],
              dtype='interval[int64, right]')
```

## pandas.IntervalIndex.from_arrays

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_arrays([0, 1, 2], [1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.IntervalIndex.from_breaks

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_breaks([0, 1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.IntervalIndex.from_tuples

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_tuples([(0, 1), (1, 2)])
IntervalIndex([(0, 1], (1, 2]],
               dtype='interval[int64, right]')
```

## pandas.IntervalIndex.get_indexer_non_unique

```python
>>> import numpy as np
>>> import pandas as pd
>>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
>>> index.get_indexer_non_unique(['b', 'b'])
(array([1, 3, 4, 1, 3, 4]), array([], dtype=int64))
>>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
>>> index.get_indexer_non_unique(['q', 'r', 't'])
(array([-1, -1, -1]), array([0, 1, 2]))
>>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
>>> index.get_indexer_non_unique(['f', 'b', 's'])
(array([-1,  1,  3,  4, -1]), array([0, 2]))
```

## pandas.IntervalIndex.get_loc

```python
>>> import numpy as np
>>> import pandas as pd
>>> i1, i2 = pd.Interval(0, 1), pd.Interval(1, 2)
>>> index = pd.IntervalIndex([i1, i2])
>>> index.get_loc(1)
0
>>> index.get_loc(1.5)
1
>>> i3 = pd.Interval(0, 2)
>>> overlapping_index = pd.IntervalIndex([i1, i2, i3])
>>> overlapping_index.get_loc(0.5)
array([ True, False,  True])
>>> index.get_loc(pd.Interval(0, 1))
0
```

## pandas.IntervalIndex.is_overlapping

```python
>>> import numpy as np
>>> import pandas as pd
>>> index = pd.IntervalIndex.from_tuples([(0, 2), (1, 3), (4, 5)])
>>> index
IntervalIndex([(0, 2], (1, 3], (4, 5]],
      dtype='interval[int64, right]')
>>> index.is_overlapping
True
>>> index = pd.interval_range(0, 3, closed='both')
>>> index
IntervalIndex([[0, 1], [1, 2], [2, 3]],
      dtype='interval[int64, both]')
>>> index.is_overlapping
True
>>> index = pd.interval_range(0, 3, closed='left')
>>> index
IntervalIndex([[0, 1), [1, 2), [2, 3)],
      dtype='interval[int64, left]')
>>> index.is_overlapping
False
```

## pandas.IntervalIndex.memory_usage

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.Index([1, 2, 3])
>>> idx.memory_usage()
24
```

## pandas.core.api.IntervalIndex.from_arrays

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_arrays([0, 1, 2], [1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.api.IntervalIndex.from_breaks

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_breaks([0, 1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.api.IntervalIndex.from_tuples

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_tuples([(0, 1), (1, 2)])
IntervalIndex([(0, 1], (1, 2]],
               dtype='interval[int64, right]')
```

## pandas.core.indexes.api.IntervalIndex.from_arrays

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_arrays([0, 1, 2], [1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.indexes.api.IntervalIndex.from_breaks

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_breaks([0, 1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.indexes.api.IntervalIndex.from_tuples

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_tuples([(0, 1), (1, 2)])
IntervalIndex([(0, 1], (1, 2]],
               dtype='interval[int64, right]')
```

## pandas.core.indexes.interval.IntervalIndex.from_arrays

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_arrays([0, 1, 2], [1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.indexes.interval.IntervalIndex.from_breaks

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_breaks([0, 1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.indexes.interval.IntervalIndex.from_tuples

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_tuples([(0, 1), (1, 2)])
IntervalIndex([(0, 1], (1, 2]],
               dtype='interval[int64, right]')
```

## pandas.core.reshape.tile.IntervalIndex.from_arrays

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_arrays([0, 1, 2], [1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.reshape.tile.IntervalIndex.from_breaks

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_breaks([0, 1, 2, 3])
IntervalIndex([(0, 1], (1, 2], (2, 3]],
              dtype='interval[int64, right]')
```

## pandas.core.reshape.tile.IntervalIndex.from_tuples

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.IntervalIndex.from_tuples([(0, 1), (1, 2)])
IntervalIndex([(0, 1], (1, 2]],
               dtype='interval[int64, right]')
```

## pandas.interval_range

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.interval_range(start=0, end=5)
IntervalIndex([(0, 1], (1, 2], (2, 3], (3, 4], (4, 5]],
              dtype='interval[int64, right]')
>>> pd.interval_range(start=pd.Timestamp('2017-01-01'),
...                   end=pd.Timestamp('2017-01-04'))
IntervalIndex([(2017-01-01 00:00:00, 2017-01-02 00:00:00],
               (2017-01-02 00:00:00, 2017-01-03 00:00:00],
               (2017-01-03 00:00:00, 2017-01-04 00:00:00]],
              dtype='interval[datetime64[ns], right]')
>>> pd.interval_range(start=0, periods=4, freq=1.5)
IntervalIndex([(0.0, 1.5], (1.5, 3.0], (3.0, 4.5], (4.5, 6.0]],
              dtype='interval[float64, right]')
>>> pd.interval_range(start=pd.Timestamp('2017-01-01'),
...                   periods=3, freq='MS')
IntervalIndex([(2017-01-01 00:00:00, 2017-02-01 00:00:00],
               (2017-02-01 00:00:00, 2017-03-01 00:00:00],
               (2017-03-01 00:00:00, 2017-04-01 00:00:00]],
              dtype='interval[datetime64[ns], right]')
>>> pd.interval_range(start=0, end=6, periods=4)
IntervalIndex([(0.0, 1.5], (1.5, 3.0], (3.0, 4.5], (4.5, 6.0]],
          dtype='interval[float64, right]')
>>> pd.interval_range(end=5, periods=4, closed='both')
IntervalIndex([[1, 2], [2, 3], [3, 4], [4, 5]],
              dtype='interval[int64, both]')
```
