# networkx.classes.reportviews

Docstring examples shipped in networkx 2.8.8.

## networkx.classes.reportviews.DegreeView

```python
>>> import networkx as nx
>>> G = nx.path_graph(3)
>>> DV = G.degree()
>>> assert DV[2] == 1
>>> assert G.degree[2] == 1
>>> assert sum(deg for n, deg in DV) == 4
>>> DVweight = G.degree(weight="span")
>>> G.add_edge(1, 2, span=34)
>>> DVweight[2]
34
>>> DVweight[0]  #  default edge weight is 1
1
>>> sum(span for n, span in DVweight)  # sum weighted degrees
70
>>> DVnbunch = G.degree(nbunch=(1, 2))
>>> assert len(list(DVnbunch)) == 2  # iteration over nbunch only
```

## networkx.classes.reportviews.DiDegreeView

```python
>>> import networkx as nx
>>> G = nx.path_graph(3)
>>> DV = G.degree()
>>> assert DV[2] == 1
>>> assert sum(deg for n, deg in DV) == 4
>>> DVweight = G.degree(weight="span")
>>> G.add_edge(1, 2, span=34)
>>> DVweight[2]
34
>>> DVweight[0]  #  default edge weight is 1
1
>>> sum(span for n, span in DVweight)  # sum weighted degrees
70
>>> DVnbunch = G.degree(nbunch=(1, 2))
>>> assert len(list(DVnbunch)) == 2  # iteration over nbunch only
```

## networkx.classes.reportviews.EdgeDataView

```python
>>> import networkx as nx
>>> G = nx.path_graph(3)
>>> G.add_edge(1, 2, foo="bar")
>>> list(G.edges(data="foo", default="biz"))
[(0, 1, 'biz'), (1, 2, 'bar')]
>>> assert (0, 1, "biz") in G.edges(data="foo", default="biz")
```

## networkx.classes.reportviews.EdgeView

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> EV = G.edges()
>>> (2, 3) in EV
True
>>> for u, v in EV:
...     print((u, v))
(0, 1)
(1, 2)
(2, 3)
>>> assert EV & {(1, 2), (3, 4)} == {(1, 2)}
>>> EVdata = G.edges(data="color", default="aqua")
>>> G.add_edge(2, 3, color="blue")
>>> assert (2, 3, "blue") in EVdata
>>> for u, v, c in EVdata:
...     print(f"({u}, {v}) has color: {c}")
(0, 1) has color: aqua
(1, 2) has color: aqua
(2, 3) has color: blue
>>> EVnbunch = G.edges(nbunch=2)
>>> assert (2, 3) in EVnbunch
>>> assert (0, 1) not in EVnbunch
>>> for u, v in EVnbunch:
...     assert u == 2 or v == 2
>>> MG = nx.path_graph(4, create_using=nx.MultiGraph)
>>> EVmulti = MG.edges(keys=True)
>>> (2, 3, 0) in EVmulti
True
>>> (2, 3) in EVmulti  # 2-tuples work even when keys is True
True
>>> key = MG.add_edge(2, 3)
>>> for u, v, k in EVmulti:
...     print((u, v, k))
(0, 1, 0)
(1, 2, 0)
(2, 3, 0)
(2, 3, 1)
```

## networkx.classes.reportviews.NodeView

```python
>>> import networkx as nx
>>> G = nx.path_graph(3)
>>> NV = G.nodes()
>>> 2 in NV
True
>>> for n in NV:
...     print(n)
0
1
2
>>> assert NV & {1, 2, 3} == {1, 2}
>>> G.add_node(2, color="blue")
>>> NV[2]
{'color': 'blue'}
>>> G.add_node(8, color="red")
>>> NDV = G.nodes(data=True)
>>> (2, NV[2]) in NDV
True
>>> for n, dd in NDV:
...     print((n, dd.get("color", "aqua")))
(0, 'aqua')
(1, 'aqua')
(2, 'blue')
(8, 'red')
>>> NDV[2] == NV[2]
True
>>> NVdata = G.nodes(data="color", default="aqua")
>>> (2, NVdata[2]) in NVdata
True
>>> for n, dd in NVdata:
...     print((n, dd))
(0, 'aqua')
(1, 'aqua')
(2, 'blue')
(8, 'red')
>>> NVdata[2] == NV[2]  # NVdata gets 'color', NV gets datadict
False
```

## networkx.classes.reportviews.NodeView.data

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_nodes_from([
...     (0, {"color": "red", "weight": 10}),
...     (1, {"color": "blue"}),
...     (2, {"color": "yellow", "weight": 2})
... ])
>>> G.nodes.data()
NodeDataView({0: {'color': 'red', 'weight': 10}, 1: {'color': 'blue'}, 2: {'color': 'yellow', 'weight': 2}})
>>> G.nodes.data("color")
NodeDataView({0: 'red', 1: 'blue', 2: 'yellow'}, data='color')
>>> G.nodes.data("weight", default=-999)
NodeDataView({0: 10, 1: -999, 2: 2}, data='weight')
>>> G.nodes.data("height")
NodeDataView({0: None, 1: None, 2: None}, data='height')
```

## networkx.classes.reportviews.OutEdgeView.data

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_edges_from([
...     (0, 1, {"dist": 3, "capacity": 20}),
...     (1, 2, {"dist": 4}),
...     (2, 0, {"dist": 5})
... ])
>>> G.edges.data()
EdgeDataView([(0, 1, {'dist': 3, 'capacity': 20}), (0, 2, {'dist': 5}), (1, 2, {'dist': 4})])
>>> G.edges.data("dist")
EdgeDataView([(0, 1, 3), (0, 2, 5), (1, 2, 4)])
>>> G.edges.data("dist", nbunch=[0])
EdgeDataView([(0, 1, 3), (0, 2, 5)])
>>> G.edges.data("capacity")
EdgeDataView([(0, 1, 20), (0, 2, None), (1, 2, None)])
>>> G.edges.data("speed")
EdgeDataView([(0, 1, None), (0, 2, None), (1, 2, None)])
```

## networkx.classes.reportviews.OutMultiEdgeView.data

```python
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_edges_from([
...     (0, 1, {"dist": 3, "capacity": 20}),
...     (1, 2, {"dist": 4}),
...     (2, 0, {"dist": 5})
... ])
>>> G.edges.data()
EdgeDataView([(0, 1, {'dist': 3, 'capacity': 20}), (0, 2, {'dist': 5}), (1, 2, {'dist': 4})])
>>> G.edges.data("dist")
EdgeDataView([(0, 1, 3), (0, 2, 5), (1, 2, 4)])
>>> G.edges.data("dist", nbunch=[0])
EdgeDataView([(0, 1, 3), (0, 2, 5)])
>>> G.edges.data("capacity")
EdgeDataView([(0, 1, 20), (0, 2, None), (1, 2, None)])
>>> G.edges.data("speed")
EdgeDataView([(0, 1, None), (0, 2, None), (1, 2, None)])
```
