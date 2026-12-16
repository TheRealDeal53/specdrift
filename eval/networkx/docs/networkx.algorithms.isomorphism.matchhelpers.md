# networkx.algorithms.isomorphism.matchhelpers

Docstring examples shipped in networkx 2.8.8.

## networkx.algorithms.isomorphism.categorical_edge_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.categorical_edge_match("size", 1)
>>> nm = iso.categorical_edge_match(["color", "size"], ["red", 2])
```

## networkx.algorithms.isomorphism.categorical_multiedge_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.categorical_multiedge_match("size", 1)
>>> nm = iso.categorical_multiedge_match(["color", "size"], ["red", 2])
```

## networkx.algorithms.isomorphism.categorical_node_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.categorical_node_match("size", 1)
>>> nm = iso.categorical_node_match(["color", "size"], ["red", 2])
```

## networkx.algorithms.isomorphism.generic_edge_match

```python
>>> import networkx as nx
>>> from operator import eq
>>> from math import isclose
>>> from networkx.algorithms.isomorphism import generic_edge_match
>>> nm = generic_edge_match("weight", 1.0, isclose)
>>> nm = generic_edge_match("color", "red", eq)
>>> nm = generic_edge_match(["weight", "color"], [1.0, "red"], [isclose, eq])
```

## networkx.algorithms.isomorphism.generic_multiedge_match

```python
>>> import networkx as nx
>>> from operator import eq
>>> from math import isclose
>>> from networkx.algorithms.isomorphism import generic_node_match
>>> nm = generic_node_match("weight", 1.0, isclose)
>>> nm = generic_node_match("color", "red", eq)
>>> nm = generic_node_match(["weight", "color"], [1.0, "red"], [isclose, eq])
```

## networkx.algorithms.isomorphism.generic_node_match

```python
>>> import networkx as nx
>>> from operator import eq
>>> from math import isclose
>>> from networkx.algorithms.isomorphism import generic_node_match
>>> nm = generic_node_match("weight", 1.0, isclose)
>>> nm = generic_node_match("color", "red", eq)
>>> nm = generic_node_match(["weight", "color"], [1.0, "red"], [isclose, eq])
```

## networkx.algorithms.isomorphism.numerical_edge_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.numerical_edge_match("weight", 1.0)
>>> nm = iso.numerical_edge_match(["weight", "linewidth"], [0.25, 0.5])
```

## networkx.algorithms.isomorphism.numerical_multiedge_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.numerical_multiedge_match("weight", 1.0)
>>> nm = iso.numerical_multiedge_match(["weight", "linewidth"], [0.25, 0.5])
```

## networkx.algorithms.isomorphism.numerical_node_match

```python
>>> import networkx as nx
>>> import networkx.algorithms.isomorphism as iso
>>> nm = iso.numerical_node_match("weight", 1.0)
>>> nm = iso.numerical_node_match(["weight", "linewidth"], [0.25, 0.5])
```
