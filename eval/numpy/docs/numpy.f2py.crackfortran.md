# numpy.f2py.crackfortran

Docstring examples shipped in numpy 1.26.4.

## numpy.f2py.crackfortran.getlincoef

```python
>>> import numpy as np
>>> getlincoef('2*x + 1', {'x'})
(2, 1, 'x')
>>> getlincoef('3*x + x*2 + 2 + 1', {'x'})
(5, 3, 'x')
>>> getlincoef('0', {'x'})
(0, 0, None)
>>> getlincoef('0*x', {'x'})
(0, 0, 'x')
>>> getlincoef('x*x', {'x'})
(None, None, None)
>>> getlincoef('(x - 0.5)*(x - 1.5)*(x - 1)*x + 2*x + 3', {'x'})
(2.0, 3.0, 'x')
```

## numpy.f2py.crackfortran.param_parse

```python
>>> import numpy as np
>>> d = '2'
>>> param_parse(d, params)
2
>>> d = 'pa'
>>> params = {'pa': 3}
>>> param_parse(d, params)
3
>>> d = 'pa(1)'
>>> params = dict(pa={1: 3, 2: 5})
>>> param_parse(d, params)
3
```
