# networkx.generators.degree_seq

Docstring examples shipped in networkx 3.2.1.

## networkx.configuration_model

```python
>>> import networkx as nx
>>> sequence = nx.random_powerlaw_tree_sequence(100, tries=5000)
>>> G = nx.configuration_model(sequence)
>>> len(G)
100
>>> actual_degrees = [d for v, d in G.degree()]
>>> actual_degrees == sequence
True
>>> G = nx.Graph(G)
>>> G.remove_edges_from(nx.selfloop_edges(G))
```

## networkx.directed_configuration_model

```python
>>> import networkx as nx
>>> D = nx.DiGraph([(0, 1), (1, 2), (2, 3)])
>>> din = list(d for n, d in D.in_degree())
>>> dout = list(d for n, d in D.out_degree())
>>> din.append(1)
>>> dout[0] = 2
>>> # We now expect an edge from node 0 to a new node, node 3.
... D = nx.directed_configuration_model(din, dout)
>>> D = nx.DiGraph(D)
>>> D.remove_edges_from(nx.selfloop_edges(D))
```

## networkx.expected_degree_graph

```python
>>> import networkx as nx
>>> z = [10 for i in range(100)]
>>> G = nx.expected_degree_graph(z)
```

## networkx.random_degree_sequence_graph

```python
>>> import networkx as nx
>>> sequence = [1, 2, 2, 3]
>>> G = nx.random_degree_sequence_graph(sequence, seed=42)
>>> sorted(d for n, d in G.degree())
[1, 2, 2, 3]
```
