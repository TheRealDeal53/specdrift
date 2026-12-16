# networkx.algorithms.structuralholes

Docstring examples shipped in networkx 2.8.8.

## networkx.effective_size

```python
>>> import networkx as nx
>>> G = nx.DiGraph()
>>> G.add_edges_from([(0, 1), (0, 2), (1, 0), (2, 1)])
>>> esize = nx.effective_size(G)
>>> efficiency = {n: v / G.degree(n) for n, v in esize.items()}
```
