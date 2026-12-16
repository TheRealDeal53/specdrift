# networkx.generators.random_graphs

Docstring examples shipped in networkx 2.8.8.

## networkx.binomial_graph

```python
>>> import networkx as nx
>>> nx.binomial_graph is nx.gnp_random_graph
True
>>> nx.erdos_renyi_graph is nx.gnp_random_graph
True
```

## networkx.random_kernel_graph

```python
>>> import networkx as nx
>>> def integral(u, w, z):
...     return c * (z - w)
>>> def root(u, w, r):
...     return r / c + w
>>> c = 1
>>> graph = nx.random_kernel_graph(1000, integral, root)
```

## networkx.random_shell_graph

```python
>>> import networkx as nx
>>> constructor = [(10, 20, 0.8), (20, 40, 0.8)]
>>> G = nx.random_shell_graph(constructor)
```
