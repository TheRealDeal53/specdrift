# networkx.generators.small

Docstring examples shipped in networkx 2.8.8.

## networkx.LCF_graph

```python
>>> import networkx as nx
>>> G = nx.LCF_graph(6, [3, -3], 3)
>>> G = nx.LCF_graph(14, [5, -5], 7)
```

## networkx.make_small_graph

```python
>>> import networkx as nx
>>> G = nx.make_small_graph(
...     ["adjacencylist", "C_4", 4, [[2, 4], [1, 3], [2, 4], [1, 3]]]
... )
>>> G = nx.make_small_graph(["adjacencylist", "C_4", 4, [[2, 4], [3], [4], []]])
>>> G = nx.make_small_graph(
...     ["edgelist", "C_4", 4, [[1, 2], [3, 4], [2, 3], [4, 1]]]
... )
```
