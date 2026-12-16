# networkx.linalg.graphmatrix

Docstring examples shipped in networkx 2.8.8.

## networkx.adjacency_matrix

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 1)])
>>> A = nx.adjacency_matrix(G)
>>> print(A.todense())
[[1]]
>>> A.setdiag(A.diagonal() * 2)
>>> print(A.todense())
[[2]]
```
