# networkx.algorithms.isolate

Docstring examples shipped in networkx 2.8.8.

## networkx.is_isolate

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_edge(1, 2)
>>> G.add_node(3)
>>> nx.is_isolate(G, 2)
False
>>> nx.is_isolate(G, 3)
True
```

## networkx.isolates

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_edge(1, 2)
>>> G.add_node(3)
>>> list(nx.isolates(G))
[3]
>>> G.remove_nodes_from(list(nx.isolates(G)))
>>> list(G)
[1, 2]
>>> G = nx.DiGraph([(0, 1), (1, 2)])
>>> G.add_node(3)
>>> list(nx.isolates(G))
[3]
```
