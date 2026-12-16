# numpy

Docstring examples shipped in pandas 2.3.3.

## pandas.core.dtypes.missing.nan_checker

```python
>>> import numpy as np
>>> import pandas as pd
>>> import numpy as np
>>> np.isnan(np.nan)
True
>>> np.isnan(np.inf)
False
>>> np.isnan([np.log(-1.),1.,np.log(0)])
array([ True, False, False])
```
