# networkx.algorithms.assortativity.correlation

Docstring examples shipped in networkx 2.8.8.

## networkx.attribute_assortativity_coefficient

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_nodes_from([0, 1], color="red")
>>> G.add_nodes_from([2, 3], color="blue")
>>> G.add_edges_from([(0, 1), (2, 3)])
>>> print(nx.attribute_assortativity_coefficient(G, "color"))
1.0
```

## networkx.degree_assortativity_coefficient

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> r = nx.degree_assortativity_coefficient(G)
>>> print(f"{r:3.1f}")
-0.5
```

## networkx.degree_pearson_correlation_coefficient

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> r = nx.degree_pearson_correlation_coefficient(G)
>>> print(f"{r:3.1f}")
-0.5
```

## networkx.numeric_assortativity_coefficient

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_nodes_from([0, 1], size=2)
>>> G.add_nodes_from([2, 3], size=3)
>>> G.add_edges_from([(0, 1), (2, 3)])
>>> print(nx.numeric_assortativity_coefficient(G, "size"))
1.0
```
