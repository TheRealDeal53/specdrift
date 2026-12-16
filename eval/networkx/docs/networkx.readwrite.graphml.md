# networkx.readwrite.graphml

Docstring examples shipped in networkx 2.8.8.

## networkx.generate_graphml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> linefeed = chr(10)  # linefeed = 
>>> s = linefeed.join(nx.generate_graphml(G))
```

## networkx.parse_graphml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> linefeed = chr(10)  # linefeed = 
>>> s = linefeed.join(nx.generate_graphml(G))
>>> H = nx.parse_graphml(s)
```

## networkx.write_graphml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_graphml_lxml(G, "fourpath.graphml")
```

## networkx.write_graphml_xml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_graphml(G, "test.graphml")
```
