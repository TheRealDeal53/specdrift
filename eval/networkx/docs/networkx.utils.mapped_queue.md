# networkx.utils.mapped_queue

Docstring examples shipped in networkx 2.8.8.

## networkx.utils.mapped_queue.MappedQueue

```python
>>> import networkx as nx
>>> q = MappedQueue([916, 50, 4609, 493, 237])
>>> q.push(1310)
True
>>> [q.pop() for i in range(len(q.heap))]
[50, 237, 493, 916, 1310, 4609]
>>> q = MappedQueue([916, 50, 4609, 493, 237])
>>> q.remove(493)
>>> q.update(237, 1117)
>>> [q.pop() for i in range(len(q.heap))]
[50, 916, 1117, 4609]
```
