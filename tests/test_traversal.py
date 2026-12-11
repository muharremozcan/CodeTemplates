import pytest

from gegevens import laad_voorbeeld
from grafen import GraphList
from traversal import bfs_spanning_tree, dfs_spanning_tree


@pytest.fixture
def example_graph():
    return laad_voorbeeld().graaf


@pytest.mark.parametrize(
    "start, parents",
    [
        (0, {0: None, 1: 3, 2: 0, 3: 4, 4: 2, 5: 2}),
        (4, {0: 1, 1: 3, 2: 0, 3: 4, 4: None, 5: 2}),
    ],
)
def test_dfs_example_tree(example_graph, start, parents):
    tree = dfs_spanning_tree(example_graph, start)
    assert tree.root == start
    assert {v: tree.parent_of(v) for v in tree.vertices()} == parents


def test_dfs_assigns_parent_when_taking_the_edge_from_the_stack():
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    for u, v in [(0, 1), (0, 2), (2, 3), (2, 1)]:
        graph.add_edge(u, v)

    tree = dfs_spanning_tree(graph, 0)
    assert {v: tree.parent_of(v) for v in tree.vertices()} == {
        0: None, 1: 2, 2: 0, 3: 2,
    }


@pytest.mark.parametrize(
    "start, parents",
    [
        (0, {0: None, 1: 0, 2: 0, 3: 1, 4: 2, 5: 2}),
        (4, {0: 2, 1: 3, 2: 4, 3: 4, 4: None, 5: 2}),
    ],
)
def test_bfs_example_tree(example_graph, start, parents):
    tree = bfs_spanning_tree(example_graph, start)
    assert tree.root == start
    assert {v: tree.parent_of(v) for v in tree.vertices()} == parents


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_of_one_vertex(build_tree):
    graph = GraphList()
    graph.add_vertex(8)
    tree = build_tree(graph, 8)
    assert tree.root == 8
    assert tree.vertices() == [8]
    assert tree.parent_of(8) is None


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_rejects_an_unknown_start(example_graph, build_tree):
    with pytest.raises(ValueError):
        build_tree(example_graph, 9)
