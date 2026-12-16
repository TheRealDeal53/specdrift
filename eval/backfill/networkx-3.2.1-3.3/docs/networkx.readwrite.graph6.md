# networkx.readwrite.graph6

Docstring examples shipped in networkx 3.2.1.

## networkx.from_graph6_bytes

```python
>>> import networkx as nx
>>> G = nx.from_graph6_bytes(b"A_")
>>> sorted(G.edges())
[(0, 1)]
```

## networkx.read_graph6

```python
>>> import networkx as nx
>>> import tempfile
>>> with tempfile.NamedTemporaryFile(delete=False) as f:
...     _ = f.write(b">>graph6<<A_\n")
...     _ = f.seek(0)
...     G = nx.read_graph6(f.name)
>>> list(G.edges())
[(0, 1)]
>>> import tempfile
>>> with tempfile.NamedTemporaryFile() as f:
...     _ = f.write(b">>graph6<<A_\n")
...     _ = f.seek(0)
...     G = nx.read_graph6(f)
>>> list(G.edges())
[(0, 1)]
```

## networkx.to_graph6_bytes

```python
>>> import networkx as nx
>>> nx.to_graph6_bytes(nx.path_graph(2))
b'>>graph6<<A_\n'
```

## networkx.write_graph6

```python
>>> import networkx as nx
>>> import tempfile
>>> with tempfile.NamedTemporaryFile(delete=False) as f:
...     nx.write_graph6(nx.path_graph(2), f.name)
...     _ = f.seek(0)
...     print(f.read())
b'>>graph6<<A_\n'
```
