# networkx.readwrite.adjlist

Docstring examples shipped in networkx 2.8.8.

## networkx.generate_adjlist

```python
>>> import networkx as nx
>>> G = nx.lollipop_graph(4, 3)
>>> for line in nx.generate_adjlist(G):
...     print(line)
0 1 2 3
1 2 3
2 3
3 4
4 5
5 6
6
```

## networkx.parse_adjlist

```python
>>> import networkx as nx
>>> lines = ["1 2 5", "2 3 4", "3 5", "4", "5"]
>>> G = nx.parse_adjlist(lines, nodetype=int)
>>> nodes = [1, 2, 3, 4, 5]
>>> all(node in G for node in nodes)
True
>>> edges = [(1, 2), (1, 5), (2, 3), (2, 4), (3, 5)]
>>> all((u, v) in G.edges() or (v, u) in G.edges() for (u, v) in edges)
True
```

## networkx.read_adjlist

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_adjlist(G, "test.adjlist")
>>> G = nx.read_adjlist("test.adjlist")
>>> fh = open("test.adjlist", "rb")
>>> G = nx.read_adjlist(fh)
>>> nx.write_adjlist(G, "test.adjlist.gz")
>>> G = nx.read_adjlist("test.adjlist.gz")
>>> G = nx.read_adjlist("test.adjlist", nodetype=int)
>>> G = nx.read_adjlist("test.adjlist", create_using=nx.DiGraph)
```

## networkx.write_adjlist

```python
>>> import networkx as nx
>>> G = nx.path_graph(4)
>>> nx.write_adjlist(G, "test.adjlist")
>>> fh = open("test.adjlist", "wb")
>>> nx.write_adjlist(G, fh)
```
