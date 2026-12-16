# networkx.algorithms.voronoi

Docstring examples shipped in networkx 2.8.8.

## networkx.voronoi_cells

```python
>>> import networkx as nx
>>> G = nx.path_graph(6)
>>> center_nodes = {0, 3}
>>> cells = nx.voronoi_cells(G, center_nodes)
>>> partition = set(map(frozenset, cells.values()))
>>> sorted(map(sorted, partition))
[[0, 1], [2, 3, 4, 5]]
```
