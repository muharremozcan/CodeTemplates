from dataclasses import FrozenInstanceError
from types import SimpleNamespace

import pytest

import analyse
from analyse import Analyse, analyse_network, main, path_from_root, same_tree
from gegevens import laad_kentucky, laad_voorbeeld
from grafen import GraphList
from prufer import decode_prufer, encode_prufer
from traversal import bfs_spanning_tree, bfs_with_distances, dfs_spanning_tree
from Tree import Tree

@pytest.mark.parametrize(
    "target, expected", [(10, [10]), (20, [10, 20]), (40, [10, 20, 30, 40])]
)
def test_path_from_root(target, expected):
    tree = Tree(10)
    tree.add_child(10, 20)
    tree.add_child(20, 30)
    tree.add_child(30, 40)

    assert path_from_root(tree, target) == expected


def test_path_from_root_rejects_an_unknown_target():
    with pytest.raises(ValueError):
        path_from_root(Tree(0), 9)


def test_analyse_finds_largest_detour_in_example():
    assert analyse_network(laad_voorbeeld()) == Analyse(
        longer_count=2,
        dfs_path=[0, 2, 4, 3, 1],
        bfs_path=[0, 1],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )


@pytest.mark.parametrize("build_tree", [bfs_spanning_tree, dfs_spanning_tree])
def test_kentucky_spanning_tree_covers_the_network(build_tree):
    network = laad_kentucky()
    graph = network.graaf
    assert len(graph.vertices()) == 754
    assert graph.edge_count() == 895
    assert network.namen[network.start] == "Rolla"

    tree = build_tree(graph, network.start)
    assert tree.root == network.start
    assert set(tree.vertices()) == set(graph.vertices())
    assert tree.parent_of(tree.root) is None
    for vertex in tree.vertices():
        if vertex != tree.root:
            parent = tree.parent_of(vertex)
            assert parent is not None and graph.is_edge(parent, vertex)

# --- Extra tests voor Analyse, path_from_root, same_tree, analyse_network en main ---


def _make_network(
    vertices: list[int],
    edges: list[tuple[int, int]],
    start: int = 0,
    namen: dict[int, str] | None = None,
):
    graph = GraphList()
    for vertex in vertices:
        graph.add_vertex(vertex)
    for u, v in edges:
        graph.add_edge(u, v)
    labels = namen if namen is not None else {v: f"Knoop{v}" for v in vertices}
    return SimpleNamespace(graaf=graph, start=start, namen=labels)


def _build_tree(root: int, edges: list[tuple[int, int]]) -> Tree:
    tree = Tree(root)
    for parent, child in edges:
        tree.add_child(parent, child)
    return tree


# --- Tests voor Analyse dataclass ---


def test_analyse_dataclass_is_frozen_and_compares_by_value():
    a1 = Analyse(
        longer_count=2,
        dfs_path=[0, 2, 1],
        bfs_path=[0, 1],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )
    a2 = Analyse(
        longer_count=2,
        dfs_path=[0, 2, 1],
        bfs_path=[0, 1],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )
    a3 = Analyse(
        longer_count=1,
        dfs_path=[0, 2, 1],
        bfs_path=[0, 1],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )

    assert a1 == a2
    assert a1 != a3

    with pytest.raises(FrozenInstanceError):
        a1.longer_count = 0


# --- Extra tests voor path_from_root ---


def test_path_from_root_with_negative_and_zero_non_root_labels():
    tree = _build_tree(-10, [(-10, 0), (0, -5), (0, 7)])

    assert path_from_root(tree, -10) == [-10]
    assert path_from_root(tree, 0) == [-10, 0]
    assert path_from_root(tree, -5) == [-10, 0, -5]
    assert path_from_root(tree, 7) == [-10, 0, 7]


def test_path_from_root_ignores_other_branches_and_returns_fresh_list():
    tree = _build_tree(0, [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)])

    path_a = path_from_root(tree, 4)
    path_a.append(999)
    path_b = path_from_root(tree, 4)

    assert path_b == [0, 1, 4]
    assert path_from_root(tree, 5) == [0, 2, 5]
    assert sorted(tree.vertices()) == [0, 1, 2, 3, 4, 5]


@pytest.mark.parametrize("target", [0, -1, 99])
def test_path_from_root_rejects_falsy_and_negative_missing_target(target):
    tree = _build_tree(1, [(1, 2)])

    with pytest.raises(ValueError):
        path_from_root(tree, target)


# --- Tests voor same_tree ---


def test_same_tree_identical_single_node_and_insertion_order_independent():
    assert same_tree(Tree(0), Tree(0)) is True
    assert same_tree(Tree(-3), Tree(-3)) is True

    t1 = _build_tree(0, [(0, 1), (0, 2), (1, 3), (2, 4)])
    t2 = _build_tree(0, [(0, 2), (2, 4), (0, 1), (1, 3)])

    assert same_tree(t1, t2) is True
    assert same_tree(t2, t1) is True


