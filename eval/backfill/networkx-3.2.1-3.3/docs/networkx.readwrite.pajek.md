# networkx.readwrite.pajek

Docstring examples shipped in networkx 3.2.1.

## networkx.read_pajek

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_pajek(G, "test.net")
>>> G = nx.read_pajek("test.net")
>>> G1 = nx.Graph(G)
```

## networkx.write_pajek

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_pajek(G, "test.net")
```
