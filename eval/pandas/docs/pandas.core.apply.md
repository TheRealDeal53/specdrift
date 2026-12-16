# pandas.core.apply

Docstring examples shipped in pandas 2.3.3.

## pandas.core.apply.is_multi_agg_with_relabel

```python
>>> import numpy as np
>>> import pandas as pd
>>> is_multi_agg_with_relabel(a="max")
False
>>> is_multi_agg_with_relabel(a_max=("a", "max"), a_min=("a", "min"))
True
>>> is_multi_agg_with_relabel()
False
```

## pandas.core.apply.maybe_mangle_lambdas

```python
>>> import numpy as np
>>> import pandas as pd
>>> maybe_mangle_lambdas('sum')
'sum'
```

## pandas.core.apply.normalize_keyword_aggregation

```python
>>> import numpy as np
>>> import pandas as pd
>>> normalize_keyword_aggregation({"output": ("input", "sum")})
(defaultdict(<class 'list'>, {'input': ['sum']}), ('output',), array([0]))
```

## pandas.core.apply.reconstruct_func

```python
>>> import numpy as np
>>> import pandas as pd
>>> reconstruct_func(None, **{"foo": ("col", "min")})
(True, defaultdict(<class 'list'>, {'col': ['min']}), ('foo',), array([0]))
>>> reconstruct_func("min")
(False, 'min', None, None)
```

## pandas.core.apply.relabel_result

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.core.apply import relabel_result
>>> result = pd.DataFrame(
...     {"A": [np.nan, 2, np.nan], "C": [6, np.nan, np.nan], "B": [np.nan, 4, 2.5]},
...     index=["max", "mean", "min"]
... )
>>> funcs = {"A": ["max"], "C": ["max"], "B": ["mean", "min"]}
>>> columns = ("foo", "aab", "bar", "dat")
>>> order = [0, 1, 2, 3]
>>> result_in_dict = relabel_result(result, funcs, columns, order)
>>> pd.DataFrame(result_in_dict, index=columns)
       A    C    B
foo  2.0  NaN  NaN
aab  NaN  6.0  NaN
bar  NaN  NaN  4.0
dat  NaN  NaN  2.5
```

## pandas.core.apply.validate_func_kwargs

```python
>>> import numpy as np
>>> import pandas as pd
>>> validate_func_kwargs({'one': 'min', 'two': 'max'})
(['one', 'two'], ['min', 'max'])
```
