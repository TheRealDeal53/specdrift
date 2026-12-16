# networkx.readwrite.json_graph.adjacency

Docstring examples shipped in networkx 3.2.1.

## networkx.adjacency_data

```python
>>> import networkx as nx
>>> from networkx.readwrite import json_graph
>>> G = nx.Graph([(1, 2)])
>>> data = json_graph.adjacency_data(G)
>>> import json
>>> s = json.dumps(data)
```

## networkx.adjacency_graph

```python
>>> import networkx as nx
>>> from networkx.readwrite import json_graph
>>> G = nx.Graph([(1, 2)])
>>> data = json_graph.adjacency_data(G)
>>> H = json_graph.adjacency_graph(data)
```
