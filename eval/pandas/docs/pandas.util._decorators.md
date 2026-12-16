# pandas.util._decorators

Docstring examples shipped in pandas 2.3.3.

## pandas.core.window.rolling.deprecate_kwarg

```python
>>> import numpy as np
>>> import pandas as pd
>>> @deprecate_kwarg(old_arg_name='cols', new_arg_name='columns')
... def f(columns=''):
...     print(columns)
>>> f(columns='should work ok')
should work ok
>>> @deprecate_kwarg('old', 'new', {'yes': True, 'no': False})
... def f(new=False):
...     print('yes!' if new else 'no!')
>>> @deprecate_kwarg(old_arg_name='cols', new_arg_name=None)
... def f(cols='', another_param=''):
...     print(cols)
```
