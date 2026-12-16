# networkx.algorithms.asteroidal

Docstring examples shipped in networkx 3.2.1.

## networkx.is_at_free

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (4, 5)])
>>> nx.is_at_free(G)
True
>>> G = nx.cycle_graph(6)
>>> nx.is_at_free(G)
False
```
