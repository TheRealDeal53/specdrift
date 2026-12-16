# numpy.random._pcg64

Docstring examples shipped in numpy 1.26.4.

## numpy.random.PCG64

```python
>>> import numpy as np
>>> from numpy.random import Generator, PCG64, SeedSequence
>>> sg = SeedSequence(1234)
>>> rg = [Generator(PCG64(s)) for s in sg.spawn(10)]
```

## numpy.random.PCG64DXSM

```python
>>> import numpy as np
>>> from numpy.random import Generator, PCG64DXSM, SeedSequence
>>> sg = SeedSequence(1234)
>>> rg = [Generator(PCG64DXSM(s)) for s in sg.spawn(10)]
```
