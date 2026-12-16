# numpy.lib.function_base

Docstring examples shipped in numpy 1.26.4.

## numpy.disp

```python
>>> import numpy as np
>>> from io import StringIO
>>> buf = StringIO()
>>> np.disp(u'"Display" in a file', device=buf)
>>> buf.getvalue()
'"Display" in a file\n'
```
