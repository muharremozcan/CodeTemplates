import pytest

from collections import deque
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

# --- Extra tests voor dfs_spanning_tree en bfs_spanning_tree ---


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


def _make_graph(vertices: list[int], edges: list[tuple[int, int]]) -> GraphList:
    graph = GraphList()
    for vertex in vertices:
        graph.add_vertex(vertex)
    for u, v in edges:
        graph.add_edge(u, v)
    return graph


def _parents_map(tree) -> dict[int, int | None]:
    return {v: tree.parent_of(v) for v in tree.vertices()}


def _reference_dfs(graph: GraphList, start: int) -> dict[int, int | None]:
    parents: dict[int, int | None] = {start: None}
    stack = [(start, v) for v in graph.neighbours(start)]
    while stack:
        u, v = stack.pop()
        if v in parents:
            continue
        parents[v] = u
        for w in graph.neighbours(v):
            stack.append((v, w))
    return parents


def _reference_bfs(graph: GraphList, start: int) -> dict[int, int | None]:
    parents: dict[int, int | None] = {start: None}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph.neighbours(u):
            if v not in parents:
                parents[v] = u
                queue.append(v)
    return parents


def _depth_map(tree) -> dict[int, int]:
    parents = _parents_map(tree)
    depths: dict[int, int] = {}
    for vertex in parents:
        depth = 0
        current = vertex
        while current != tree.root:
            current = parents[current]
            depth += 1
        depths[vertex] = depth
    return depths


def _assert_valid_spanning_tree(graph: GraphList, start: int, tree) -> None:
    vertices = tree.vertices()
    assert len(vertices) == len(set(vertices))
    assert tree.root == start
    assert tree.parent_of(start) is None

    parents = _parents_map(tree)
    vertex_set = set(vertices)

    # Elke boomboog bestaat in de graaf en elke knoop bereikt de wortel zonder lussen
    for v in vertices:
        steps = 0
        current = v
        while current != start:
            parent = parents[current]
            assert parent in vertex_set
            assert current in graph.neighbours(parent)
            assert parent in graph.neighbours(current)
            current = parent
            steps += 1
            assert steps < len(vertices)

    # De boom beslaat de volledige bereikbare samenhangscomponent
    for v in vertices:
        assert set(graph.neighbours(v)).issubset(vertex_set)


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_negative_and_zero_non_root_labels(build_tree):
    graph = _make_graph([-5, -2, 0, 3, 7], [(-5, -2), (-2, 0), (0, 3), (-2, 7)])

    tree = build_tree(graph, -5)

    _assert_valid_spanning_tree(graph, -5, tree)
    assert set(tree.vertices()) == {-5, -2, 0, 3, 7}
    assert tree.parent_of(0) == -2
    assert tree.parent_of(-2) == -5
    assert tree.parent_of(3) == 0
    assert tree.parent_of(7) == -2


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
@pytest.mark.parametrize("unknown_start", [0, -1, 99])
def test_rejects_falsy_and_negative_unknown_start(build_tree, unknown_start):
    graph = _make_graph([1, 2], [(1, 2)])

    with pytest.raises(ValueError):
        build_tree(graph, unknown_start)


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_isolated_start_vertex_in_larger_graph(build_tree):
    graph = _make_graph([0, 1, 2, 8], [(0, 1), (1, 2)])

    tree = build_tree(graph, 8)

    _assert_valid_spanning_tree(graph, 8, tree)
    assert tree.vertices() == [8]


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_starts_in_secondary_component(build_tree):
    graph = _make_graph(
        [0, 1, 2, 3, 4, 5, 6],
        [(0, 1), (2, 3), (3, 4), (5, 6)],
    )

    tree = build_tree(graph, 3)

    _assert_valid_spanning_tree(graph, 3, tree)
    assert _parents_map(tree) == {3: None, 2: 3, 4: 3}


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_linear_graph_from_middle(build_tree):
    graph = _make_graph([0, 1, 2, 3, 4], [(0, 1), (1, 2), (2, 3), (3, 4)])

    tree = build_tree(graph, 2)

    _assert_valid_spanning_tree(graph, 2, tree)
    assert _parents_map(tree) == {2: None, 1: 2, 3: 2, 0: 1, 4: 3}


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_star_graph_from_center_and_leaf(build_tree):
    graph = _make_graph([0, 1, 2, 3, 4], [(0, 1), (0, 2), (0, 3), (0, 4)])

    center_tree = build_tree(graph, 0)
    _assert_valid_spanning_tree(graph, 0, center_tree)
    assert _parents_map(center_tree) == {0: None, 1: 0, 2: 0, 3: 0, 4: 0}

    leaf_tree = build_tree(graph, 3)
    _assert_valid_spanning_tree(graph, 3, leaf_tree)
    assert _parents_map(leaf_tree) == {3: None, 0: 3, 1: 0, 2: 0, 4: 0}


@pytest.mark.parametrize("n", [5, 6])
def test_even_and_odd_cycles(n):
    edges = [(i, (i + 1) % n) for i in range(n)]
    graph = _make_graph(list(range(n)), edges)

    dfs_tree = dfs_spanning_tree(graph, 0)
    bfs_tree = bfs_spanning_tree(graph, 0)

    _assert_valid_spanning_tree(graph, 0, dfs_tree)
    _assert_valid_spanning_tree(graph, 0, bfs_tree)
    assert _parents_map(dfs_tree) == _reference_dfs(graph, 0)
    assert _parents_map(bfs_tree) == _reference_bfs(graph, 0)


