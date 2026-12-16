# networkx.algorithms.wiener

Docstring examples shipped in networkx 2.8.8.

## networkx.wiener_index

```python
>>> import networkx as nx
>>> n = 10
>>> G = nx.complete_graph(n)
>>> nx.wiener_index(G) == n * (n - 1) / 2
True
>>> G = nx.empty_graph(2)
>>> nx.wiener_index(G)
inf
```
