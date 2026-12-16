# numpy.lib.scimath

Docstring examples shipped in numpy 1.26.4.

## numpy.lib.scimath

```python
>>> import numpy as np
>>> import math
>>> np.emath.log(-math.exp(1)) == (1+1j*math.pi)
True
```

## numpy.lib.scimath.arccos

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.arccos(1) # a scalar is returned
0.0
>>> np.emath.arccos([1,2])
array([0.-0.j   , 0.-1.317j])
```

## numpy.lib.scimath.arcsin

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.arcsin(0)
0.0
>>> np.emath.arcsin([0,1])
array([0.    , 1.5708])
```

## numpy.lib.scimath.arctanh

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> from numpy.testing import suppress_warnings
>>> with suppress_warnings() as sup:
...     sup.filter(RuntimeWarning)
...     np.emath.arctanh(np.eye(2))
array([[inf,  0.],
       [ 0., inf]])
>>> np.emath.arctanh([1j])
array([0.+0.7854j])
```

## numpy.lib.scimath.log

```python
>>> import numpy as np
>>> np.emath.log(np.exp(1))
1.0
>>> np.emath.log(-np.exp(1)) == (1 + np.pi * 1j)
True
```

## numpy.lib.scimath.log10

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.log10(10**1)
1.0
>>> np.emath.log10([-10**1, -10**2, 10**2])
array([1.+1.3644j, 2.+1.3644j, 2.+0.j    ])
```

## numpy.lib.scimath.log2

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.log2(8)
3.0
>>> np.emath.log2([-4, -8, 8])
array([2.+4.5324j, 3.+4.5324j, 3.+0.j    ])
```

## numpy.lib.scimath.logn

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.logn(2, [4, 8])
array([2., 3.])
>>> np.emath.logn(2, [-4, -8, 8])
array([2.+4.5324j, 3.+4.5324j, 3.+0.j    ])
```

## numpy.lib.scimath.power

```python
>>> import numpy as np
>>> np.set_printoptions(precision=4)
>>> np.emath.power([2, 4], 2)
array([ 4, 16])
>>> np.emath.power([2, 4], -2)
array([0.25  ,  0.0625])
>>> np.emath.power([-2, 4], 2)
array([ 4.-0.j, 16.+0.j])
```

## numpy.lib.scimath.sqrt

```python
>>> import numpy as np
>>> np.emath.sqrt(1)
1.0
>>> np.emath.sqrt([1, 4])
array([1.,  2.])
>>> np.emath.sqrt(-1)
1j
>>> np.emath.sqrt([-1,4])
array([0.+1.j, 2.+0.j])
>>> np.emath.sqrt(complex(-4.0, 0.0))
2j
>>> np.emath.sqrt(complex(-4.0, -0.0))
-2j
```
