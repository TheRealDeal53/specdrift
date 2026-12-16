# networkx.algorithms.centrality.closeness

Docstring examples shipped in networkx 3.2.1.

## networkx.closeness_centrality

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> nx.closeness_centrality(G)
{0: 1.0, 1: 1.0, 2: 0.75, 3: 0.75}
```
