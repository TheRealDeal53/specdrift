# networkx.drawing.nx_pydot

Docstring examples shipped in networkx 2.8.8.

## networkx.drawing.nx_pydot

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> PG = nx.nx_pydot.to_pydot(G)
>>> H = nx.nx_pydot.from_pydot(PG)
```

## networkx.drawing.nx_pydot.from_pydot

```python
>>> import networkx as nx
>>> K5 = nx.complete_graph(5)
>>> A = nx.nx_pydot.to_pydot(K5)
>>> G = nx.nx_pydot.from_pydot(A)  # return MultiGraph
>>> G = nx.Graph(nx.nx_pydot.from_pydot(A))
```

## networkx.drawing.nx_pydot.graphviz_layout

```python
>>> import networkx as nx
>>> G = nx.complete_graph(4)
>>> pos = nx.nx_pydot.graphviz_layout(G)
>>> pos = nx.nx_pydot.graphviz_layout(G, prog="dot")
```

## networkx.drawing.nx_pydot.pydot_layout

```python
>>> import networkx as nx
>>> G = nx.complete_graph(4)
>>> pos = nx.nx_pydot.pydot_layout(G)
>>> pos = nx.nx_pydot.pydot_layout(G, prog="dot")
```

## networkx.drawing.nx_pydot.to_pydot

```python
>>> import networkx as nx
>>> K5 = nx.complete_graph(5)
>>> P = nx.nx_pydot.to_pydot(K5)
```
