# networkx.algorithms.distance_measures

Docstring examples shipped in networkx 3.2.1.

## networkx.barycenter

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> nx.barycenter(G)
[1, 3, 4]
```

## networkx.center

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> list(nx.center(G))
[1, 3, 4]
```

## networkx.diameter

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> nx.diameter(G)
3
```

## networkx.eccentricity

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> dict(nx.eccentricity(G))
{1: 2, 2: 3, 3: 2, 4: 2, 5: 3}
>>> dict(nx.eccentricity(G, v=[1, 5]))  # This returns the eccentricity of node 1 & 5
{1: 2, 5: 3}
```

## networkx.kemeny_constant

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> round(nx.kemeny_constant(G), 10)
3.2
```

## networkx.periphery

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> nx.periphery(G)
[2, 5]
```

## networkx.radius

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> nx.radius(G)
2
```

## networkx.resistance_distance

```python
>>> import networkx as nx
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> round(nx.resistance_distance(G, 1, 3), 10)
0.625
```
