# pandas.io.stata

Docstring examples shipped in pandas 2.3.3.

## pandas.io.stata.StataReader.data_label

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([(1,)], columns=["variable"])
>>> time_stamp = pd.Timestamp(2000, 2, 29, 14, 21)
>>> data_label = "This is a data file."
>>> path = "/My_path/filename.dta"
```

## pandas.io.stata.StataReader.value_labels

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=["col_1", "col_2"])
>>> time_stamp = pd.Timestamp(2000, 2, 29, 14, 21)
>>> path = "/My_path/filename.dta"
>>> value_labels = {"col_1": {3: "x"}}
```

## pandas.io.stata.StataReader.variable_labels

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame([[1, 2], [3, 4]], columns=["col_1", "col_2"])
>>> time_stamp = pd.Timestamp(2000, 2, 29, 14, 21)
>>> path = "/My_path/filename.dta"
>>> variable_labels = {"col_1": "This is an example"}
```

## pandas.io.stata.StataWriter

```python
>>> import numpy as np
>>> import pandas as pd
>>> data = pd.DataFrame([[1.0, 1]], columns=['a', 'b'])
>>> writer = StataWriter('./data_file.dta', data)
>>> writer.write_file()
>>> compression = {"method": "zip", "archive_name": "data_file.dta"}
>>> writer = StataWriter('./data_file.zip', data, compression=compression)
>>> writer.write_file()
>>> from datetime import datetime
>>> data = pd.DataFrame([[datetime(2000,1,1)]], columns=['date'])
>>> writer = StataWriter('./date_data_file.dta', data, {'date' : 'tw'})
>>> writer.write_file()
```

## pandas.io.stata.StataWriter.write_file

```python
>>> import numpy as np
>>> import pandas as pd
>>> df = pd.DataFrame({"fully_labelled": [1, 2, 3, 3, 1],
...                    "partially_labelled": [1.0, 2.0, np.nan, 9.0, np.nan],
...                    "Y": [7, 7, 9, 8, 10],
...                    "Z": pd.Categorical(["j", "k", "l", "k", "j"]),
...                    })
>>> path = "/My_path/filename.dta"
>>> labels = {"fully_labelled": {1: "one", 2: "two", 3: "three"},
...           "partially_labelled": {1.0: "one", 2.0: "two"},
...           }
```

## pandas.io.stata.StataWriter117

```python
>>> import numpy as np
>>> import pandas as pd
>>> data = pd.DataFrame([[1.0, 1, 'a']], columns=['a', 'b', 'c'])
>>> writer = pd.io.stata.StataWriter117('./data_file.dta', data)
>>> writer.write_file()
>>> compression = {"method": "zip", "archive_name": "data_file.dta"}
>>> writer = pd.io.stata.StataWriter117(
...     './data_file.zip', data, compression=compression
...     )
>>> writer.write_file()
>>> data = pd.DataFrame([['A relatively long string'], [''], ['']],
...                     columns=['strls'])
>>> writer = pd.io.stata.StataWriter117(
...     './data_file_with_long_strings.dta', data, convert_strl=['strls'])
>>> writer.write_file()
```

## pandas.io.stata.StataWriterUTF8

```python
>>> import numpy as np
>>> import pandas as pd
>>> from pandas.io.stata import StataWriterUTF8
>>> data = pd.DataFrame([[1.0, 1, 'ᴬ']], columns=['a', 'β', 'ĉ'])
>>> writer = StataWriterUTF8('./data_file.dta', data)
>>> writer.write_file()
>>> compression = {"method": "zip", "archive_name": "data_file.dta"}
>>> writer = StataWriterUTF8('./data_file.zip', data, compression=compression)
>>> writer.write_file()
>>> data = pd.DataFrame([['ᴀ relatively long ŝtring'], [''], ['']],
...                     columns=['strls'])
>>> writer = StataWriterUTF8('./data_file_with_long_strings.dta', data,
...                          convert_strl=['strls'])
>>> writer.write_file()
```
