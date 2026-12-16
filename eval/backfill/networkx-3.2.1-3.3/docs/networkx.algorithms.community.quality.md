# networkx.algorithms.community.quality

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.community.modularity

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(3, 0)
>>> nx.community.modularity(G, [{0, 1, 2}, {3, 4, 5}])
0.35714285714285715
>>> nx.community.modularity(G, nx.community.label_propagation_communities(G))
0.35714285714285715
```
