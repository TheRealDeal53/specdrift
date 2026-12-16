# networkx.generators.time_series

Docstring examples shipped in networkx 3.2.1.

## networkx.visibility_graph

```python
>>> import networkx as nx
>>> series_list = [range(10), [2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1, 3]]
>>> for s in series_list:
...     g = nx.visibility_graph(s)
...     print(g)
Graph with 10 nodes and 9 edges
Graph with 12 nodes and 18 edges
```
