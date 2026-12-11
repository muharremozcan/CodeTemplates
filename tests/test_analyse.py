import pytest

from analyse import Analyse, analyse_network, path_from_root
from gegevens import laad_kentucky, laad_voorbeeld
from traversal import bfs_spanning_tree, dfs_spanning_tree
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
