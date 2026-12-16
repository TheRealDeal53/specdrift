# networkx.algorithms.coloring.equitable_coloring

Docstring examples shipped in networkx 2.8.8.

## networkx.equitable_color

```python
>>> import networkx as nx
>>> G = nx.cycle_graph(4)
>>> d = nx.coloring.equitable_color(G, num_colors=3)
>>> nx.algorithms.coloring.equitable_coloring.is_equitable(G, d)
True
```
