# networkx.algorithms.richclub

Docstring examples shipped in networkx 3.2.1.

## networkx.rich_club_coefficient

```python
>>> import networkx as nx
>>> G = nx.Graph([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (4, 5)])
>>> rc = nx.rich_club_coefficient(G, normalized=False, seed=42)
>>> rc[0]
0.4
```
