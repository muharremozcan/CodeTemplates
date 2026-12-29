import pytest

from collections import deque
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


# --- Extra tests voor bfs_with_distances ---


def _make_graph(vertices: list[int], edges: list[tuple[int, int]]) -> GraphList:
    graph = GraphList()
    for vertex in vertices:
        graph.add_vertex(vertex)
    for u, v in edges:
        graph.add_edge(u, v)
    return graph


def _parents_map(tree) -> dict[int, int | None]:
    return {v: tree.parent_of(v) for v in tree.vertices()}


def _reference_bfs(
    graph: GraphList, start: int
) -> tuple[dict[int, int | None], dict[int, int]]:
    parents: dict[int, int | None] = {start: None}
    distances: dict[int, int] = {start: 0}
    queue = deque([start])

    while queue:
        u = queue.popleft()
        for v in graph.neighbours(u):
            if v not in distances:
                parents[v] = u
                distances[v] = distances[u] + 1
                queue.append(v)

    return parents, distances


def _assert_bfs_invariants(
    graph: GraphList, start: int, tree, distances: dict[int, int]
) -> None:
    vertices = tree.vertices()
    assert len(vertices) == len(set(vertices))
    assert tree.root == start
    assert tree.parent_of(start) is None
    assert set(distances.keys()) == set(vertices)
    assert distances[start] == 0

    parents = _parents_map(tree)
    vertex_set = set(vertices)

    # Elke boomboog bestaat in de graaf en padlengte naar wortel equals afstand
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
        assert steps == distances[v]

    # Volledige samenhangscomponent gedekt en buren verschillen hoogstens 1 laag
    for v in vertices:
        for neighbour in graph.neighbours(v):
            assert neighbour in distances
            assert abs(distances[neighbour] - distances[v]) <= 1


def test_bfs_distances_non_root_zero_and_negative_labels():
    graph = _make_graph([-5, -2, 0, 3, 7], [(-5, -2), (-2, 0), (0, 3), (-2, 7)])

    tree, distances = bfs_with_distances(graph, -5)

    _assert_bfs_invariants(graph, -5, tree, distances)
    assert distances == {-5: 0, -2: 1, 0: 2, 7: 2, 3: 3}
    assert _parents_map(tree) == {-5: None, -2: -5, 0: -2, 7: -2, 3: 0}


@pytest.mark.parametrize("unknown_start", [0, -1, 99])
def test_bfs_distances_rejects_falsy_and_negative_unknown_start(unknown_start):
    graph = _make_graph([1, 2], [(1, 2)])

    with pytest.raises(ValueError):
        bfs_with_distances(graph, unknown_start)


def test_bfs_distances_isolated_start_in_non_empty_graph():
    graph = _make_graph([0, 1, 2, 8], [(0, 1), (1, 2)])

    tree, distances = bfs_with_distances(graph, 8)

    _assert_bfs_invariants(graph, 8, tree, distances)
    assert tree.vertices() == [8]
    assert distances == {8: 0}


def test_bfs_distances_starts_in_secondary_component():
    graph = _make_graph(
        [0, 1, 2, 3, 4, 5, 6],
        [(0, 1), (2, 3), (3, 4), (5, 6)],
    )

    tree, distances = bfs_with_distances(graph, 3)

    _assert_bfs_invariants(graph, 3, tree, distances)
    assert distances == {3: 0, 2: 1, 4: 1}
    assert _parents_map(tree) == {3: None, 2: 3, 4: 3}


def test_bfs_distances_linear_graph_from_middle():
    graph = _make_graph([0, 1, 2, 3, 4], [(0, 1), (1, 2), (2, 3), (3, 4)])

    tree, distances = bfs_with_distances(graph, 2)

    _assert_bfs_invariants(graph, 2, tree, distances)
    assert distances == {2: 0, 1: 1, 3: 1, 0: 2, 4: 2}
    assert _parents_map(tree) == {2: None, 1: 2, 3: 2, 0: 1, 4: 3}


def test_bfs_distances_star_graph_from_center_and_leaf():
    graph = _make_graph([0, 1, 2, 3, 4], [(0, 1), (0, 2), (0, 3), (0, 4)])

    center_tree, center_dist = bfs_with_distances(graph, 0)
    _assert_bfs_invariants(graph, 0, center_tree, center_dist)
    assert center_dist == {0: 0, 1: 1, 2: 1, 3: 1, 4: 1}
    assert _parents_map(center_tree) == {0: None, 1: 0, 2: 0, 3: 0, 4: 0}

    leaf_tree, leaf_dist = bfs_with_distances(graph, 3)
    _assert_bfs_invariants(graph, 3, leaf_tree, leaf_dist)
    assert leaf_dist == {3: 0, 0: 1, 1: 2, 2: 2, 4: 2}
    assert _parents_map(leaf_tree) == {3: None, 0: 3, 1: 0, 2: 0, 4: 0}


