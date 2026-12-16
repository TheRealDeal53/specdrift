# networkx.algorithms.non_randomness

Docstring examples shipped in networkx 3.2.1.

## networkx.non_randomness

```python
>>> import networkx as nx
>>> G = nx.karate_club_graph()
>>> nr, nr_rd = nx.non_randomness(G, 2)
>>> nr, nr_rd = nx.non_randomness(G, 2, 'weight')
```
