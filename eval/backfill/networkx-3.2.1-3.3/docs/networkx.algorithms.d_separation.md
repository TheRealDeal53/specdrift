# networkx.algorithms.d_separation

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.d_separation

```python
>>> import networkx as nx
>>> # HMM graph with five states and observation nodes
... g = nx.DiGraph()
>>> g.add_edges_from(
...     [
...         ("S1", "S2"),
...         ("S2", "S3"),
...         ("S3", "S4"),
...         ("S4", "S5"),
...         ("S1", "O1"),
...         ("S2", "O2"),
...         ("S3", "O3"),
...         ("S4", "O4"),
...         ("S5", "O5"),
...     ]
... )
>>> # states/obs before 'S3' are d-separated from states/obs after 'S3'
... nx.d_separated(g, {"S1", "S2", "O1", "O2"}, {"S4", "S5", "O4", "O5"}, {"S3"})
True
```

## networkx.is_minimal_d_separator

```python
>>> import networkx as nx
>>> G = nx.path_graph([0, 1, 2, 3], create_using=nx.DiGraph)
>>> G.add_node(4)
>>> nx.is_minimal_d_separator(G, 0, 2, {1})
True
>>> nx.is_minimal_d_separator(G, 0, 2, {1, 3, 4})
False
>>> nx.d_separated(G, {0}, {4}, {1, 3, 4})
True
```
