# networkx.generators.directed

Docstring examples shipped in networkx 2.8.8.

## networkx.gn_graph

```python
>>> import networkx as nx
>>> D = nx.gn_graph(10)  # the GN graph
>>> G = D.to_undirected()  # the undirected version
>>> D = nx.gn_graph(10, kernel=lambda x: x ** 1.5)  # A_k = k^1.5
```

## networkx.gnr_graph

```python
>>> import networkx as nx
>>> D = nx.gnr_graph(10, 0.5)  # the GNR graph
>>> G = D.to_undirected()  # the undirected version
```

## networkx.scale_free_graph

```python
>>> import networkx as nx
>>> G = nx.scale_free_graph(100)
```
