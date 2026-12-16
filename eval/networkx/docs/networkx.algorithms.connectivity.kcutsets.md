# networkx.algorithms.connectivity.kcutsets

Docstring examples shipped in networkx 2.8.8.

## networkx.all_node_cuts

```python
>>> import networkx as nx
>>> G = nx.grid_2d_graph(5, 5)
>>> cutsets = list(nx.all_node_cuts(G))
>>> len(cutsets)
4
>>> all(2 == len(cutset) for cutset in cutsets)
True
>>> nx.node_connectivity(G)
2
```
