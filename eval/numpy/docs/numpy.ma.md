# numpy.ma

Docstring examples shipped in numpy 1.26.4.

## numpy.ma

```python
>>> import numpy as np
>>> x = np.array([2, 1, 3, np.nan, 5, 2, 3, np.nan])
>>> np.mean(x)
nan
>>> m = np.ma.masked_array(x, np.isnan(x))
>>> m
masked_array(data = [2.0 1.0 3.0 -- 5.0 2.0 3.0 --],
      mask = [False False False  True False False False  True],
      fill_value=1e+20)
>>> np.mean(m)
2.6666666666666665
```
