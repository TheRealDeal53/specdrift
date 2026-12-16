# networkx.generators.community

Docstring examples shipped in networkx 3.2.1.

## networkx.LFR_benchmark_graph

```python
>>> import networkx as nx
>>> from networkx.generators.community import LFR_benchmark_graph
>>> n = 250
>>> tau1 = 3
>>> tau2 = 1.5
>>> mu = 0.1
>>> G = LFR_benchmark_graph(
...     n, tau1, tau2, mu, average_degree=5, min_community=20, seed=10
... )
>>> communities = {frozenset(G.nodes[v]["community"]) for v in G}
```

## networkx.caveman_graph

```python
>>> import networkx as nx
>>> G = nx.caveman_graph(3, 3)
```

## networkx.connected_caveman_graph

```python
>>> import networkx as nx
>>> G = nx.connected_caveman_graph(3, 3)
```

## networkx.gaussian_random_partition_graph

```python
>>> import networkx as nx
>>> G = nx.gaussian_random_partition_graph(100, 10, 10, 0.25, 0.1)
>>> len(G)
100
```

## networkx.planted_partition_graph

```python
>>> import networkx as nx
>>> G = nx.planted_partition_graph(4, 3, 0.5, 0.1, seed=42)
```

## networkx.random_partition_graph

```python
>>> import networkx as nx
>>> G = nx.random_partition_graph([10, 10, 10], 0.25, 0.01)
>>> len(G)
30
>>> partition = G.graph["partition"]
>>> len(partition)
3
```

## networkx.relaxed_caveman_graph

```python
>>> import networkx as nx
>>> G = nx.relaxed_caveman_graph(2, 3, 0.1, seed=42)
```

## networkx.ring_of_cliques

```python
>>> import networkx as nx
>>> G = nx.ring_of_cliques(8, 4)
```

## networkx.stochastic_block_model

```python
>>> import networkx as nx
>>> sizes = [75, 75, 300]
>>> probs = [[0.25, 0.05, 0.02], [0.05, 0.35, 0.07], [0.02, 0.07, 0.40]]
>>> g = nx.stochastic_block_model(sizes, probs, seed=0)
>>> len(g)
450
>>> H = nx.quotient_graph(g, g.graph["partition"], relabel=True)
>>> for v in H.nodes(data=True):
...     print(round(v[1]["density"], 3))
0.245
0.348
0.405
>>> for v in H.edges(data=True):
...     print(round(1.0 * v[2]["weight"] / (sizes[v[0]] * sizes[v[1]]), 3))
0.051
0.022
0.07
```

## networkx.windmill_graph

```python
>>> import networkx as nx
>>> G = nx.windmill_graph(4, 5)
```
