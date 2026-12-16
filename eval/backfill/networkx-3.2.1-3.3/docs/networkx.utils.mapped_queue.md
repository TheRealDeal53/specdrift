# networkx.utils.mapped_queue

Docstring examples shipped in networkx 3.2.1.

## networkx.utils.mapped_queue.MappedQueue

```python
>>> import networkx as nx
>>> colors_nm = {'red':665, 'blue': 470, 'green': 550}
>>> q = MappedQueue(colors_nm)
>>> q.remove('red')
>>> q.update('green', 'violet', 400)
>>> q.push('indigo', 425)
True
>>> [q.pop().element for i in range(len(q.heap))]
['violet', 'indigo', 'blue']
>>> q = MappedQueue([916, 50, 4609, 493, 237])
>>> q.remove(493)
>>> q.update(237, 1117)
>>> [q.pop() for i in range(len(q.heap))]
[50, 916, 1117, 4609]
>>> q = MappedQueue([100, 'a'])
Traceback (most recent call last):
 ...
TypeError: '<' not supported between instances of 'int' and 'str'
>>> q = MappedQueue({100: 0, 'a': 1 })
```
