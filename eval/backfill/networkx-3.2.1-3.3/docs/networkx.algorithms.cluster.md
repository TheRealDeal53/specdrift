# networkx.algorithms.cluster

Docstring examples shipped in networkx 3.2.1.

## networkx.average_clustering

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.average_clustering(G))
1.0
```

## networkx.clustering

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.clustering(G, 0))
1.0
>>> print(nx.clustering(G))
{0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
```

## networkx.generalized_degree

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.generalized_degree(G, 0))
Counter({3: 4})
>>> print(nx.generalized_degree(G))
{0: Counter({3: 4}), 1: Counter({3: 4}), 2: Counter({3: 4}), 3: Counter({3: 4}), 4: Counter({3: 4})}
>>> k1 = nx.generalized_degree(G, 0)
>>> sum([k * v for k, v in k1.items()]) / 2 == nx.triangles(G, 0)
True
```

## networkx.square_clustering

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.square_clustering(G, 0))
1.0
>>> print(nx.square_clustering(G))
{0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
```

## networkx.transitivity

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.transitivity(G))
1.0
```

## networkx.triangles

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> print(nx.triangles(G, 0))
6
>>> print(nx.triangles(G))
{0: 6, 1: 6, 2: 6, 3: 6, 4: 6}
>>> print(list(nx.triangles(G, [0, 1]).values()))
[6, 6]
```
