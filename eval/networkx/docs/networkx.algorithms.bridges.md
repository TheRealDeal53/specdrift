# networkx.algorithms.bridges

Docstring examples shipped in networkx 2.8.8.

## networkx.bridges

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(10, 0)
>>> list(nx.bridges(G))
[(9, 10)]
```

## networkx.has_bridges

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(10, 0)
>>> nx.has_bridges(G)
True
>>> G = nx.cycle_graph(5)
>>> nx.has_bridges(G)
False
```

## networkx.local_bridges

```python
>>> import networkx as nx
>>> G = nx.cycle_graph(9)
>>> (0, 8, 8) in set(nx.local_bridges(G))
True
```
