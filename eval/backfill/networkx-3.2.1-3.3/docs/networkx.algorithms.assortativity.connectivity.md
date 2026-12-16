# networkx.algorithms.assortativity.connectivity

Docstring examples shipped in networkx 3.2.1.

## networkx.average_degree_connectivity

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> G.edges[1, 2]["weight"] = 3
>>> nx.average_degree_connectivity(G)
{1: 2.0, 2: 1.5}
>>> nx.average_degree_connectivity(G, weight="weight")
{1: 2.0, 2: 1.75}
```
