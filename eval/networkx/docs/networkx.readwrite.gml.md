# networkx.readwrite.gml

Docstring examples shipped in networkx 2.8.8.

## networkx.generate_gml

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_node("1")
>>> print("\n".join(nx.generate_gml(G)))
graph [
  node [
    id 0
    label "1"
  ]
]
>>> G = nx.OrderedMultiGraph([("a", "b"), ("a", "b")])
>>> print("\n".join(nx.generate_gml(G)))
graph [
  multigraph 1
  node [
    id 0
    label "a"
  ]
  node [
    id 1
    label "b"
  ]
  edge [
    source 0
    target 1
    key 0
  ]
  edge [
    source 0
    target 1
    key 1
  ]
]
```

## networkx.read_gml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_gml(G, "test.gml")
>>> H = nx.read_gml("test.gml")
>>> H.nodes
NodeView(('0', '1', '2', '3'))
>>> J = nx.read_gml("test.gml", destringizer=int)
>>> J.nodes
NodeView((0, 1, 2, 3))
```

## networkx.write_gml

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_gml(G, "test.gml")
>>> nx.write_gml(G, "test.gml.gz")
```
