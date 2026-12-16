# numpy.doc.ufuncs

Docstring examples shipped in numpy 1.26.4.

## numpy.doc.ufuncs

```python
>>> import numpy as np
>>> np.array([0,2,3,4]) + np.array([1,1,-1,2])
array([1, 3, 2, 6])
>>> np.add.reduce(np.arange(10))  # adds all elements of array
45
>>> np.add.reduce(np.arange(10).reshape(2,5))
    array([ 5,  7,  9, 11, 13])
>>> np.add.reduce(np.arange(10).reshape(2,5),axis=1)
array([10, 35])
>>> np.add.accumulate(np.arange(10))
array([ 0,  1,  3,  6, 10, 15, 21, 28, 36, 45])
>>> np.multiply.accumulate(np.arange(1,9))
array([    1,     2,     6,    24,   120,   720,  5040, 40320])
>>> np.multiply.outer(np.arange(3),np.arange(4))
array([[0, 0, 0, 0],
       [0, 1, 2, 3],
       [0, 2, 4, 6]])
>>> x = np.arange(2)
>>> np.add(np.arange(2),np.arange(2.),x)
array([0, 2])
>>> x
array([0, 2])
```
