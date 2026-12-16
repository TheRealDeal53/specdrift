# networkx.algorithms.moral

Docstring examples shipped in networkx 3.2.1.

## networkx.moral_graph

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(1, 2), (2, 3), (2, 5), (3, 4), (4, 3)])
>>> G_moral = nx.moral_graph(G)
>>> G_moral.edges()
EdgeView([(1, 2), (2, 3), (2, 5), (2, 4), (3, 4)])
```
