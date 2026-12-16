# networkx.algorithms.components.weakly_connected

Docstring examples shipped in networkx 3.2.1.

## networkx.is_weakly_connected

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (2, 1)])
>>> G.add_node(3)
>>> nx.is_weakly_connected(G)  # node 3 is not connected to the graph
False
>>> G.add_edge(2, 3)
>>> nx.is_weakly_connected(G)
True
```

## networkx.number_weakly_connected_components

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (2, 1), (3, 4)])
>>> nx.number_weakly_connected_components(G)
2
```

## networkx.weakly_connected_components

```python
>>> import networkx as nx
>>> G = nx.path_graph(4, create_using=nx.DiGraph())
>>> nx.add_path(G, [10, 11, 12])
>>> [
...     len(c)
...     for c in sorted(nx.weakly_connected_components(G), key=len, reverse=True)
... ]
[4, 3]
>>> largest_cc = max(nx.weakly_connected_components(G), key=len)
```
