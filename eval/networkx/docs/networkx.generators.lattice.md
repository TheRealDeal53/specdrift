# networkx.generators.lattice

Docstring examples shipped in networkx 2.8.8.

## networkx.grid_graph

```python
>>> import networkx as nx
>>> from networkx import grid_graph
>>> G = grid_graph(dim=(2, 3, 4))
>>> len(G)
24
>>> G = grid_graph(dim=(range(7, 9), range(3, 6)))
>>> len(G)
6
```
