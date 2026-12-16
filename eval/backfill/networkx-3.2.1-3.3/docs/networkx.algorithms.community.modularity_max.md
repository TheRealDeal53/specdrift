# networkx.algorithms.community.modularity_max

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.community.greedy_modularity_communities

```python
>>> import networkx as nx
>>> G = nx.karate_club_graph()
>>> c = nx.community.greedy_modularity_communities(G)
>>> sorted(c[0])
[8, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
```

## networkx.algorithms.community.naive_greedy_modularity_communities

```python
>>> import networkx as nx
>>> G = nx.karate_club_graph()
>>> c = nx.community.naive_greedy_modularity_communities(G)
>>> sorted(c[0])
[8, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
```
