# networkx.linalg.algebraicconnectivity

Docstring examples shipped in networkx 3.2.1.

## networkx.algebraic_connectivity

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> nx.algebraic_connectivity(G) > 0
True
>>> G.add_node(10)  # G is no longer connected
>>> nx.algebraic_connectivity(G) > 0
False
```

## networkx.fiedler_vector

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(5, 0)
>>> nx.fiedler_vector(G, normalized=True, seed=1)
array([-0.32864129, -0.32864129, -0.32864129, -0.32864129, -0.26072899,
        0.26072899,  0.32864129,  0.32864129,  0.32864129,  0.32864129])
```

## networkx.spectral_bisection

```python
>>> import networkx as nx
>>> G = nx.barbell_graph(3, 0)
>>> nx.spectral_bisection(G)
({0, 1, 2}, {3, 4, 5})
```
