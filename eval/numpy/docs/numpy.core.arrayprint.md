# numpy.core.arrayprint

Docstring examples shipped in numpy 1.26.4.

## numpy.set_string_function

```python
>>> import numpy as np
>>> def pprint(arr):
...     return 'HA! - What are you going to do now?'
>>> np.set_string_function(pprint)
>>> a = np.arange(10)
>>> a
HA! - What are you going to do now?
>>> _ = a
>>> np.set_string_function(None)
>>> a
array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
>>> x = np.arange(4)
>>> np.set_string_function(lambda x:'random', repr=False)
>>> x.__str__()
'random'
>>> x.__repr__()
'array([0, 1, 2, 3])'
```
