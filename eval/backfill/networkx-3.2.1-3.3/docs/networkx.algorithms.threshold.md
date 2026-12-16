# networkx.algorithms.threshold

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.threshold.find_threshold_graph

```python
>>> import networkx as nx
>>> from networkx.algorithms.threshold import find_threshold_graph
>>> G = nx.barbell_graph(3, 3)
>>> T = find_threshold_graph(G)
>>> T.nodes # may vary
NodeView((7, 8, 5, 6))
```

## networkx.algorithms.threshold.is_threshold_graph

```python
>>> import networkx as nx
>>> from networkx.algorithms.threshold import is_threshold_graph
>>> G = nx.path_graph(3)
>>> is_threshold_graph(G)
True
>>> G = nx.barbell_graph(3, 3)
>>> is_threshold_graph(G)
False
```
