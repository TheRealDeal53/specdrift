# networkx.readwrite.multiline_adjlist

Docstring examples shipped in networkx 3.2.1.

## networkx.generate_multiline_adjlist

```python
>>> import networkx as nx
>>> G = nx.lollipop_graph(4, 3)
>>> for line in nx.generate_multiline_adjlist(G):
...     print(line)
0 3
1 {}
2 {}
3 {}
1 2
2 {}
3 {}
2 1
3 {}
3 1
4 {}
4 1
5 {}
5 1
6 {}
6 0
```

## networkx.parse_multiline_adjlist

```python
>>> import networkx as nx
>>> lines = [
...     "1 2",
...     "2 {'weight':3, 'name': 'Frodo'}",
...     "3 {}",
...     "2 1",
...     "5 {'weight':6, 'name': 'Saruman'}",
... ]
>>> G = nx.parse_multiline_adjlist(iter(lines), nodetype=int)
>>> list(G)
[1, 2, 3, 5]
```

## networkx.read_multiline_adjlist

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_multiline_adjlist(G, "test.adjlist")
>>> G = nx.read_multiline_adjlist("test.adjlist")
>>> fh = open("test.adjlist", "rb")
>>> G = nx.read_multiline_adjlist(fh)
>>> nx.write_multiline_adjlist(G, "test.adjlist.gz")
>>> G = nx.read_multiline_adjlist("test.adjlist.gz")
>>> G = nx.read_multiline_adjlist("test.adjlist", nodetype=int)
>>> G = nx.read_multiline_adjlist("test.adjlist")
>>> G = nx.read_multiline_adjlist("test.adjlist", create_using=nx.DiGraph)
```

## networkx.write_multiline_adjlist

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_multiline_adjlist(G, "test.adjlist")
>>> fh = open("test.adjlist", "wb")
>>> nx.write_multiline_adjlist(G, fh)
>>> nx.write_multiline_adjlist(G, "test.adjlist.gz")
```
