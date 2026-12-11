"""Template voor het coderen en decoderen van een boom met Prüfer."""

from Tree import Tree


def encode_prufer(tree: Tree) -> list[int]:
    """Geef de Prüfer-code en laat de invoerboom intact.

    De boom heeft wortel 0 en labels 0 tot en met n - 1, met n >= 2.
    """
    raise NotImplementedError


def decode_prufer(code: list[int]) -> Tree:
    """Reconstrueer de boom met wortel 0 en laat de invoerlijst intact.

    De code bestaat uit n - 2 labels tussen 0 en n - 1.
    """
    raise NotImplementedError