def test_same_tree_detects_different_roots_and_vertex_sets():
    assert same_tree(Tree(0), Tree(1)) is False

    small = _build_tree(0, [(0, 1)])
    large = _build_tree(0, [(0, 1), (1, 2)])
    assert same_tree(small, large) is False
    assert same_tree(large, small) is False

    other = _build_tree(0, [(0, 2)])
    assert same_tree(small, other) is False


def test_same_tree_detects_same_vertices_with_different_parents_or_root():
    t1 = _build_tree(0, [(0, 1), (0, 2)])
    t2 = _build_tree(0, [(0, 1), (1, 2)])
    assert same_tree(t1, t2) is False

    # Zelfde knopen en ongerichte bogen, maar andere wortel
    t3 = _build_tree(1, [(1, 0), (0, 2)])
    assert same_tree(t1, t3) is False


def test_same_tree_with_negative_and_zero_non_root_labels():
    t1 = _build_tree(-5, [(-5, 0), (0, 3)])
    t2 = _build_tree(-5, [(-5, 0), (0, 3)])
    t3 = _build_tree(-5, [(-5, 3), (3, 0)])

    assert same_tree(t1, t2) is True
    assert same_tree(t1, t3) is False


# --- Extra tests voor analyse_network ---


@pytest.mark.parametrize(
    "target, expected_dfs_path, expected_bfs_path",
    [
        (0, [0], [0]),
        (1, [0, 2, 4, 3, 1], [0, 1]),
        (2, [0, 2], [0, 2]),
        (3, [0, 2, 4, 3], [0, 1, 3]),
        (4, [0, 2, 4], [0, 2, 4]),
        (5, [0, 2, 5], [0, 2, 5]),
    ],
)
def test_analyse_example_with_explicit_targets(
    target, expected_dfs_path, expected_bfs_path
):
    result = analyse_network(laad_voorbeeld(), target=target)

    assert result == Analyse(
        longer_count=2,
        dfs_path=expected_dfs_path,
        bfs_path=expected_bfs_path,
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )


def test_analyse_rejects_unknown_target():
    with pytest.raises(ValueError):
        analyse_network(laad_voorbeeld(), target=99)


def test_analyse_minimal_two_vertex_graph():
    network = _make_network([0, 1], [(0, 1)], start=0)

    assert analyse_network(network) == Analyse(
        longer_count=0,
        dfs_path=[0],
        bfs_path=[0],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )


def test_analyse_on_tree_graph_has_no_detours():
    network = _make_network([0, 1, 2, 3, 4], [(0, 1), (0, 2), (2, 3), (2, 4)], start=0)

    assert analyse_network(network) == Analyse(
        longer_count=0,
        dfs_path=[0],
        bfs_path=[0],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )
    assert analyse_network(network, target=4) == Analyse(
        longer_count=0,
        dfs_path=[0, 2, 4],
        bfs_path=[0, 2, 4],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )


def test_analyse_tie_breaks_largest_detour_by_smallest_vertex_id():
    # Twee symmetrische lussen aan wortel 0, knopen omgekeerd toegevoegd:
    #   DFS: 0 -> 4 -> 3 -> 1  (verschil voor 1: 3 - 1 = 2; voor 3: 2 - 2 = 0)
    #   DFS: 0 -> 6 -> 5 -> 2  (verschil voor 2: 3 - 1 = 2; voor 5: 2 - 2 = 0)
    # Bij gelijkstand (2 vs 2) moet knoop 1 (kleinste ID) gekozen worden.
    network = _make_network(
        [6, 5, 4, 3, 2, 1, 0],
        [
            (0, 1), (1, 3), (3, 4), (4, 0),
            (0, 2), (2, 5), (5, 6), (6, 0),
        ],
        start=0,
    )

    result = analyse_network(network)

    assert result.longer_count == 2
    assert result.bfs_path == [0, 1]
    assert result.dfs_path == [0, 4, 3, 1]
    assert result.dfs_prufer_ok is True
    assert result.bfs_prufer_ok is True


def test_analyse_cycle_c5_all_detour_counts_and_prufer():
    network = _make_network(
        [0, 1, 2, 3, 4],
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)],
        start=0,
    )

    # DFS vanaf 0: 0 -> 4 -> 3 -> 2 -> 1
    # BFS-afstanden: {0: 0, 1: 1, 4: 1, 2: 2, 3: 2}
    # Verschillen:   {0: 0, 4: 0, 3: 0, 2: 1, 1: 3}
    assert analyse_network(network) == Analyse(
        longer_count=2,
        dfs_path=[0, 4, 3, 2, 1],
        bfs_path=[0, 1],
        dfs_prufer_ok=True,
        bfs_prufer_ok=True,
    )


