# networkx.utils.union_find

Docstring examples shipped in networkx 3.2.1.

## networkx.utils.UnionFind.to_sets

```python
>>> import networkx as nx
>>> partition = UnionFind("xyz")
>>> sorted(map(sorted, partition.to_sets()))
[['x'], ['y'], ['z']]
>>> partition.union("x", "y")
>>> sorted(map(sorted, partition.to_sets()))
[['x', 'y'], ['z']]
```
