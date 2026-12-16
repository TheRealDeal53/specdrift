# networkx.linalg.laplacianmatrix

Docstring examples shipped in networkx 3.2.1.

## networkx.laplacian_matrix

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (2, 3), (4, 5)])
>>> print(nx.laplacian_matrix(G).toarray())
[[ 1 -1  0  0  0]
 [-1  2 -1  0  0]
 [ 0 -1  1  0  0]
 [ 0  0  0  1 -1]
 [ 0  0  0 -1  1]]
```
