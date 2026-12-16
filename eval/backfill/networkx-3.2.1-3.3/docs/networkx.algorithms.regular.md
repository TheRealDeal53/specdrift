# networkx.algorithms.regular

Docstring examples shipped in networkx 3.2.1.

## networkx.is_k_regular

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (2, 3), (3, 4), (4, 1)])
>>> nx.is_k_regular(G, k=3)
False
```

## networkx.is_regular

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(1, 2), (2, 3), (3, 4), (4, 1)])
>>> nx.is_regular(G)
True
```

## networkx.k_factor

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (2, 3), (3, 4), (4, 1)])
>>> G2 = nx.k_factor(G, k=1)
>>> G2.edges()
EdgeView([(1, 2), (3, 4)])
```
