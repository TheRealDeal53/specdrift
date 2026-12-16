# networkx.algorithms.tree.operations

Docstring examples shipped in networkx 3.2.1.

## networkx.join_trees

```python
>>> import networkx as nx
>>> h = 4
>>> left = nx.balanced_tree(2, h)
>>> right = nx.balanced_tree(2, h)
>>> joined_tree = nx.join([(left, 0), (right, 0)])
>>> nx.is_isomorphic(joined_tree, nx.balanced_tree(2, h + 1))
True
```