def test_bfs_distances_odd_cycle_with_same_layer_cross_edge():
    graph = _make_graph([0, 1, 2, 3, 4], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])

    tree, distances = bfs_with_distances(graph, 0)

    _assert_bfs_invariants(graph, 0, tree, distances)
    assert distances == {0: 0, 1: 1, 4: 1, 2: 2, 3: 2}
    assert _parents_map(tree) == {0: None, 1: 0, 4: 0, 2: 1, 3: 4}


def test_bfs_distances_shortcut_at_non_root_depth():
    graph = _make_graph(
        [0, 1, 2, 3, 4, 5],
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 4)],
    )

    tree, distances = bfs_with_distances(graph, 0)
    ref_parents, _ = _reference_bfs(graph, 0)

    _assert_bfs_invariants(graph, 0, tree, distances)
    assert distances == {0: 0, 1: 1, 2: 2, 4: 2, 3: 3, 5: 3}
    assert tree.parent_of(1) == 0
    assert tree.parent_of(2) == 1
    assert tree.parent_of(4) == 1
    assert tree.parent_of(5) == 4
    assert tree.parent_of(3) == ref_parents[3]


def test_bfs_distances_tie_breaking_follows_neighbours_order():
    # Omgekeerde invoervolgorde t.o.v. de eerste test in dit bestand
    diamond = _make_graph(
        [10, 20, 30, 40, 50],
        [(10, 20), (10, 30), (20, 40), (30, 40), (40, 50)],
    )
    first_neighbour = list(diamond.neighbours(10))[0]
    d_tree, d_dist = bfs_with_distances(diamond, 10)

    _assert_bfs_invariants(diamond, 10, d_tree, d_dist)
    assert d_dist == {10: 0, 20: 1, 30: 1, 40: 2, 50: 3}
    assert d_tree.parent_of(40) == first_neighbour

    # Gelijke kortste paden over meerdere dieptes heen
    multi = _make_graph(
        [0, 1, 2, 3, 4, 5, 6],
        [(0, 5), (0, 2), (5, 3), (2, 3), (5, 6), (2, 1), (6, 4), (1, 4)],
    )
    ref_parents, ref_dist = _reference_bfs(multi, 0)
    m_tree, m_dist = bfs_with_distances(multi, 0)

    _assert_bfs_invariants(multi, 0, m_tree, m_dist)
    assert m_dist == {0: 0, 5: 1, 2: 1, 3: 2, 6: 2, 1: 2, 4: 3}
    assert m_dist == ref_dist
    assert _parents_map(m_tree) == ref_parents


def test_bfs_distances_barbell_graph_across_bridge():
    # Twee driehoeken verbonden via een brug 2 - 3
    graph = _make_graph(
        [0, 1, 2, 3, 4, 5],
        [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)],
    )

    tree, distances = bfs_with_distances(graph, 0)
    ref_parents, ref_dist = _reference_bfs(graph, 0)

    _assert_bfs_invariants(graph, 0, tree, distances)
    assert distances == {0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 3}
    assert distances == ref_dist
    assert _parents_map(tree) == ref_parents


def test_bfs_distances_complete_graph_k5():
    edges = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    graph = _make_graph(list(range(5)), edges)

    tree, distances = bfs_with_distances(graph, 0)

    _assert_bfs_invariants(graph, 0, tree, distances)
    assert distances == {0: 0, 1: 1, 2: 1, 3: 1, 4: 1}
    assert _parents_map(tree) == {0: None, 1: 0, 2: 0, 3: 0, 4: 0}


@pytest.mark.parametrize(
    "start, expected_distances",
    [
        (0, {0: 0, 1: 1, 3: 1, 2: 2, 4: 2, 6: 2, 5: 3, 7: 3, 8: 4}),
        (4, {4: 0, 1: 1, 3: 1, 5: 1, 7: 1, 0: 2, 2: 2, 6: 2, 8: 2}),
    ],
)
def test_bfs_distances_grid_3x3(start, expected_distances):
    edges = [
        (0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8),
        (0, 3), (1, 4), (2, 5), (3, 6), (4, 7), (5, 8),
    ]
    graph = _make_graph(list(range(9)), edges)

    tree, distances = bfs_with_distances(graph, start)
    ref_parents, _ = _reference_bfs(graph, start)

    _assert_bfs_invariants(graph, start, tree, distances)
    assert distances == expected_distances
    assert _parents_map(tree) == ref_parents


def test_bfs_distances_input_not_mutated_and_returns_fresh_objects():
    graph = _make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (1, 3)])
    original_vertices = list(graph.vertices())
    original_adj = {v: list(graph.neighbours(v)) for v in original_vertices}

    tree_1, dist_1 = bfs_with_distances(graph, 0)
    tree_2, dist_2 = bfs_with_distances(graph, 0)

    leaf = tree_1.leaves()[0]
    tree_1.remove_leaf(leaf)
    dist_1[0] = 999
    dist_1[99] = 1

    assert leaf in tree_2.vertices()
    assert dist_2[0] == 0
    assert 99 not in dist_2
    assert list(graph.vertices()) == original_vertices
    assert {v: list(graph.neighbours(v)) for v in graph.vertices()} == original_adj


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