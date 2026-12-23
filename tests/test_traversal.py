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

# --- Voeg deze tests toe onderaan in test_traversal.py ---


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_on_empty_graph_raises(build_tree):
    graph = GraphList()
    with pytest.raises(ValueError):
        build_tree(graph, 0)


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_only_includes_reachable_component(build_tree):
    graph = GraphList()
    for vertex in range(5):
        graph.add_vertex(vertex)
    # Component 1: 0 - 1 - 2, Component 2: 3 - 4
    for u, v in [(0, 1), (1, 2), (3, 4)]:
        graph.add_edge(u, v)

    tree = build_tree(graph, 0)
    assert tree.root == 0
    assert set(tree.vertices()) == {0, 1, 2}
    assert {v: tree.parent_of(v) for v in tree.vertices()} == {
        0: None,
        1: 0,
        2: 1,
    }


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_handles_cycle_without_looping(build_tree):
    graph = GraphList()
    for vertex in range(3):
        graph.add_vertex(vertex)
    for u, v in [(0, 1), (1, 2), (2, 0)]:
        graph.add_edge(u, v)

    tree = build_tree(graph, 0)
    assert tree.root == 0
    assert set(tree.vertices()) == {0, 1, 2}
    assert tree.parent_of(0) is None
    # Elke andere knoop heeft precies één geldige ouder binnen de boom
    assert tree.parent_of(1) in {0, 2}
    assert tree.parent_of(2) in {0, 1}


def test_bfs_prefers_shortest_path_in_edges():
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    # Lang pad: 0 - 1 - 2 - 3, kort pad: 0 - 3
    for u, v in [(0, 1), (1, 2), (2, 3), (0, 3)]:
        graph.add_edge(u, v)

    tree = bfs_spanning_tree(graph, 0)
    assert tree.parent_of(3) == 0


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_spanning_tree_on_linear_graph(build_tree):
    graph = GraphList()
    for vertex in range(4):
        graph.add_vertex(vertex)
    for u, v in [(0, 1), (1, 2), (2, 3)]:
        graph.add_edge(u, v)

    tree = build_tree(graph, 0)
    assert {v: tree.parent_of(v) for v in tree.vertices()} == {
        0: None,
        1: 0,
        2: 1,
        3: 2,
    }