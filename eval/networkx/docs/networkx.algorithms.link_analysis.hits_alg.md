# networkx.algorithms.link_analysis.hits_alg

Docstring examples shipped in networkx 2.8.8.

## networkx.hits

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> h, a = nx.hits(G)
```

## networkx.hits_numpy

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> adj_ary = nx.to_numpy_array(G)
>>> hubs_matrix = adj_ary @ adj_ary.T
>>> authority_matrix = adj_ary.T @ adj_ary
>>> hubs, authority = nx.hits_numpy(G)
```

## networkx.hits_scipy

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> h, a = nx.hits(G)
```
