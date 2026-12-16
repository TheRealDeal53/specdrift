# networkx.algorithms.connectivity.connectivity

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.connectivity.local_edge_connectivity

```python
>>> import networkx as nx
>>> from networkx.algorithms.connectivity import local_edge_connectivity
>>> G = nx.icosahedral_graph()
>>> local_edge_connectivity(G, 0, 6)
5
>>> import itertools
>>> from networkx.algorithms.connectivity import build_auxiliary_edge_connectivity
>>> H = build_auxiliary_edge_connectivity(G)
>>> from networkx.algorithms.flow import build_residual_network
>>> R = build_residual_network(H, "capacity")
>>> result = dict.fromkeys(G, dict())
>>> for u, v in itertools.combinations(G, 2):
...     k = local_edge_connectivity(G, u, v, auxiliary=H, residual=R)
...     result[u][v] = k
>>> all(result[u][v] == 5 for u, v in itertools.combinations(G, 2))
True
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> local_edge_connectivity(G, 0, 6, flow_func=shortest_augmenting_path)
5
```

## networkx.algorithms.connectivity.local_node_connectivity

```python
>>> import networkx as nx
>>> from networkx.algorithms.connectivity import local_node_connectivity
>>> G = nx.icosahedral_graph()
>>> local_node_connectivity(G, 0, 6)
5
>>> import itertools
>>> from networkx.algorithms.connectivity import build_auxiliary_node_connectivity
>>> H = build_auxiliary_node_connectivity(G)
>>> from networkx.algorithms.flow import build_residual_network
>>> R = build_residual_network(H, "capacity")
>>> result = dict.fromkeys(G, dict())
>>> for u, v in itertools.combinations(G, 2):
...     k = local_node_connectivity(G, u, v, auxiliary=H, residual=R)
...     result[u][v] = k
>>> all(result[u][v] == 5 for u, v in itertools.combinations(G, 2))
True
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> local_node_connectivity(G, 0, 6, flow_func=shortest_augmenting_path)
5
```

## networkx.edge_connectivity

```python
>>> import networkx as nx
>>> G = nx.icosahedral_graph()
>>> nx.edge_connectivity(G)
5
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> nx.edge_connectivity(G, flow_func=shortest_augmenting_path)
5
>>> nx.edge_connectivity(G, 3, 7)
5
```

## networkx.node_connectivity

```python
>>> import networkx as nx
>>> G = nx.icosahedral_graph()
>>> nx.node_connectivity(G)
5
>>> from networkx.algorithms.flow import shortest_augmenting_path
>>> nx.node_connectivity(G, flow_func=shortest_augmenting_path)
5
>>> nx.node_connectivity(G, 3, 7)
5
```
