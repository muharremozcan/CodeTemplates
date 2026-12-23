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

# --- Voeg deze tests toe onderaan in hetzelfde testbestand ---


def test_bfs_distances_rejects_unknown_start_in_non_empty_graph():
    graph = GraphList()
    graph.add_vertex(1)
    graph.add_vertex(2)
    graph.add_edge(1, 2)

    with pytest.raises(ValueError):
        bfs_with_distances(graph, 9)


def test_bfs_distances_excludes_unreachable_vertices():
    graph = GraphList()
    for vertex in range(5):
        graph.add_vertex(vertex)
    # Component 1: 0 - 1 - 2, Component 2: 3 - 4
    for u, v in [(0, 1), (1, 2), (3, 4)]:
        graph.add_edge(u, v)

    tree, distances = bfs_with_distances(graph, 0)

    assert tree.root == 0
    assert set(tree.vertices()) == {0, 1, 2}
    assert distances == {0: 0, 1: 1, 2: 2}


def test_bfs_distances_handles_cycle_without_looping():
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    for u, v in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        graph.add_edge(u, v)

    tree, distances = bfs_with_distances(graph, 0)

    assert distances == {0: 0, 1: 1, 2: 2, 3: 1}
    assert set(tree.vertices()) == {0, 1, 2, 3}
    assert tree.parent_of(0) is None
    assert tree.parent_of(1) == 0
    assert tree.parent_of(3) == 0
    assert tree.parent_of(2) in {1, 3}


def test_bfs_distances_chooses_shorter_path():
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    # Lang pad: 0 - 1 - 2 - 3 (afstand 3), kort pad: 0 - 3 (afstand 1)
    for u, v in [(0, 1), (1, 2), (2, 3), (0, 3)]:
        graph.add_edge(u, v)

    tree, distances = bfs_with_distances(graph, 0)

    assert distances == {0: 0, 1: 1, 2: 2, 3: 1}
    assert tree.parent_of(3) == 0


def test_bfs_distances_on_linear_graph():
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    for u, v in [(0, 1), (1, 2), (2, 3)]:
        graph.add_edge(u, v)

    tree, distances = bfs_with_distances(graph, 0)

    assert distances == {0: 0, 1: 1, 2: 2, 3: 3}
    assert {v: tree.parent_of(v) for v in tree.vertices()} == {
        0: None,
        1: 0,
        2: 1,
        3: 2,
    }