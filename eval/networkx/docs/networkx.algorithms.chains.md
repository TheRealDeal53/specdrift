# networkx.algorithms.chains

Docstring examples shipped in networkx 2.8.8.

## networkx.chain_decomposition

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> list(nx.chain_decomposition(G))
[[(4, 5), (5, 3), (3, 4)]]
```