def test_dfs_respects_lifo_neighbours_order():
    # Tegenovergestelde volgorde van (0, 1) en (0, 2) keert het gekozen pad om
    graph = _make_graph([0, 1, 2, 3], [(0, 2), (0, 1), (1, 3), (1, 2)])
    last_neighbour = list(graph.neighbours(0))[-1]

    tree = dfs_spanning_tree(graph, 0)

    _assert_valid_spanning_tree(graph, 0, tree)
    assert tree.parent_of(last_neighbour) == 0
    assert _parents_map(tree) == _reference_dfs(graph, 0)


def test_bfs_respects_fifo_neighbours_order_on_tie():
    graph = _make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (3, 0)])
    first_neighbour = list(graph.neighbours(0))[0]

    tree = bfs_spanning_tree(graph, 0)

    _assert_valid_spanning_tree(graph, 0, tree)
    assert tree.parent_of(2) == first_neighbour
    assert _parents_map(tree) == _reference_bfs(graph, 0)


def test_dfs_and_bfs_differ_on_branching_and_shortcut_graphs():
    shortcut_graph = _make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)])
    bfs_shortcut = bfs_spanning_tree(shortcut_graph, 0)
    dfs_shortcut = dfs_spanning_tree(shortcut_graph, 0)

    assert bfs_shortcut.parent_of(3) == 0
    assert _parents_map(dfs_shortcut) == _reference_dfs(shortcut_graph, 0)

    branch_graph = _make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (2, 3), (2, 1)])
    bfs_branch = bfs_spanning_tree(branch_graph, 0)
    dfs_branch = dfs_spanning_tree(branch_graph, 0)

    assert _parents_map(bfs_branch) == {0: None, 1: 0, 2: 0, 3: 2}
    assert _parents_map(dfs_branch) == {0: None, 1: 2, 2: 0, 3: 2}


def test_complete_graph_k5():
    edges = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    graph = _make_graph(list(range(5)), edges)

    dfs_tree = dfs_spanning_tree(graph, 0)
    bfs_tree = bfs_spanning_tree(graph, 0)

    _assert_valid_spanning_tree(graph, 0, dfs_tree)
    _assert_valid_spanning_tree(graph, 0, bfs_tree)
    assert set(dfs_tree.vertices()) == {0, 1, 2, 3, 4}
    assert _parents_map(dfs_tree) == _reference_dfs(graph, 0)
    assert _parents_map(bfs_tree) == {0: None, 1: 0, 2: 0, 3: 0, 4: 0}


@pytest.mark.parametrize("start", [0, 4])
def test_grid_3x3_spanning_trees(start):
    edges = [
        (0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8),
        (0, 3), (1, 4), (2, 5), (3, 6), (4, 7), (5, 8),
    ]
    graph = _make_graph(list(range(9)), edges)

    dfs_tree = dfs_spanning_tree(graph, start)
    bfs_tree = bfs_spanning_tree(graph, start)

    _assert_valid_spanning_tree(graph, start, dfs_tree)
    _assert_valid_spanning_tree(graph, start, bfs_tree)
    assert _parents_map(dfs_tree) == _reference_dfs(graph, start)
    assert _parents_map(bfs_tree) == _reference_bfs(graph, start)

    # In een BFS-spanningsboom verschillen buren hoogstens 1 niveau in diepte
    depths = _depth_map(bfs_tree)
    for v in graph.vertices():
        for neighbour in graph.neighbours(v):
            assert abs(depths[v] - depths[neighbour]) <= 1


def test_all_starts_in_example_graph_satisfy_invariants(example_graph):
    for start in example_graph.vertices():
        dfs_tree = dfs_spanning_tree(example_graph, start)
        bfs_tree = bfs_spanning_tree(example_graph, start)

        _assert_valid_spanning_tree(example_graph, start, dfs_tree)
        _assert_valid_spanning_tree(example_graph, start, bfs_tree)
        assert _parents_map(dfs_tree) == _reference_dfs(example_graph, start)
        assert _parents_map(bfs_tree) == _reference_bfs(example_graph, start)


def test_graph_is_not_mutated_and_calls_return_fresh_trees(example_graph):
    original_vertices = list(example_graph.vertices())
    original_adj = {v: list(example_graph.neighbours(v)) for v in original_vertices}

    dfs_tree_1 = dfs_spanning_tree(example_graph, 0)
    dfs_tree_2 = dfs_spanning_tree(example_graph, 0)
    bfs_tree_1 = bfs_spanning_tree(example_graph, 0)
    bfs_tree_2 = bfs_spanning_tree(example_graph, 0)

    dfs_leaf = dfs_tree_1.leaves()[0]
    dfs_tree_1.remove_leaf(dfs_leaf)
    bfs_leaf = bfs_tree_1.leaves()[0]
    bfs_tree_1.remove_leaf(bfs_leaf)

    assert dfs_leaf in dfs_tree_2.vertices()
    assert bfs_leaf in bfs_tree_2.vertices()
    assert list(example_graph.vertices()) == original_vertices
    assert {v: list(example_graph.neighbours(v)) for v in example_graph.vertices()} == original_adj