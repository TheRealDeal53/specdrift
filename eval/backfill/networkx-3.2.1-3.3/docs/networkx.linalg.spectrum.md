# networkx.linalg.spectrum

Docstring examples shipped in networkx 3.2.1.

## networkx.laplacian_spectrum

```python
>>> import networkx as nx
>>> G = nx.Graph()  # Create a graph with 5 nodes and 3 connected components
>>> G.add_nodes_from(range(5))
>>> G.add_edges_from([(0, 2), (3, 4)])
>>> nx.laplacian_spectrum(G)
array([0., 0., 0., 2., 2.])
```
