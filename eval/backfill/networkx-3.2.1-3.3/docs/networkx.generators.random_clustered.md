# networkx.generators.random_clustered

Docstring examples shipped in networkx 3.2.1.

## networkx.random_clustered_graph

```python
>>> import networkx as nx
>>> deg = [(1, 0), (1, 0), (1, 0), (2, 0), (1, 0), (2, 1), (0, 1), (0, 1)]
>>> G = nx.random_clustered_graph(deg)
>>> G = nx.Graph(G)
>>> G.remove_edges_from(nx.selfloop_edges(G))
```
