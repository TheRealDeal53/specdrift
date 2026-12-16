# pandas.errors

Docstring examples shipped in pandas 2.3.3.

## pandas.core.frame.ChainedAssignmentError

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.options.mode.copy_on_write = True
>>> df = pd.DataFrame({'A': [1, 1, 1, 2, 2]}, columns=['A'])
>>> pd.options.mode.copy_on_write = False
```

## pandas.errors.AbstractMethodError

```python
>>> import numpy as np
>>> import pandas as pd
>>> class Foo:
...     @classmethod
...     def classmethod(cls):
...         raise pd.errors.AbstractMethodError(cls, methodtype="classmethod")
...     def method(self):
...         raise pd.errors.AbstractMethodError(self)
>>> test = Foo.classmethod()
Traceback (most recent call last):
AbstractMethodError: This classmethod must be defined in the concrete class Foo
>>> test2 = Foo().method()
Traceback (most recent call last):
AbstractMethodError: This classmethod must be defined in the concrete class Foo
```

## pandas.errors.AttributeConflictWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx1 = pd.Index(['a', 'b'], name='name1')
>>> df1 = pd.DataFrame([[1, 2], [3, 4]], index=idx1)
>>> idx2 = pd.Index(['c', 'd'], name='name2')
>>> df2 = pd.DataFrame([[5, 6], [7, 8]], index=idx2)
```

## pandas.errors.CSSWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'A': [1, 1, 1]})
```

## pandas.errors.CategoricalConversionWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.io.stata import StataReader
```

## pandas.errors.DataError

```python
>>> import numpy as np
>>> import pandas as pd
>>> ser = pd.Series(['a', 'b', 'c'])
>>> ser.rolling(2).sum()
Traceback (most recent call last):
DataError: No numeric types to aggregate
```

## pandas.errors.DatabaseError

```python
>>> import numpy as np
>>> import pandas as pd
>>> from sqlite3 import connect
>>> conn = connect(':memory:')
```

## pandas.errors.DuplicateLabelError

```python
>>> import numpy as np
>>> import pandas as pd
>>> s = pd.Series([0, 1, 2], index=['a', 'b', 'c']).set_flags(
...     allows_duplicate_labels=False
... )
>>> s.reindex(['a', 'a', 'b'])
Traceback (most recent call last):
    ...
DuplicateLabelError: Index has duplicates.
      positions
label
a        [0, 1]
```

## pandas.errors.EmptyDataError

```python
>>> import numpy as np
>>> import pandas as pd
>>> from io import StringIO
>>> empty = StringIO()
>>> pd.read_csv(empty)
Traceback (most recent call last):
EmptyDataError: No columns to parse from file
```

## pandas.errors.IndexingError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'A': [1, 1, 1]})
>>> df = pd.DataFrame({'A': [1, 1, 1]})
>>> s = pd.Series(range(2),
...               index = pd.MultiIndex.from_product([["a", "b"], ["c"]]))
```

## pandas.errors.IntCastingNaNError

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.DataFrame(np.array([[1, np.nan], [2, 3]]), dtype="i8")
Traceback (most recent call last):
IntCastingNaNError: Cannot convert non-finite values (NA or inf) to integer
```

## pandas.errors.InvalidColumnName

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"0categories": pd.Series([2, 2])})
```

## pandas.errors.InvalidIndexError

```python
>>> import numpy as np
>>> import pandas as pd
>>> idx = pd.MultiIndex.from_product([["x", "y"], [0, 1]])
>>> df = pd.DataFrame([[1, 1, 2, 2],
...                   [3, 3, 4, 4]], columns=idx)
>>> df
    x       y
    0   1   0   1
