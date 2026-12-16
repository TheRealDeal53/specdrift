# networkx.algorithms.components.connected

Docstring examples shipped in networkx 2.8.8.

## networkx.connected_components

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.add_path(G, [10, 11, 12])
>>> [len(c) for c in sorted(nx.connected_components(G), key=len, reverse=True)]
[4, 3]
>>> largest_cc = max(nx.connected_components(G), key=len)
>>> S = [G.subgraph(c).copy() for c in nx.connected_components(G)]
```

## networkx.is_connected

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> print(nx.is_connected(G))
True
```

## networkx.node_connected_component

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (1, 2), (5, 6), (3, 4)])
>>> nx.node_connected_component(G, 0)  # nodes of component that contains node 0
{0, 1, 2}
```

## networkx.number_connected_components

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (1, 2), (5, 6), (3, 4)])
>>> nx.number_connected_components(G)
3
```
