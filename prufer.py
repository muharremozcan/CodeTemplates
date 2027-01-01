"""Template voor het coderen en decoderen van een boom met Prüfer."""

from Tree import Tree
from copy import deepcopy

def encode_prufer(tree: Tree) -> list[int]:
    """Geef de Prüfer-code en laat de invoerboom intact.

    De boom heeft wortel 0 en labels 0 tot en met n - 1, met n >= 2.
    """

    # Copy van de huidige boom
    boom = deepcopy(tree)
    result = []

    # Aantal knopen
    n = len(boom.vertices())

    # Algorithme van 0 tot n-1
    for _ in range(0, n-2):
        min_blad = min(boom.leaves()) # Vind de kleinste blad
        ouder = boom.parent_of(min_blad) # De ouder van die blad
        result.append(ouder) # ouder plaatsen in resultaat
        boom.remove_leaf(min_blad) # Blad verwijderen

    return result
    

def decode_prufer(code: list[int]) -> Tree:
    """Reconstrueer de boom met wortel 0 en laat de invoerlijst intact.

    De code bestaat uit n - 2 labels tussen 0 en n - 1.
    """
    n = len(code) + 2

    vaders = list(code) + [0]
    zonen = []
    gebruikt = set()

    for i in range(n-1):
        verbonden = gebruikt | set(vaders[i:]) # Unie van de gebruikte en vaders[i:]
        zoon = min(k for k in range(1, n) if k not in verbonden) # Min van 1 tot n dat niet in verbonden zit
        zonen.append(zoon)
        gebruikt.add(zoon)

    boom = Tree(0)
    for zoon, vader in reversed(list(zip(zonen, vaders))):
        boom.add_child(vader, zoon)
    return boom

    

