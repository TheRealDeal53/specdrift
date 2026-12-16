# networkx.readwrite.gexf

Docstring examples shipped in networkx 3.2.1.

## networkx.generate_gexf

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> linefeed = chr(10)  # linefeed=
>>> s = linefeed.join(nx.generate_gexf(G))
```

## networkx.write_gexf

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_gexf(G, "test.gexf")
>>> G.nodes[0]["viz"] = {"size": 54}
>>> G.nodes[0]["viz"]["position"] = {"x": 0, "y": 1}
>>> G.nodes[0]["viz"]["color"] = {"r": 0, "g": 0, "b": 256}
```
