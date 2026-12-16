# networkx.algorithms.lowest_common_ancestors

Docstring examples shipped in networkx 3.2.1.

## networkx.all_pairs_lowest_common_ancestor

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (0, 3), (1, 2)])
>>> dict(nx.all_pairs_lowest_common_ancestor(G))
{(0, 0): 0, (0, 1): 0, (0, 3): 0, (0, 2): 0, (1, 1): 1, (1, 3): 0, (1, 2): 1, (3, 3): 3, (3, 2): 0, (2, 2): 2}
>>> dict(nx.all_pairs_lowest_common_ancestor(G, pairs=[(1, 2), (2, 3)]))
{(1, 2): 1, (2, 3): 0}
```

## networkx.lowest_common_ancestor

```python
>>> import networkx as nx
>>> G = nx.DiGraph()
>>> nx.add_path(G, (0, 1, 2, 3))
>>> nx.add_path(G, (0, 4, 3))
>>> nx.lowest_common_ancestor(G, 2, 4)
0
```

## networkx.tree_all_pairs_lowest_common_ancestor

```python
>>> import networkx as nx
>>> import pprint
>>> G = nx.DiGraph([(1, 3), (2, 4), (1, 2)])
>>> pprint.pprint(dict(nx.tree_all_pairs_lowest_common_ancestor(G)))
{(1, 1): 1,
 (2, 1): 1,
 (2, 2): 2,
 (3, 1): 1,
 (3, 2): 1,
 (3, 3): 3,
 (3, 4): 1,
 (4, 1): 1,
 (4, 2): 2,
 (4, 4): 4}
>>> dict(nx.tree_all_pairs_lowest_common_ancestor(G, pairs=[(1, 4), (2, 3)]))
{(2, 3): 1, (1, 4): 1}
```
