import pytest
from itertools import product
import random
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

# --- Extra tests voor encode_prufer en decode_prufer ---


def _parents_map(tree: Tree) -> dict[int, int | None]:
    return {v: tree.parent_of(v) for v in tree.vertices()}


def _build_tree(parents: dict[int, int | None]) -> Tree:
    children: dict[int, list[int]] = {v: [] for v in parents}
    for vertex, parent in parents.items():
        if parent is not None:
            children[parent].append(vertex)

    tree = Tree(0)
    stack = [0]
    while stack:
        parent = stack.pop()
        for child in children[parent]:
            tree.add_child(parent, child)
            stack.append(child)
    return tree


def _assert_prufer_invariants(tree: Tree, code: list[int]) -> None:
    vertices = tree.vertices()
    n = len(vertices)

    assert tree.root == 0
    assert set(vertices) == set(range(n))
    assert len(code) == n - 2
    assert all(0 <= label < n for label in code)

    # Elke knoop moet via ouders naar wortel 0 leiden zonder lussen
    parents = _parents_map(tree)
    assert parents[0] is None
    for v in range(1, n):
        current = v
        steps = 0
        while current != 0:
            current = parents[current]
            assert current in parents
            steps += 1
            assert steps < n

    # Bladeren zijn exact de niet-wortelknopen die niet in de code voorkomen
    assert set(tree.leaves()) == set(range(1, n)) - set(code)

    # Aantal kinderen volgt direct uit de frequentie in de Prüfer-code
    child_counts = {v: 0 for v in range(n)}
    for v in range(1, n):
        child_counts[parents[v]] += 1

    assert child_counts[0] == code.count(0) + 1
    for v in range(1, n):
        assert child_counts[v] == code.count(v)


@pytest.mark.parametrize(
    "code, parents",
    [
        ([0], {0: None, 1: 0, 2: 0}),
        ([1], {0: None, 1: 0, 2: 1}),
        ([2], {0: None, 2: 0, 1: 2}),
    ],
)
def test_all_explicit_trees_n3(code, parents):
    """Controleer alle 3^(3-2) = 3 bomen met 3 knopen expliciet."""
    tree = _build_tree(parents)

    assert encode_prufer(tree) == code
    decoded = decode_prufer(code.copy())
    assert _parents_map(decoded) == parents
    _assert_prufer_invariants(decoded, code)


@pytest.mark.parametrize("n", [3, 4, 5])
def test_bijection_all_trees_up_to_n5(n):
    """Alle n^(n-2) codes moeten unieke, geldige bomen opleveren en exact terugcoderen."""
    seen_trees: set[frozenset[tuple[int, int | None]]] = set()

    for tup in product(range(n), repeat=n - 2):
        code = list(tup)
        original_code = code.copy()

        tree = decode_prufer(code)
        assert code == original_code
        _assert_prufer_invariants(tree, code)
        assert encode_prufer(tree) == code

        seen_trees.add(frozenset(_parents_map(tree).items()))

    assert len(seen_trees) == n ** (n - 2)


def test_ascending_and_descending_paths_larger_n():
    """Controleer exacte Prüfer-codes voor oplopende en aflopende paden."""
    n = 12

    # 0 -> 1 -> 2 -> ... -> n-1
    asc_parents = {0: None, **{v: v - 1 for v in range(1, n)}}
    asc_code = list(range(n - 2, 0, -1))
    asc_tree = _build_tree(asc_parents)

    assert encode_prufer(asc_tree) == asc_code
    assert _parents_map(decode_prufer(asc_code.copy())) == asc_parents
    _assert_prufer_invariants(asc_tree, asc_code)

    # 0 -> n-1 -> n-2 -> ... -> 1
    desc_parents = {0: None, n - 1: 0, **{v: v + 1 for v in range(1, n - 1)}}
    desc_code = list(range(2, n))
    desc_tree = _build_tree(desc_parents)

    assert encode_prufer(desc_tree) == desc_code
    assert _parents_map(decode_prufer(desc_code.copy())) == desc_parents
    _assert_prufer_invariants(desc_tree, desc_code)


@pytest.mark.parametrize("center", [0, 1, 7, 14])
def test_star_trees_centered_at_various_vertices(center):
    """Een sterboom met centrum k (n = 15) heeft altijd code [k] * (n - 2)."""
    n = 15
    if center == 0:
        parents = {0: None, **{v: 0 for v in range(1, n)}}
    else:
        parents = {
            0: None,
            center: 0,
            **{v: center for v in range(1, n) if v != center},
        }

    expected_code = [center] * (n - 2)
    tree = _build_tree(parents)

    assert encode_prufer(tree) == expected_code
    assert _parents_map(decode_prufer(expected_code.copy())) == parents
    _assert_prufer_invariants(tree, expected_code)


def test_complete_binary_tree_roundtrip():
    """Test een diepere, gebalanceerde binaire boom (n = 15)."""
    n = 15
    parents = {0: None, **{v: (v - 1) // 2 for v in range(1, n)}}
    tree = _build_tree(parents)

    code = encode_prufer(tree)
    _assert_prufer_invariants(tree, code)

    reconstructed = decode_prufer(code.copy())
    assert _parents_map(reconstructed) == parents


def test_smallest_initial_leaf_is_not_one():
    """Knoop 1 is een interne knoop, zodat eerst een groter blad verwijderd wordt."""
    parents = {0: None, 1: 0, 2: 1, 3: 2, 4: 1}
    expected_code = [2, 1, 1]
    tree = _build_tree(parents)

    assert encode_prufer(tree) == expected_code
    assert _parents_map(decode_prufer(expected_code.copy())) == parents


@pytest.mark.parametrize(
    "code",
    [
        [0, 1, 2, 3],
        [1, 0, 2, 3],
        [1, 2, 3, 0],
        [5, 4, 3, 2],
        [0, 0, 5, 5],
    ],
)

def test_root_zero_positions_in_code(code):
    """Wortel 0 aan het begin, midden, einde of afwezig in de code."""
    tree = decode_prufer(code.copy())

    _assert_prufer_invariants(tree, code)
    assert encode_prufer(tree) == code


@pytest.mark.parametrize("n", [10, 20, 30])
def test_deterministic_random_roundtrips(n):
    """Controleer decode -> encode en invarianten op grotere willekeurige bomen."""
    rng = random.Random(42 + n)

    for _ in range(10):
        code = [rng.randrange(n) for _ in range(n - 2)]
        original_code = code.copy()

        tree = decode_prufer(code)

        assert code == original_code
        _assert_prufer_invariants(tree, code)
        assert encode_prufer(tree) == code


def test_encode_preserves_tree_and_returns_fresh_list():
    """Meerdere encode-aanroepen en mutaties aan het resultaat mogen niets aantasten."""
    parents = {0: None, 1: 0, 2: 0, 3: 1, 4: 2, 5: 2}
    tree = _build_tree(parents)
    original_leaves = sorted(tree.leaves())

    code1 = encode_prufer(tree)
    code1.append(99)
    code1[0] = -1

    code2 = encode_prufer(tree)

    assert code2 == [1, 0, 2, 2]
    assert sorted(tree.leaves()) == original_leaves
    assert _parents_map(tree) == parents


def test_decode_returns_independent_trees():
    """Twee decode-aanroepen met dezelfde code mogen geen toestand delen."""
    code = [1, 0, 2, 2]
    tree_a = decode_prufer(code)
    tree_b = decode_prufer(code)

    tree_a.remove_leaf(3)

    assert 3 not in tree_a.vertices()
    assert 3 in tree_b.vertices()
    assert tree_b.parent_of(3) == 1
