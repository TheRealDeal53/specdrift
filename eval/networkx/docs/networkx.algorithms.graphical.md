# networkx.algorithms.graphical

Docstring examples shipped in networkx 2.8.8.

## networkx.is_graphical

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> sequence = (d for n, d in G.degree())
>>> nx.is_graphical(sequence)
True
```
