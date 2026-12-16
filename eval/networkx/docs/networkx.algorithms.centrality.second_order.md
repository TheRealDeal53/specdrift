# networkx.algorithms.centrality.second_order

Docstring examples shipped in networkx 2.8.8.

## networkx.second_order_centrality

```python
>>> import networkx as nx
>>> G = nx.star_graph(10)
>>> soc = nx.second_order_centrality(G)
>>> print(sorted(soc.items(), key=lambda x: x[1])[0][0])  # pick first id
0
```
