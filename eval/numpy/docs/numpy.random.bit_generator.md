# numpy.random.bit_generator

Docstring examples shipped in numpy 1.26.4.

## numpy.random.SeedSequence

```python
>>> import numpy as np
>>> sq1 = np.random.SeedSequence()
>>> sq1.entropy
243799254704924441050048792905230269161  # random
>>> sq2 = np.random.SeedSequence(sq1.entropy)
>>> np.all(sq1.generate_state(10) == sq2.generate_state(10))
True
```
