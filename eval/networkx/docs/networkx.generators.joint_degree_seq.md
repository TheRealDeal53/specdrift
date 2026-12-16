# networkx.generators.joint_degree_seq

Docstring examples shipped in networkx 2.8.8.

## networkx.directed_joint_degree_graph

```python
>>> import networkx as nx
>>> in_degrees = [0, 1, 1, 2]
>>> out_degrees = [1, 1, 1, 1]
>>> nkk = {1: {1: 2, 2: 2}}
>>> G = nx.directed_joint_degree_graph(in_degrees, out_degrees, nkk)
```

## networkx.joint_degree_graph

```python
>>> import networkx as nx
>>> joint_degrees = {
...     1: {4: 1},
...     2: {2: 2, 3: 2, 4: 2},
...     3: {2: 2, 4: 1},
...     4: {1: 1, 2: 2, 3: 1},
... }
>>> G = nx.joint_degree_graph(joint_degrees)
```
