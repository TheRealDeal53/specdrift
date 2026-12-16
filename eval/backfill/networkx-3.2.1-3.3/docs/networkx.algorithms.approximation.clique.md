# networkx.algorithms.approximation.clique

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.approximation.clique_removal

```python
>>> import networkx as nx
>>> G = nx.path_graph(10)
>>> nx.approximation.clique_removal(G)
({0, 2, 4, 6, 9}, [{0, 1}, {2, 3}, {4, 5}, {6, 7}, {8, 9}])
```

## networkx.algorithms.approximation.large_clique_size

```python
>>> import networkx as nx
>>> G = nx.path_graph(10)
>>> nx.approximation.large_clique_size(G)
2
```

## networkx.algorithms.approximation.max_clique

```python
>>> import networkx as nx
>>> G = nx.path_graph(10)
>>> nx.approximation.max_clique(G)
{8, 9}
```

## networkx.algorithms.approximation.maximum_independent_set

```python
>>> import networkx as nx
>>> G = nx.path_graph(10)
>>> nx.approximation.maximum_independent_set(G)
{0, 2, 4, 6, 9}
```
