import pytest

from Tree import Tree


def test_constructor_stores_root():
    tree = Tree(4)
    assert tree.root == 4


def test_new_tree_contains_only_the_root():
    tree = Tree(4)
    assert tree.vertices() == [4]
    assert tree.parent_of(4) is None


def test_example_tree():
    tree = Tree(0)
    parents = {1: 0, 2: 0, 3: 1, 4: 2, 5: 2}
    for child, parent in parents.items():
        tree.add_child(parent, child)

    assert sorted(tree.vertices()) == [0, 1, 2, 3, 4, 5]
    assert {child: tree.parent_of(child) for child in parents} == parents


def test_vertices_returns_a_new_list():
    tree = Tree(0)
    tree.add_child(0, 1)

    tree.vertices().clear()

    assert sorted(tree.vertices()) == [0, 1]


@pytest.mark.parametrize("parent, child", [(9, 2), (1, 0), (0, 1)])
def test_add_child_rejects_invalid_input(parent, child):
    tree = Tree(0)
    tree.add_child(0, 1)

    with pytest.raises(ValueError):
        tree.add_child(parent, child)

    assert sorted(tree.vertices()) == [0, 1]
    assert tree.parent_of(0) is None
    assert tree.parent_of(1) == 0


def test_parent_of_rejects_an_unknown_vertex():
    tree = Tree(0)
    with pytest.raises(ValueError):
        tree.parent_of(9)


def test_removing_a_leaf_updates_leaves():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.add_child(1, 2)

    assert tree.leaves() == [2]
    tree.remove_leaf(2)
    assert tree.leaves() == [1]
    assert sorted(tree.vertices()) == [0, 1]
    tree.remove_leaf(1)
    assert tree.vertices() == [0]
    assert tree.leaves() == []


@pytest.mark.parametrize("vertex", [0, 1, 9])
def test_remove_leaf_rejects_invalid_vertices(vertex):
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.add_child(1, 2)

    with pytest.raises(ValueError):
        tree.remove_leaf(vertex)

    assert sorted(tree.vertices()) == [0, 1, 2]
    assert tree.parent_of(1) == 0
    assert tree.parent_of(2) == 1
