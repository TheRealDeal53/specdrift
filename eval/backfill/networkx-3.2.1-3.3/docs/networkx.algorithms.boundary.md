# networkx.algorithms.boundary

Docstring examples shipped in networkx 3.2.1.

## networkx.edge_boundary

```python
>>> import networkx as nx
>>> G = nx.wheel_graph(6)
>>> list(nx.edge_boundary(G, (1, 3)))
[(1, 0), (1, 2), (1, 5), (3, 0), (3, 2), (3, 4)]
>>> list(nx.edge_boundary(G, (1, 3), (2, 0)))
[(1, 0), (1, 2), (3, 0), (3, 2)]
```

## networkx.node_boundary

```python
>>> import networkx as nx
>>> G = nx.wheel_graph(6)
>>> list(nx.node_boundary(G, (3, 4)))
[0, 2, 5]
>>> list(nx.node_boundary(G, (3, 4), (0, 1, 5)))
[0, 5]
```
