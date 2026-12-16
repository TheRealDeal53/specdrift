# networkx.algorithms.community.modularity_max

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.community.greedy_modularity_communities

```python
>>> import networkx as nx
>>> from networkx.algorithms.community import greedy_modularity_communities
>>> G = nx.karate_club_graph()
>>> c = greedy_modularity_communities(G)
>>> sorted(c[0])
[8, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
```

## networkx.algorithms.community.naive_greedy_modularity_communities

```python
>>> import networkx as nx
>>> from networkx.algorithms.community import \
... naive_greedy_modularity_communities
>>> G = nx.karate_club_graph()
>>> c = naive_greedy_modularity_communities(G)
>>> sorted(c[0])
[8, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
```
