import pytest

from prufer import decode_prufer, encode_prufer
from Tree import Tree


CASES = [
    ([], {0: None, 1: 0}),
    ([2, 1], {0: None, 1: 0, 2: 1, 3: 2}),
    ([1, 0, 2, 2], {0: None, 1: 0, 2: 0, 3: 1, 4: 2, 5: 2}),
]


@pytest.mark.parametrize("code, parents", CASES)
def test_encode_prufer(code, parents):
    tree = Tree(0)
    for child, parent in parents.items():
        if parent is not None:
            tree.add_child(parent, child)

    assert encode_prufer(tree) == code
    assert tree.root == 0
    assert {v: tree.parent_of(v) for v in tree.vertices()} == parents


@pytest.mark.parametrize("code, parents", CASES)
def test_decode_prufer(code, parents):
    input_code = code.copy()
    tree = decode_prufer(input_code)

    assert tree.root == 0
    assert {v: tree.parent_of(v) for v in tree.vertices()} == parents
    assert input_code == code
