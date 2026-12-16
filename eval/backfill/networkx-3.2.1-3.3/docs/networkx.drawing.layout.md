# networkx.drawing.layout

Docstring examples shipped in networkx 3.2.1.

## networkx.arf_layout

```python
>>> import networkx as nx
>>> G = nx.grid_graph((5, 5))
>>> pos = nx.arf_layout(G)
```

## networkx.bipartite_layout

```python
>>> import networkx as nx
>>> G = nx.bipartite.gnmk_random_graph(3, 5, 10, seed=123)
>>> top = nx.bipartite.sets(G)[0]
>>> pos = nx.bipartite_layout(G, top)
```

## networkx.circular_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.circular_layout(G)
```

## networkx.kamada_kawai_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.kamada_kawai_layout(G)
```

## networkx.multipartite_layout

```python
>>> import networkx as nx
>>> G = nx.complete_multipartite_graph(28, 16, 10)
>>> pos = nx.multipartite_layout(G)
```

## networkx.planar_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.planar_layout(G)
```

## networkx.random_layout

```python
>>> import networkx as nx
>>> G = nx.lollipop_graph(4, 3)
>>> pos = nx.random_layout(G)
```

## networkx.rescale_layout_dict

```python
>>> import networkx as nx
>>> import numpy as np
>>> pos = {0: np.array((0, 0)), 1: np.array((1, 1)), 2: np.array((0.5, 0.5))}
>>> nx.rescale_layout_dict(pos)
{0: array([-1., -1.]), 1: array([1., 1.]), 2: array([0., 0.])}
>>> pos = {0: np.array((0, 0)), 1: np.array((-1, 1)), 2: np.array((-0.5, 0.5))}
>>> nx.rescale_layout_dict(pos, scale=2)
{0: array([ 2., -2.]), 1: array([-2.,  2.]), 2: array([0., 0.])}
```

## networkx.shell_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> shells = [[0], [1, 2, 3]]
>>> pos = nx.shell_layout(G, shells)
```

## networkx.spectral_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.spectral_layout(G)
```

## networkx.spiral_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.spiral_layout(G)
>>> nx.draw(G, pos=pos)
```

## networkx.spring_layout

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> pos = nx.spring_layout(G)
>>> pos = nx.fruchterman_reingold_layout(G)
```
