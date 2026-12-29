import pytest

from pathlib import Path
import pytest

from Tree import Tree, draw_tree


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

# --- Extra tests voor Tree ---

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_negative_and_zero_non_root_labels():
    tree = Tree(-10)
    tree.add_child(-10, 0)
    tree.add_child(0, -5)
    tree.add_child(0, 42)

    assert tree.root == -10
    assert tree.parent_of(-10) is None
    assert tree.parent_of(0) == -10
    assert tree.parent_of(-5) == 0
    assert tree.parent_of(42) == 0
    assert sorted(tree.vertices()) == [-10, -5, 0, 42]
    assert sorted(tree.leaves()) == [-5, 42]


def test_instances_do_not_share_state():
    tree_a = Tree(0)
    tree_b = Tree(0)
    tree_a.add_child(0, 1)

    assert tree_b.vertices() == [0]
    assert tree_b.leaves() == []


def test_add_child_rejects_reparenting_existing_non_root_node():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.add_child(0, 2)

    with pytest.raises(ValueError):
        tree.add_child(1, 2)

    assert tree.parent_of(2) == 0
    assert sorted(tree.leaves()) == [1, 2]


@pytest.mark.parametrize("parent, child", [(1, 1), (99, 99), (99, 0), (99, 1)])
def test_add_child_rejects_self_loops_and_missing_parent_with_existing_child(parent, child):
    tree = Tree(0)
    tree.add_child(0, 1)

    with pytest.raises(ValueError):
        tree.add_child(parent, child)

    assert sorted(tree.vertices()) == [0, 1]
    assert tree.parent_of(1) == 0


def test_adding_child_to_leaf_removes_it_from_leaves():
    tree = Tree(0)
    tree.add_child(0, 1)
    assert tree.leaves() == [1]

    tree.add_child(1, 2)
    assert tree.leaves() == [2]


def test_star_tree_all_non_root_vertices_are_leaves():
    tree = Tree(0)
    for child in range(1, 6):
        tree.add_child(0, child)

    assert sorted(tree.leaves()) == [1, 2, 3, 4, 5]


def test_remove_leaf_twice_raises_value_error():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.remove_leaf(1)

    with pytest.raises(ValueError):
        tree.remove_leaf(1)

    assert tree.vertices() == [0]


def test_removed_leaf_cannot_be_queried_or_used_as_parent():
    tree = Tree(0)
    tree.add_child(0, 1)
    tree.remove_leaf(1)

    with pytest.raises(ValueError):
        tree.parent_of(1)

    with pytest.raises(ValueError):
        tree.add_child(1, 2)

    assert tree.vertices() == [0]


def test_remove_zero_leaf_when_root_is_nonzero():
    tree = Tree(1)
    tree.add_child(1, 0)

    assert tree.leaves() == [0]
    tree.remove_leaf(0)

    assert tree.vertices() == [1]
    assert tree.leaves() == []


def test_bottom_up_pruning_and_readding_to_same_parent():
    tree = Tree(0)
    for parent, child in [(0, 1), (1, 2), (1, 3), (2, 4)]:
        tree.add_child(parent, child)

    tree.remove_leaf(4)
    assert sorted(tree.leaves()) == [2, 3]

    tree.remove_leaf(2)
    tree.remove_leaf(3)
    assert tree.leaves() == [1]

    tree.remove_leaf(1)
    assert tree.vertices() == [0]
    assert tree.leaves() == []

    tree.add_child(0, 1)
    assert tree.parent_of(1) == 0
    assert tree.leaves() == [1]


def _assert_tree_invariants(tree: Tree) -> None:
    vertices = tree.vertices()
    assert len(vertices) == len(set(vertices))
    assert tree.root in vertices
    assert tree.parent_of(tree.root) is None
    assert tree.root not in tree.leaves()

    parents = {v: tree.parent_of(v) for v in vertices}
    for vertex in vertices:
        steps = 0
        current = vertex
        while current != tree.root:
            current = parents[current]
            assert current in parents
            steps += 1
            assert steps < len(vertices)

    expected_leaves = {
        v for v in vertices if v != tree.root and v not in parents.values()
    }
    assert set(tree.leaves()) == expected_leaves


def test_tree_invariants_across_mixed_operations():
    tree = Tree(10)
    _assert_tree_invariants(tree)

    for parent, child in [(10, 0), (10, 20), (0, -1), (0, 2), (20, 30)]:
        tree.add_child(parent, child)
        _assert_tree_invariants(tree)

    for leaf in [-1, 2, 0, 30]:
        tree.remove_leaf(leaf)
        _assert_tree_invariants(tree)

    tree.add_child(20, 0)
    _assert_tree_invariants(tree)


# --- Tests voor draw_tree ---


def test_draw_tree_creates_valid_png_for_branching_tree(tmp_path):
    tree = Tree(-1)
    for parent, child in [(-1, 0), (-1, 2), (0, 3), (2, 4), (2, 5)]:
        tree.add_child(parent, child)

    output = tmp_path / "branching.png"
    returned = draw_tree(tree, output)

    assert returned == output
    assert output.is_file()
    assert output.read_bytes().startswith(PNG_SIGNATURE)
    assert sorted(tree.vertices()) == [-1, 0, 2, 3, 4, 5]


def test_draw_tree_handles_single_root_tree(tmp_path):
    tree = Tree(7)
    output = tmp_path / "root_only.png"

    returned = draw_tree(tree, output)

    assert returned == output
    assert output.read_bytes().startswith(PNG_SIGNATURE)


def test_draw_tree_accepts_str_and_creates_parent_directories(tmp_path):
    tree = Tree(0)
    tree.add_child(0, 1)
    nested_path = tmp_path / "a" / "b" / "boom.png"

    returned = draw_tree(tree, str(nested_path))

    assert isinstance(returned, Path)
    assert returned == nested_path
    assert nested_path.read_bytes().startswith(PNG_SIGNATURE)


def test_draw_tree_uses_default_filename(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    tree = Tree(0)
    tree.add_child(0, 1)

    returned = draw_tree(tree)

    assert returned == Path("boom.png")
    assert (tmp_path / "boom.png").read_bytes().startswith(PNG_SIGNATURE)