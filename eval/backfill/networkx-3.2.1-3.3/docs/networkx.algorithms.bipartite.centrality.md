# networkx.algorithms.bipartite.centrality

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.bipartite.betweenness_centrality

```python
>>> import networkx as nx
>>> G = nx.cycle_graph(4)
>>> top_nodes = {1, 2}
>>> nx.bipartite.betweenness_centrality(G, nodes=top_nodes)
{0: 0.25, 1: 0.25, 2: 0.25, 3: 0.25}
```

## networkx.algorithms.bipartite.closeness_centrality

```python
>>> import networkx as nx
>>> G = nx.wheel_graph(5)
>>> top_nodes = {0, 1, 2}
>>> nx.bipartite.closeness_centrality(G, nodes=top_nodes)
{0: 1.5, 1: 1.2, 2: 1.2, 3: 1.0, 4: 1.0}
```

## networkx.algorithms.bipartite.degree_centrality

```python
>>> import networkx as nx
>>> G = nx.wheel_graph(5)
>>> top_nodes = {0, 1, 2}
>>> nx.bipartite.degree_centrality(G, nodes=top_nodes)
{0: 2.0, 1: 1.5, 2: 1.5, 3: 1.0, 4: 1.0}
```
