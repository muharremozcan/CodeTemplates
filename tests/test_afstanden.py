import pytest

from grafen import GraphList
from traversal import bfs_with_distances


def test_bfs_distances_when_two_paths_are_equally_short():
    graph = GraphList()
    for vertex in (10, 20, 30, 40, 50):
        graph.add_vertex(vertex)
    for u, v in [(10, 30), (10, 20), (20, 40), (30, 40), (40, 50)]:
        graph.add_edge(u, v)

    tree, distances = bfs_with_distances(graph, 10)

    assert distances == {10: 0, 20: 1, 30: 1, 40: 2, 50: 3}
    assert tree.root == 10
    assert {v: tree.parent_of(v) for v in tree.vertices()} == {
        10: None, 20: 10, 30: 10, 40: 30, 50: 40,
    }


def test_bfs_distances_for_one_vertex():
    graph = GraphList()
    graph.add_vertex(8)

    tree, distances = bfs_with_distances(graph, 8)

    assert tree.vertices() == [8]
    assert distances == {8: 0}


def test_bfs_distances_reject_unknown_start():
    with pytest.raises(ValueError):
        bfs_with_distances(GraphList(), 8)
