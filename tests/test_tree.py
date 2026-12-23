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

# --- Voeg deze tests toe onderaan in test_tree.py ---


def test_new_tree_has_no_leaves():
    tree = Tree(4)
    assert tree.leaves() == []


def test_leaves_returns_a_new_list():
    tree = Tree(0)
    tree.add_child(0, 1)

    tree.leaves().clear()

    assert tree.leaves() == [1]


def test_leaves_in_branching_tree():
    tree = Tree(0)
    for parent, child in [(0, 1), (0, 2), (2, 3), (2, 4)]:
        tree.add_child(parent, child)

    assert sorted(tree.leaves()) == [1, 3, 4]


def test_add_child_rejects_self_loop():
    tree = Tree(0)
    with pytest.raises(ValueError):
        tree.add_child(0, 0)

    assert tree.vertices() == [0]
    assert tree.parent_of(0) is None


def test_removing_one_of_multiple_children_does_not_make_parent_a_leaf():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.add_child(0, 2)
    tree.add_child(2, 3)
    tree.add_child(2, 4)

    tree.remove_leaf(3)

    assert sorted(tree.leaves()) == [1, 4]
    assert sorted(tree.vertices()) == [0, 1, 2, 4]


def test_removed_leaf_can_be_readded_under_another_parent():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.add_child(0, 2)

    tree.remove_leaf(2)
    tree.add_child(1, 2)

    assert tree.parent_of(2) == 1
    assert tree.leaves() == [2]
    assert sorted(tree.vertices()) == [0, 1, 2]