0   1   1   2   2
1   3   3   4   4
>>> df[:, 0]
Traceback (most recent call last):
InvalidIndexError: (slice(None, None, None), 0)
```

## pandas.errors.MergeError

```python
>>> import numpy as np
>>> import pandas as pd
>>> left = pd.DataFrame({"a": ["a", "b", "b", "d"],
...                     "b": ["cat", "dog", "weasel", "horse"]},
...                     index=range(4))
>>> right = pd.DataFrame({"a": ["a", "b", "c", "d"],
...                      "c": ["meow", "bark", "chirp", "nay"]},
...                      index=range(4)).set_index("a")
>>> left.join(right, on="a", validate="one_to_one",)
Traceback (most recent call last):
MergeError: Merge keys are not unique in left dataset; not a one-to-one merge
```

## pandas.errors.NullFrequencyError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DatetimeIndex(["2011-01-01 10:00", "2011-01-01"], freq=None)
>>> df.shift(2)
Traceback (most recent call last):
NullFrequencyError: Cannot shift with no freq
```

## pandas.errors.NumExprClobberingError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'abs': [1, 1, 1]})
>>> sin, a = 1, 2
```

## pandas.errors.NumbaUtilError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"key": ["a", "a", "b", "b"], "data": [1, 2, 3, 4]},
...                   columns=["key", "data"])
>>> def incorrect_function(x):
...     return sum(x) * 2.7
>>> df.groupby("key").agg(incorrect_function, engine="numba")
Traceback (most recent call last):
NumbaUtilError: The first 2 arguments to incorrect_function
must be ['values', 'index']
```

## pandas.errors.ParserError

```python
>>> import numpy as np
>>> import pandas as pd
>>> data = '''a,b,c
... cat,foo,bar
... dog,foo,"baz'''
>>> from io import StringIO
>>> pd.read_csv(StringIO(data), skipfooter=1, engine='python')
Traceback (most recent call last):
ParserError: ',' expected after '"'. Error could possibly be due
to parsing errors in the skipped footer rows
```

## pandas.errors.ParserWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> import io
>>> csv = '''a;b;c
...           1;1,8
...           1;2,1'''
>>> df = pd.read_csv(io.StringIO(csv), sep='[;,]', engine='python')
```

## pandas.errors.PerformanceWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"jim": [0, 0, 1, 1],
...                    "joe": ["x", "x", "z", "y"],
...                    "jolie": [1, 2, 3, 4]})
>>> df = df.set_index(["jim", "joe"])
>>> df
          jolie
jim  joe
0    x    1
     x    2
1    z    3
     y    4
```

## pandas.errors.PossiblePrecisionLoss

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"s": pd.Series([1, 2**53], dtype=np.int64)})
```

## pandas.errors.SettingWithCopyError

```python
>>> import numpy as np
>>> import pandas as pd
>>> pd.options.mode.chained_assignment = 'raise'
>>> df = pd.DataFrame({'A': [1, 1, 1, 2, 2]}, columns=['A'])
```

## pandas.errors.SettingWithCopyWarning

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'A': [1, 1, 1, 2, 2]}, columns=['A'])
```

## pandas.errors.SpecificationError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'A': [1, 1, 1, 2, 2],
...                    'B': range(5),
...                    'C': range(5)})
```

## pandas.errors.UndefinedVariableError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({'A': [1, 1, 1]})
```

## pandas.errors.UnsortedIndexError

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"cat": [0, 0, 1, 1],
...                    "color": ["white", "white", "brown", "black"],
...                    "lives": [4, 4, 3, 7]},
...                   )
>>> df = df.set_index(["cat", "color"])
>>> df
            lives
cat  color
0    white    4
     white    4
1    brown    3
     black    7
>>> df.loc[(0, "black"):(1, "white")]
Traceback (most recent call last):
UnsortedIndexError: 'Key length (2) was greater
than MultiIndex lexsort depth (1)'
```

## pandas.errors.UnsupportedFunctionCall

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"A": [0, 0, 1, 1],
...                    "B": ["x", "x", "z", "y"],
...                    "C": [1, 2, 3, 4]}
...                   )
>>> np.cumsum(df.groupby(["A"]))
Traceback (most recent call last):
UnsupportedFunctionCall: numpy operations are not valid with groupby.
Use .groupby(...).cumsum() instead
```

## pandas.errors.ValueLabelTypeMismatch

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"categories": pd.Series(["a", 2], dtype="category")})
```
