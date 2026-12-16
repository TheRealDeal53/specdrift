# pandas.core.dtypes.inference

Docstring examples shipped in pandas 2.3.3.

## pandas.core.apply.is_sequence

```python
>>> import numpy as np
>>> import pandas as pd
>>> l = [1, 2, 3]
>>> is_sequence(l)
True
>>> is_sequence(iter(l))
False
```

## pandas.core.common.iterable_not_string

```python
>>> import numpy as np
>>> import pandas as pd
>>> iterable_not_string([1, 2, 3])
True
>>> iterable_not_string("foo")
False
>>> iterable_not_string(1)
False
```

## pandas.core.dtypes.api.is_named_tuple

```python
>>> import numpy as np
>>> import pandas as pd
>>> from collections import namedtuple
>>> from pandas.api.types import is_named_tuple
>>> Point = namedtuple("Point", ["x", "y"])
>>> p = Point(1, 2)
>>> is_named_tuple(p)
True
>>> is_named_tuple((1, 2))
False
```

## pandas.core.dtypes.api.is_re

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.api.types import is_re
>>> import re
>>> is_re(re.compile(".*"))
True
>>> is_re("foo")
False
```

## pandas.core.frame.is_array_like

```python
>>> import numpy as np
>>> import pandas as pd
>>> is_array_like(np.array([1, 2, 3]))
True
>>> is_array_like(pd.Series(["a", "b"]))
True
>>> is_array_like(pd.Index(["2016-01-01"]))
True
>>> is_array_like([1, 2, 3])
False
>>> is_array_like(("a", "b"))
False
```

## pandas.core.frame.is_dataclass

```python
>>> import numpy as np
>>> import pandas as pd
>>> from dataclasses import dataclass
>>> @dataclass
... class Point:
...     x: int
...     y: int
>>> is_dataclass(Point)
False
>>> is_dataclass(Point(0,2))
True
```

## pandas.core.frame.is_hashable

```python
>>> import numpy as np
>>> import pandas as pd
>>> import collections
>>> from pandas.api.types import is_hashable
>>> a = ([],)
>>> isinstance(a, collections.abc.Hashable)
True
>>> is_hashable(a)
False
```

## pandas.core.generic.is_nested_list_like

```python
>>> import numpy as np
>>> import pandas as pd
>>> is_nested_list_like([[1, 2, 3]])
True
>>> is_nested_list_like([{1, 2, 3}, {1, 2, 3}])
True
>>> is_nested_list_like(["foo"])
False
>>> is_nested_list_like([])
False
>>> is_nested_list_like([[1, 2, 3], 1])
False
```

## pandas.core.generic.is_number

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.api.types import is_number
>>> is_number(1)
True
>>> is_number(7.15)
True
>>> is_number(False)
True
>>> is_number("foo")
False
>>> is_number("5")
False
```

## pandas.core.generic.is_re_compilable

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.api.types import is_re_compilable
>>> is_re_compilable(".*")
True
>>> is_re_compilable(1)
False
```

## pandas.io.sql.is_dict_like

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.api.types import is_dict_like
>>> is_dict_like({1: 2})
True
>>> is_dict_like([1, 2, 3])
False
>>> is_dict_like(dict)
False
>>> is_dict_like(dict())
True
```

## pandas.io.xml.is_file_like

```python
>>> import numpy as np
>>> import pandas as pd
>>> import io
>>> from pandas.api.types import is_file_like
>>> buffer = io.StringIO("data")
>>> is_file_like(buffer)
True
>>> is_file_like([1, 2, 3])
False
```
