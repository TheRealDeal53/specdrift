# networkx.algorithms.efficiency_measures

Docstring examples shipped in networkx 3.2.1.

## networkx.efficiency

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> nx.efficiency(G, 2, 3)  # this gives efficiency for node 2 and 3
0.5
```

## networkx.global_efficiency

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> round(nx.global_efficiency(G), 12)
0.916666666667
```

## networkx.local_efficiency

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> nx.local_efficiency(G)
0.9166666666666667
```
