# networkx.algorithms.isomorphism.isomorphvf2

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.isomorphism.isomorphvf2

```python
>>> import networkx as nx
>>> from networkx.algorithms import isomorphism
>>> G1 = nx.path_graph(4)
>>> G2 = nx.path_graph(4)
>>> GM = isomorphism.GraphMatcher(G1, G2)
>>> GM.is_isomorphic()
True
>>> GM.mapping
{0: 0, 1: 1, 2: 2, 3: 3}
>>> G1 = nx.path_graph(4, create_using=nx.DiGraph())
>>> G2 = nx.path_graph(4, create_using=nx.DiGraph())
>>> DiGM = isomorphism.DiGraphMatcher(G1, G2)
>>> DiGM.is_isomorphic()
True
>>> DiGM.mapping
{0: 0, 1: 1, 2: 2, 3: 3}
```
