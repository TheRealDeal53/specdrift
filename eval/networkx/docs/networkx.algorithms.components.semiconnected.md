# networkx.algorithms.components.semiconnected

Docstring examples shipped in networkx 2.8.8.

## networkx.is_semiconnected

```python
>>> import networkx as nx
>>> G = nx.path_graph(4, create_using=nx.DiGraph())
>>> print(nx.is_semiconnected(G))
True
>>> G = nx.DiGraph([(1, 2), (3, 2)])
>>> print(nx.is_semiconnected(G))
False
```
