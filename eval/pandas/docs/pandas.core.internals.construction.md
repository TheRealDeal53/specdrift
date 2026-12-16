# pandas.core.internals.construction

Docstring examples shipped in pandas 2.3.3.

## pandas.core.frame.dataclasses_to_dicts

```python
>>> import numpy as np
>>> import pandas as pd
>>> from dataclasses import dataclass
>>> @dataclass
... class Point:
...     x: int
...     y: int
>>> dataclasses_to_dicts([Point(1, 2), Point(2, 3)])
[{'x': 1, 'y': 2}, {'x': 2, 'y': 3}]
```
