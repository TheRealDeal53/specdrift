# networkx.algorithms.tournament

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.tournament

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
>>> tournament.is_tournament(G)
True
```

## networkx.algorithms.tournament.hamiltonian_path

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
>>> tournament.hamiltonian_path(G)
[0, 1, 2, 3]
```

## networkx.algorithms.tournament.is_reachable

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(1, 0), (1, 3), (1, 2), (2, 3), (2, 0), (3, 0)])
>>> tournament.is_reachable(G, 1, 3)
True
>>> tournament.is_reachable(G, 3, 2)
False
```

## networkx.algorithms.tournament.is_strongly_connected

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (3, 0)])
>>> tournament.is_strongly_connected(G)
True
>>> G.remove_edge(1, 3)
>>> tournament.is_strongly_connected(G)
False
```

## networkx.algorithms.tournament.is_tournament

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
>>> tournament.is_tournament(G)
True
```

## networkx.algorithms.tournament.score_sequence

```python
>>> import networkx as nx
>>> from networkx.algorithms import tournament
>>> G = nx.DiGraph([(1, 0), (1, 3), (0, 2), (0, 3), (2, 1), (3, 2)])
>>> tournament.score_sequence(G)
[1, 1, 2, 2]
```