def test_analyse_nonzero_start_reports_prufer_false():
    # decode_prufer bouwt altijd vanaf wortel 0, dus same_tree geeft False bij start != 0
    network = _make_network([0, 1, 2], [(0, 1), (1, 2)], start=1)

    result = analyse_network(network)

    assert result.longer_count == 0
    assert result.dfs_prufer_ok is False
    assert result.bfs_prufer_ok is False


def test_analyse_does_not_mutate_graph_and_returns_fresh_paths():
    network = laad_voorbeeld()
    original_vertices = list(network.graaf.vertices())
    original_adj = {v: list(network.graaf.neighbours(v)) for v in original_vertices}

    result1 = analyse_network(network)
    result1.dfs_path.append(99)
    result1.bfs_path.clear()

    result2 = analyse_network(network)

    assert result2.dfs_path == [0, 2, 4, 3, 1]
    assert result2.bfs_path == [0, 1]
    assert list(network.graaf.vertices()) == original_vertices
    assert {v: list(network.graaf.neighbours(v)) for v in network.graaf.vertices()} == original_adj


def test_analyse_kentucky_consistency_and_invariants():
    network = laad_kentucky()
    graph = network.graaf

    dfs_tree = dfs_spanning_tree(graph, network.start)
    bfs_tree, distances = bfs_with_distances(graph, network.start)
    result = analyse_network(network)

    expected_longer = 0
    best_target = None
    best_diff = -1
    for vertex in sorted(graph.vertices()):
        diff = (len(path_from_root(dfs_tree, vertex)) - 1) - distances[vertex]
        if diff > 0:
            expected_longer += 1
        if diff > best_diff:
            best_diff = diff
            best_target = vertex

    assert result.longer_count == expected_longer
    assert 0 <= result.longer_count < len(graph.vertices())
    assert result.dfs_path == path_from_root(dfs_tree, best_target)
    assert result.bfs_path == path_from_root(bfs_tree, best_target)
    assert result.dfs_path[0] == network.start
    assert result.bfs_path[0] == network.start
    assert result.dfs_path[-1] == result.bfs_path[-1] == best_target
    assert len(result.bfs_path) - 1 == distances[best_target]
    assert len(result.bfs_path) <= len(result.dfs_path)

    for path in (result.dfs_path, result.bfs_path):
        assert len(path) == len(set(path))
        for u, v in zip(path, path[1:]):
            assert graph.is_edge(u, v)

    assert result.dfs_prufer_ok == same_tree(
        dfs_tree, decode_prufer(encode_prufer(dfs_tree))
    )
    assert result.bfs_prufer_ok == same_tree(
        bfs_tree, decode_prufer(encode_prufer(bfs_tree))
    )
    if network.start == 0 and set(graph.vertices()) == set(range(len(graph.vertices()))):
        assert result.dfs_prufer_ok is True
        assert result.bfs_prufer_ok is True


# --- Tests voor main() CLI ---


def test_main_prints_summary_for_default_and_explicit_target(monkeypatch, capsys):
    example = laad_voorbeeld()
    names = example.namen
    monkeypatch.setattr(analyse, "laad_kentucky", lambda: example)

    monkeypatch.setattr("sys.argv", ["analyse.py"])
    main()
    out_default = capsys.readouterr().out
    expected_neighbours = ", ".join(
        f"{names[v]} ({v})" for v in example.graaf.neighbours(1)
    )
    assert f"Langere DFS-paden vanaf {names[0]} (0): 2/{len(names)}" in out_default
    assert f"Doellocatie: {names[1]} (1)" in out_default
    assert f"Buren van {names[1]} (1): {expected_neighbours}" in out_default
    assert "Prüfer-controle DFS: zelfde boom" in out_default
    assert "Prüfer-controle BFS: zelfde boom" in out_default
    assert "BFS-pad (1 bogen)" in out_default
    assert "DFS-pad (4 bogen)" in out_default

    monkeypatch.setattr("sys.argv", ["analyse.py", "3"])
    main()
    out_target = capsys.readouterr().out
    assert f"Doellocatie: {names[3]} (3)" in out_target
    assert "BFS-pad (2 bogen)" in out_target
    assert "DFS-pad (3 bogen)" in out_target


def test_main_prints_andere_boom_when_prufer_fails(monkeypatch, capsys):
    network = _make_network([0, 1, 2], [(0, 1), (1, 2)], start=1)
    monkeypatch.setattr(analyse, "laad_kentucky", lambda: network)
    monkeypatch.setattr("sys.argv", ["analyse.py"])

    main()
    out = capsys.readouterr().out

    assert "Prüfer-controle DFS: andere boom" in out
    assert "Prüfer-controle BFS: andere boom" in out


def test_main_rejects_unknown_target_id(monkeypatch, capsys):
    monkeypatch.setattr(analyse, "laad_kentucky", laad_voorbeeld)
    monkeypatch.setattr("sys.argv", ["analyse.py", "999"])

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code != 0
    assert "Onbekend knoop-ID 999." in capsys.readouterr().err
