# networkx.drawing.nx_agraph

Docstring examples shipped in networkx 2.8.8.

## networkx.drawing.nx_agraph

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> A = nx.nx_agraph.to_agraph(G)
>>> H = nx.nx_agraph.from_agraph(A)
```

## networkx.drawing.nx_agraph.from_agraph

```python
>>> import networkx as nx
>>> K5 = nx.complete_graph(5)
>>> A = nx.nx_agraph.to_agraph(K5)
>>> G = nx.nx_agraph.from_agraph(A)
```

## networkx.drawing.nx_agraph.graphviz_layout

```python
>>> import networkx as nx
>>> G = nx.petersen_graph()
>>> pos = nx.nx_agraph.graphviz_layout(G)
>>> pos = nx.nx_agraph.graphviz_layout(G, prog="dot")
```

## networkx.drawing.nx_agraph.pygraphviz_layout

```python
>>> import networkx as nx
>>> G = nx.petersen_graph()
>>> pos = nx.nx_agraph.graphviz_layout(G)
>>> pos = nx.nx_agraph.graphviz_layout(G, prog="dot")
>>> H = nx.convert_node_labels_to_integers(G, label_attribute="node_label")
>>> H_layout = nx.nx_agraph.pygraphviz_layout(G, prog="dot")
>>> G_layout = {H.nodes[n]["node_label"]: p for n, p in H_layout.items()}
```

## networkx.drawing.nx_agraph.to_agraph

```python
>>> import networkx as nx
>>> K5 = nx.complete_graph(5)
>>> A = nx.nx_agraph.to_agraph(K5)
```
