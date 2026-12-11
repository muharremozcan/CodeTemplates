"""Template voor DFS- en BFS-spanningsbomen en BFS-afstanden."""

from grafen import GraphList
from Tree import Tree


def dfs_spanning_tree(graph: GraphList, start: int) -> Tree:
    """Bouw met een stack een spanningsboom van de samenhangende graaf.

    De startknoop wordt de wortel. Een onbekende start geeft ValueError.
    """
    raise NotImplementedError


def bfs_spanning_tree(graph: GraphList, start: int) -> Tree:
    """Bouw met een wachtrij een spanningsboom van de samenhangende graaf.

    De startknoop wordt de wortel. Een onbekende start geeft ValueError.
    """
    raise NotImplementedError


def bfs_with_distances(graph: GraphList, start: int) -> tuple[Tree, dict[int, int]]:
    """Geef de BFS-spanningsboom en de kortste afstand tot elke knoop.

    Gebruik de volgorde van neighbours() en tel afstanden in bogen.
    De startknoop ligt op afstand 0. Een onbekende start geeft ValueError.
    """
    raise NotImplementedError
