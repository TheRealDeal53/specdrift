# networkx.linalg.algebraicconnectivity

Docstring examples shipped in networkx 2.8.8.

## networkx.fiedler_vector

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(5, 0)
>>> nx.fiedler_vector(G, normalized=True, seed=1)
array([-0.32864129, -0.32864129, -0.32864129, -0.32864129, -0.26072899,
        0.26072899,  0.32864129,  0.32864129,  0.32864129,  0.32864129])
```
