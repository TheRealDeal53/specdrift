# networkx.algorithms.distance_regular

Docstring examples shipped in networkx 3.2.1.

## networkx.global_parameters

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> b, c = nx.intersection_array(G)
>>> list(nx.global_parameters(b, c))
[(0, 0, 3), (1, 0, 2), (1, 1, 1), (1, 1, 1), (2, 0, 1), (3, 0, 0)]
```

## networkx.intersection_array

```python
>>> import networkx as nx
>>> G = nx.icosahedral_graph()
>>> nx.intersection_array(G)
([5, 2, 1], [1, 2, 5])
```

## networkx.is_distance_regular

```python
>>> import networkx as nx
>>> G = nx.hypercube_graph(6)
>>> nx.is_distance_regular(G)
True
```

## networkx.is_strongly_regular

```python
>>> import networkx as nx
>>> G = nx.cycle_graph(5)
>>> nx.is_strongly_regular(G)
True
```
