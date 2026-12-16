# networkx.algorithms.tournament

Docstring examples shipped in networkx 3.2.1.

## networkx.algorithms.tournament

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
>>> nx.is_tournament(G)
True
>>> nx.tournament.is_reachable(G, 0, 1)
True
```

## networkx.algorithms.tournament.hamiltonian_path

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
>>> nx.is_tournament(G)
True
>>> nx.tournament.hamiltonian_path(G)
[0, 1, 2, 3]
```

## networkx.algorithms.tournament.is_reachable

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(1, 0), (1, 3), (1, 2), (2, 3), (2, 0), (3, 0)])
>>> nx.is_tournament(G)
True
>>> nx.tournament.is_reachable(G, 1, 3)
True
>>> nx.tournament.is_reachable(G, 3, 2)
False
```

## networkx.algorithms.tournament.is_strongly_connected

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 0)])
>>> nx.is_tournament(G)
True
>>> nx.tournament.is_strongly_connected(G)
True
>>> G.remove_edge(3, 0)
>>> G.add_edge(0, 3)
>>> nx.is_tournament(G)
True
>>> nx.tournament.is_strongly_connected(G)
False
```

## networkx.algorithms.tournament.score_sequence

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(1, 0), (1, 3), (0, 2), (0, 3), (2, 1), (3, 2)])
>>> nx.is_tournament(G)
True
>>> nx.tournament.score_sequence(G)
[1, 1, 2, 2]
```

## networkx.is_tournament

```python
>>> import networkx as nx
>>> G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
>>> nx.is_tournament(G)
True
```
