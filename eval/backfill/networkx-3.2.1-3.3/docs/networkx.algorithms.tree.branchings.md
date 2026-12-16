# networkx.algorithms.tree.branchings

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.tree.branching_weight

```python
>>> import networkx as nx
>>> G = nx.DiGraph()
>>> G.add_weighted_edges_from([(0, 1, 2), (1, 2, 4), (2, 3, 3), (3, 4, 2)])
>>> nx.tree.branching_weight(G)
11
```
