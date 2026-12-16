# pandas.io.pytables

Docstring examples shipped in pandas 2.3.3.

## pandas.HDFStore

```python
>>> import numpy as np
>>> import pandas as pd
>>> bar = pd.DataFrame(np.random.randn(10, 4))
>>> store = pd.HDFStore('test.h5')
>>> store['foo'] = bar   # write to HDF5
>>> bar = store['foo']   # retrieve
>>> store.close()
>>> bar = pd.DataFrame(np.random.randn(10, 4))
>>> store = pd.HDFStore('test.h5', driver='H5FD_CORE')
>>> store['foo'] = bar
>>> store.close()   # only now, data is written to disk
```

## pandas.HDFStore.append

```python
>>> import numpy as np
>>> import pandas as pd
>>> df1 = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
>>> df2 = pd.DataFrame([[5, 6], [7, 8]], columns=['A', 'B'])
```

## pandas.HDFStore.get

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.groups

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.info

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.keys

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.put

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.select

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
```

## pandas.HDFStore.walk

```python
>>> import numpy as np
>>> import pandas as pd
>>> df1 = pd.DataFrame([[1, 2], [3, 4]], columns=['A', 'B'])
>>> df2 = pd.DataFrame([[5, 6], [7, 8]], columns=['A', 'B'])
```
