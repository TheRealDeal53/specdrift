# networkx.algorithms.matching

Docstring examples shipped in networkx 3.2.1.

## networkx.is_matching

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5)])
>>> nx.is_maximal_matching(G, {1: 3, 2: 4})  # using dict to represent matching
True
>>> nx.is_matching(G, {(1, 3), (2, 4)})  # using set to represent matching
True
```

## networkx.is_maximal_matching

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (2, 3), (3, 4), (3, 5)])
>>> nx.is_maximal_matching(G, {(1, 2), (3, 4)})
True
```

## networkx.is_perfect_matching

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5), (4, 6)])
>>> my_match = {1: 2, 3: 5, 4: 6}
>>> nx.is_perfect_matching(G, my_match)
True
```

## networkx.max_weight_matching

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> edges = [(1, 2, 6), (1, 3, 2), (2, 3, 1), (2, 4, 7), (3, 5, 9), (4, 5, 3)]
>>> G.add_weighted_edges_from(edges)
>>> sorted(nx.max_weight_matching(G))
[(2, 4), (5, 3)]
```

## networkx.maximal_matching

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5)])
>>> sorted(nx.maximal_matching(G))
[(1, 2), (3, 5)]
```
