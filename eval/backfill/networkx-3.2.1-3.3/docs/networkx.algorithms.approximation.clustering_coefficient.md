# networkx.algorithms.approximation.clustering_coefficient

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.approximation.average_clustering

```python
>>> import networkx as nx
>>> from networkx.algorithms import approximation
>>> G = nx.erdos_renyi_graph(10, 0.2, seed=10)
>>> approximation.average_clustering(G, trials=1000, seed=10)
0.214
```
