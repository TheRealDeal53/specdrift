# networkx.algorithms.connectivity.cuts

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.connectivity.minimum_st_edge_cut

```python
>>> import networkx as nx
>>> from networkx.algorithms.connectivity import minimum_st_edge_cut
>>> G = nx.icosahedral_graph()
>>> len(minimum_st_edge_cut(G, 0, 6))
5
>>> import itertools
>>> from networkx.algorithms.connectivity import build_auxiliary_edge_connectivity
>>> H = build_auxiliary_edge_connectivity(G)
>>> from networkx.algorithms.flow import build_residual_network
>>> R = build_residual_network(H, "capacity")
>>> result = dict.fromkeys(G, dict())
>>> for u, v in itertools.combinations(G, 2):
...     k = len(minimum_st_edge_cut(G, u, v, auxiliary=H, residual=R))
...     result[u][v] = k
>>> all(result[u][v] == 5 for u, v in itertools.combinations(G, 2))
True
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> len(minimum_st_edge_cut(G, 0, 6, flow_func=shortest_augmenting_path))
5
```

## networkx.algorithms.connectivity.minimum_st_node_cut

```python
>>> import networkx as nx
>>> from networkx.algorithms.connectivity import minimum_st_node_cut
>>> G = nx.icosahedral_graph()
>>> len(minimum_st_node_cut(G, 0, 6))
5
>>> from networkx.algorithms.connectivity import build_auxiliary_node_connectivity
>>> H = build_auxiliary_node_connectivity(G)
>>> from networkx.algorithms.flow import build_residual_network
>>> R = build_residual_network(H, "capacity")
>>> len(minimum_st_node_cut(G, 0, 6, auxiliary=H, residual=R))
5
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> len(minimum_st_node_cut(G, 0, 6, flow_func=shortest_augmenting_path))
5
```

## networkx.minimum_edge_cut

```python
>>> import networkx as nx
>>> G = nx.icosahedral_graph()
>>> len(nx.minimum_edge_cut(G))
5
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> len(nx.minimum_edge_cut(G, flow_func=shortest_augmenting_path))
5
>>> nx.edge_connectivity(G, 3, 7)
5
```

## networkx.minimum_node_cut

```python
>>> import networkx as nx
>>> G = nx.icosahedral_graph()
>>> node_cut = nx.minimum_node_cut(G)
>>> len(node_cut)
5
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> node_cut == nx.minimum_node_cut(G, flow_func=shortest_augmenting_path)
True
>>> len(nx.minimum_node_cut(G, 3, 7))
5
```
