# networkx.convert

Docstring examples shipped in networkx 2.8.8.

## networkx.convert

```python
>>> import networkx as nx
>>> d = {0: {1: 1}}  # dict-of-dicts single edge (0,1)
>>> G = nx.Graph(d)
```

## networkx.from_dict_of_dicts

```python
>>> import networkx as nx
>>> dod = {0: {1: {"weight": 1}}}  # single edge (0,1)
>>> G = nx.from_dict_of_dicts(dod)
>>> G = nx.Graph(dod)  # use Graph constructor
```

## networkx.from_dict_of_lists

```python
>>> import networkx as nx
>>> dol = {0: [1]}  # single edge (0,1)
>>> G = nx.from_dict_of_lists(dol)
>>> G = nx.Graph(dol)  # use Graph constructor
```

## networkx.from_edgelist

```python
>>> import networkx as nx
>>> edgelist = [(0, 1)]  # single edge (0,1)
>>> G = nx.from_edgelist(edgelist)
>>> G = nx.Graph(edgelist)  # use Graph constructor
```

## networkx.to_dict_of_dicts

```python
>>> import networkx as nx
>>> G = nx.path_graph(3)
>>> nx.to_dict_of_dicts(G)
{0: {1: {}}, 1: {0: {}, 2: {}}, 2: {1: {}}}
>>> G = nx.Graph()
>>> G.add_edges_from(
...     [
...         (0, 1, {'weight': 1.0}),
...         (1, 2, {'weight': 2.0}),
...         (2, 0, {'weight': 1.0}),
...     ]
... )
>>> d = nx.to_dict_of_dicts(G)
>>> d[1][2]['weight']
2.0
>>> d = nx.to_dict_of_dicts(G, edge_data=1)
>>> d
{0: {1: 1, 2: 1}, 1: {0: 1, 2: 1}, 2: {1: 1, 0: 1}}
>>> d[1][2]
1
>>> G = nx.MultiGraph()
>>> G.add_edge(0, 1, key='a', weight=1.0)
'a'
>>> G.add_edge(0, 1, key='b', weight=5.0)
'b'
>>> d = nx.to_dict_of_dicts(G)
>>> d[0][1]['b']['weight']
5.0
>>> d = nx.to_dict_of_dicts(G, edge_data=10)
>>> d
{0: {1: 10}, 1: {0: 10}}
```

## networkx.to_networkx_graph

```python
>>> import networkx as nx
>>> d = {0: {1: {"weight": 1}}}  # dict-of-dicts single edge (0,1)
>>> G = nx.Graph(d)
>>> G = nx.from_dict_of_dicts(d)
```
