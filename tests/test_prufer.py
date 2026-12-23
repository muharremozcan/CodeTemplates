import pytest
from itertools import product

from prufer import decode_prufer, encode_prufer
from Tree import Tree


CASES = [
    # Bestaande testgevallen
    ([], {0: None, 1: 0}),
    ([2, 1], {0: None, 1: 0, 2: 1, 3: 2}),
    ([1, 0, 2, 2], {0: None, 1: 0, 2: 0, 3: 1, 4: 2, 5: 2}),
    # Toegevoegd: sterboom met wortel 0 als centrum (n = 5)
    ([0, 0, 0], {0: None, 1: 0, 2: 0, 3: 0, 4: 0}),
    # Toegevoegd: sterboom met knoop 1 als centrum (n = 5)
    ([1, 1, 1], {0: None, 1: 0, 2: 1, 3: 1, 4: 1}),
    # Toegevoegd: omgekeerd pad 0 -> 3 -> 2 -> 1 (n = 4)
    ([2, 3], {0: None, 3: 0, 2: 3, 1: 2}),
    # Toegevoegd: voorbeeldboom uit slides 42-59 (n = 10)
    (
        [6, 0, 2, 6, 2, 9, 9, 2],
        {0: None, 2: 0, 3: 0, 4: 2, 6: 2, 9: 2, 1: 6, 5: 6, 7: 9, 8: 9},
    ),
    # Toegevoegd: voorbeeldboom uit slides 61-69 (n = 8)
    (
        [2, 4, 0, 3, 3, 1],
        {0: None, 1: 0, 4: 0, 3: 1, 2: 4, 5: 2, 6: 3, 7: 3},
    ),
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


# --- Nieuwe testen toegevoegd onderaan tests/test_prufer.py ---


@pytest.mark.parametrize("code", [list(c) for c in product(range(4), repeat=2)])
def test_roundtrip_all_trees_n4(code):
    """Alle 4^(4-2) = 16 Prüfer-codes voor n = 4 moeten exact heen en terug gaan."""
    input_code = code.copy()
    tree = decode_prufer(input_code)

    assert tree.root == 0
    assert set(tree.vertices()) == {0, 1, 2, 3}
    assert encode_prufer(tree) == code
    assert input_code == code


@pytest.mark.parametrize(
    "code",
    [
        [0, 0, 0],
        [4, 4, 4],
        [3, 1, 0],
        [0, 4, 2],
        [2, 2, 1],
    ],
)
def test_roundtrip_n5_sample(code):
    """Controleer decode -> encode op uiteenlopende bomen met 5 knopen."""
    tree = decode_prufer(code.copy())

    assert tree.root == 0
    assert set(tree.vertices()) == {0, 1, 2, 3, 4}
    assert encode_prufer(tree) == code


def test_encode_independent_of_insertion_order():
    """De Prüfer-code mag niet afhangen van de volgorde van add_child-aanroepen."""
    t1 = Tree(0)
    for parent, child in [(0, 1), (0, 2), (1, 3), (2, 4), (2, 5)]:
        t1.add_child(parent, child)

    t2 = Tree(0)
    for parent, child in [(0, 2), (2, 5), (2, 4), (0, 1), (1, 3)]:
        t2.add_child(parent, child)

    assert encode_prufer(t1) == [1, 0, 2, 2]
    assert encode_prufer(t2) == [1, 0, 2, 2]
