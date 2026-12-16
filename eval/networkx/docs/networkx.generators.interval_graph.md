# networkx.generators.interval_graph

Docstring examples shipped in networkx 2.8.8.

## networkx.interval_graph

```python
>>> import networkx as nx
>>> intervals = [(-2, 3), [1, 4], (2, 3), (4, 6)]
>>> G = nx.interval_graph(intervals)
>>> sorted(G.edges)
[((-2, 3), (1, 4)), ((-2, 3), (2, 3)), ((1, 4), (2, 3)), ((1, 4), (4, 6))]
```
