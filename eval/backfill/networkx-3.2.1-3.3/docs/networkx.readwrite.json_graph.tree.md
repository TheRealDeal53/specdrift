# networkx.readwrite.json_graph.tree

Docstring examples shipped in networkx 3.2.1.

## networkx.tree_data

```python
>>> import networkx as nx
>>> from networkx.readwrite import json_graph
>>> G = nx.DiGraph([(1, 2)])
>>> data = json_graph.tree_data(G, root=1)
>>> import json
>>> s = json.dumps(data)
```

## networkx.tree_graph

```python
>>> import networkx as nx
>>> from networkx.readwrite import json_graph
>>> G = nx.DiGraph([(1, 2)])
>>> data = json_graph.tree_data(G, root=1)
>>> H = json_graph.tree_graph(data)
```
