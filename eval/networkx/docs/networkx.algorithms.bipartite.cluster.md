# networkx.algorithms.bipartite.cluster

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.bipartite.average_clustering

```python
>>> import networkx as nx
>>> from networkx.algorithms import bipartite
>>> G = nx.star_graph(3)  # star graphs are bipartite
>>> bipartite.average_clustering(G)
0.75
>>> X, Y = bipartite.sets(G)
>>> bipartite.average_clustering(G, X)
0.0
>>> bipartite.average_clustering(G, Y)
1.0
```

## networkx.algorithms.bipartite.clustering

```python
>>> import networkx as nx
>>> from networkx.algorithms import bipartite
>>> G = nx.path_graph(4)  # path graphs are bipartite
>>> c = bipartite.clustering(G)
>>> c[0]
0.5
>>> c = bipartite.clustering(G, mode="min")
>>> c[0]
1.0
```

## networkx.algorithms.bipartite.robins_alexander_clustering

```python
>>> import networkx as nx
>>> from networkx.algorithms import bipartite
>>> G = nx.davis_southern_women_graph()
>>> print(round(bipartite.robins_alexander_clustering(G), 3))
0.468
```
