# networkx.algorithms.approximation.connectivity

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.approximation.all_pairs_node_connectivity

```python
>>> import networkx as nx
>>> G = nx.cycle_graph(3)
>>> G.add_edge(2, 3)
>>> import pprint  # for nice dictionary formatting
>>> pprint.pprint(nx.all_pairs_node_connectivity(G))
{0: {1: 2, 2: 2, 3: 1},
 1: {0: 2, 2: 2, 3: 1},
 2: {0: 2, 1: 2, 3: 1},
 3: {0: 1, 1: 1, 2: 1}}
```

## networkx.algorithms.approximation.local_node_connectivity

```python
>>> import networkx as nx
>>> from networkx.algorithms import approximation as approx
>>> G = nx.octahedral_graph()
>>> approx.local_node_connectivity(G, 0, 5)
4
```

## networkx.algorithms.approximation.node_connectivity

```python
>>> import networkx as nx
>>> from networkx.algorithms import approximation as approx
>>> G = nx.octahedral_graph()
>>> approx.node_connectivity(G)
4
```
