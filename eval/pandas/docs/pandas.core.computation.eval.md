# pandas.core.computation.eval

Docstring examples shipped in pandas 2.3.3.

## pandas.eval

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"animal": ["dog", "pig"], "age": [10, 20]})
>>> df
  animal  age
0    dog   10
1    pig   20
>>> pd.eval("double_age = df.age * 2", target=df)
  animal  age  double_age
0    dog   10          20
1    pig   20          40
```
