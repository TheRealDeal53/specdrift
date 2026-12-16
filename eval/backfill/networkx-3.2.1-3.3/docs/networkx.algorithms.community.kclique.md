# networkx.algorithms.community.kclique

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.community.k_clique_communities

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> K5 = nx.convert_node_labels_to_integers(G, first_label=2)
>>> G.add_edges_from(K5.edges())
>>> c = list(nx.community.k_clique_communities(G, 4))
>>> sorted(list(c[0]))
[0, 1, 2, 3, 4, 5, 6]
>>> list(nx.community.k_clique_communities(G, 6))
[]
```
