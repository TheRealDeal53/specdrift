# networkx.algorithms.cuts

Docstring examples shipped in networkx 2.8.8.

## networkx.cut_size

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(3, 0)
>>> S = {0, 1, 2}
>>> T = {3, 4, 5}
>>> nx.cut_size(G, S, T)
1
>>> G = nx.MultiGraph(["ab", "ab"])
>>> S = {"a"}
>>> T = {"b"}
>>> nx.cut_size(G, S, T)
2
```
