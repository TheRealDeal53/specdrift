# networkx.algorithms.centrality.voterank_alg

Docstring examples shipped in networkx 3.2.1.

## networkx.voterank

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 4)])
>>> nx.voterank(G)
[0, 1]
>>> G = nx.DiGraph([(0, 1), (2, 1), (2, 3), (3, 4)])
>>> nx.voterank(G)
[2, 3]
```
