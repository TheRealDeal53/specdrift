# networkx.drawing.nx_pylab

Docstring examples shipped in networkx 3.2.1.

## networkx.draw

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> nx.draw(G)
>>> nx.draw(G, pos=nx.spring_layout(G))  # use spring layout
>>> import matplotlib.pyplot as plt
>>> G = nx.dodecahedral_graph()
>>> nx.draw(G)  # networkx draw()
>>> plt.draw()  # pyplot draw()
```

## networkx.draw_circular

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.circular_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(5)
>>> nx.draw_circular(G)
```

## networkx.draw_kamada_kawai

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.kamada_kawai_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(5)
>>> nx.draw_kamada_kawai(G)
```

## networkx.draw_networkx

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> nx.draw(G)
>>> nx.draw(G, pos=nx.spring_layout(G))  # use spring layout
>>> import matplotlib.pyplot as plt
>>> limits = plt.axis("off")  # turn off axis
```

## networkx.draw_networkx_edge_labels

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> edge_labels = nx.draw_networkx_edge_labels(G, pos=nx.spring_layout(G))
```

## networkx.draw_networkx_edges

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> edges = nx.draw_networkx_edges(G, pos=nx.spring_layout(G))
>>> G = nx.DiGraph()
>>> G.add_edges_from([(1, 2), (1, 3), (2, 3)])
>>> arcs = nx.draw_networkx_edges(G, pos=nx.spring_layout(G))
>>> alphas = [0.3, 0.4, 0.5]
>>> for i, arc in enumerate(arcs):  # change alpha values of arcs
...     arc.set_alpha(alphas[i])
>>> import matplotlib.pyplot as plt
>>> fig, ax = plt.subplots()
>>> G = nx.Graph([(0, 1), (0, 0)])  # Self-loop at node 0
>>> edge_collection = nx.draw_networkx_edges(G, pos=nx.circular_layout(G), ax=ax)
>>> self_loop_fap = ax.patches[0]
```

## networkx.draw_networkx_labels

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> labels = nx.draw_networkx_labels(G, pos=nx.spring_layout(G))
```

## networkx.draw_networkx_nodes

```python
>>> import networkx as nx
>>> G = nx.dodecahedral_graph()
>>> nodes = nx.draw_networkx_nodes(G, pos=nx.spring_layout(G))
```

## networkx.draw_planar

```python
>>> import networkx as nx
>>> G = nx.path_graph(5)
>>> pos = nx.planar_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(4)
>>> nx.draw_planar(G)
```

## networkx.draw_random

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.random_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.lollipop_graph(4, 3)
>>> nx.draw_random(G)
```

## networkx.draw_shell

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.shell_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(4)
>>> shells = [[0], [1, 2, 3]]
>>> nx.draw_shell(G, nlist=shells)
```

## networkx.draw_spectral

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.spectral_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(5)
>>> nx.draw_spectral(G)
```

## networkx.draw_spring

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> pos = nx.spring_layout(G)
>>> nx.draw(G, pos=pos)  # Draw the original graph
>>> nx.draw(G.subgraph([0, 1, 2]), pos=pos, node_color="red")
>>> G = nx.path_graph(20)
>>> nx.draw_spring(G)
```

## networkx.drawing.nx_pylab

```python
>>> import networkx as nx
>>> G = nx.complete_graph(5)
>>> nx.draw(G)
```
