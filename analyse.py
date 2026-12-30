"""Deel 6. Onderzoek paden en Prüfer-codering op Kentucky Datalink."""

import argparse
from dataclasses import dataclass

from gegevens import Netwerk, laad_kentucky
from prufer import decode_prufer, encode_prufer
from traversal import bfs_with_distances, dfs_spanning_tree
from Tree import Tree


@dataclass(frozen=True)
class Analyse:
    """Het resultaat van analyse_network, gebundeld in één object.

    Beide paden lopen vanaf de startknoop naar dezelfde doellocatie en
    bevatten beide eindpunten. Het pad telt dus len(path) - 1 bogen.

    longer_count  aantal locaties waarvoor het pad in de DFS-boom meer
                  bogen telt dan de BFS-afstand
    dfs_path      pad naar de doellocatie in de DFS-spanningsboom
    bfs_path      pad naar de doellocatie in de BFS-spanningsboom, een
                  kortste pad in de graaf
    dfs_prufer_ok True als coderen en decoderen met Prüfer de DFS-boom
                  met dezelfde knopen en ouders teruggeeft
    bfs_prufer_ok hetzelfde voor de BFS-boom

    Maak het object aan met benoemde argumenten, bijvoorbeeld
    Analyse(longer_count=2, dfs_path=[0, 2, 1], ...). Door frozen=True
    kun je de velden daarna niet meer wijzigen. Twee Analyse-objecten
    zijn gelijk als al hun velden gelijk zijn; de tests gebruiken dat.
    """

    longer_count: int
    dfs_path: list[int]
    bfs_path: list[int]
    dfs_prufer_ok: bool
    bfs_prufer_ok: bool


def path_from_root(tree: Tree, target: int) -> list[int]:
    """Geef het pad van de wortel naar target, met beide eindpunten.

    Volg de ouders vanaf target. Geef ValueError als target ontbreekt.
    """

    # Van de huidge target node naar boven toe naar de wortel. 
    # De lijst vervolgens omdraaien zodat het van de wortel -> target is

    if target not in tree.vertices():
        raise ValueError("Doel: " + str(target) + " is niet in de boom.")

    result = []
    huidige_knoop = target

    while huidige_knoop is not None: # Parent van root is None
        result.append(huidige_knoop)
        huidige_knoop = tree.parent_of(huidige_knoop)
        
    result.reverse()
    return result



def analyse_network(network: Netwerk, target: int | None = None) -> Analyse:
    """Vergelijk de paden in de DFS- en BFS-spanningsboom vanaf network.start.

    1. Bouw de DFS-boom en de BFS-boom met afstanden.
    2. Tel voor hoeveel locaties het DFS-pad langer is dan de BFS-afstand.
    3. Gebruik target als doellocatie. Kies zonder target de locatie met het
       grootste verschil, bij gelijkstand die met het kleinste ID.
    4. Controleer voor beide bomen of coderen en decoderen met Prüfer
       dezelfde knopen en ouders oplevert.
    """

    # 1. Bouw de DFS-boom en de BFS-boom met afstanden.
    DFS = dfs_spanning_tree(network.graaf, network.start)
    BFS, afstanden = bfs_with_distances(network.graaf, network.start)

    knopen = sorted(network.graaf.vertices())
    langer = 0
    best_target = knopen[0] # doellocatie
    best_verschil = -1

    # 2. Tel voor hoeveel locaties het DFS-pad langer is dan de BFS-afstand.
    for k in knopen:
        DFS_len = len(path_from_root(DFS, k)) - 1
        verschil = DFS_len - afstanden[k]
        if verschil > 0:
            langer += 1
        if verschil > best_verschil:
            best_verschil = verschil
            best_target = k

    # 3. Gebruik target als doellocatie. Kies zonder target de locatie met het
    #    grootste verschil, bij gelijkstand die met het kleinste ID.
    kies_target = best_target if target is None else target
    DFS_pad = path_from_root(DFS, kies_target)
    BFS_pad = path_from_root(BFS, kies_target)

    # 4. Controleer voor beide bomen of coderen en decoderen met Prüfer
    #    dezelfde knopen en ouders oplevert.
    DFS_prufen = encode_prufer(DFS)
    DFS_prufen_bool = same_tree(DFS, decode_prufer(DFS_prufen))

    BFS_prufen = encode_prufer(BFS)
    BFS_prufen_bool = same_tree(BFS, decode_prufer(BFS_prufen))

    return Analyse(langer, DFS_pad, BFS_pad, DFS_prufen_bool, BFS_prufen_bool)


def same_tree(t1: Tree, t2: Tree) -> bool:
    """Controleer of twee bomen dezelfde knopen en ouders hebben."""
    v1 = set(t1.vertices())
    v2 = set(t2.vertices())

    if v1 != v2:
        return False
    return all(t1.parent_of(v) == t2.parent_of(v) for v in v1)

def main() -> None:
    """Vergelijk alle DFS-paden met de BFS-afstanden vanaf Rolla.

    Toon de samenvatting en daarna beide paden, met één stap per regel.
    Standaard gaat de uitvoer over de grootste omweg. Een optioneel
    knoop-ID kiest een andere doellocatie.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=int, nargs="?", help="knoop-ID van een doellocatie")
    args = parser.parse_args()

    network = laad_kentucky()
    if args.target is not None and args.target not in network.namen:
        parser.error(f"Onbekend knoop-ID {args.target}.")

    result = analyse_network(network, args.target)
    target = result.bfs_path[-1]
    names = network.namen

    def label(vertex: int) -> str:
        return f"{names[vertex]} ({vertex})"

    print(f"Langere DFS-paden vanaf {label(network.start)}: {result.longer_count}/{len(names)}")
    print(f"Doellocatie: {label(target)}")
    print(f"Buren van {label(target)}: {', '.join(map(label, network.graaf.neighbours(target)))}")
    for name, prufer_ok in [("DFS", result.dfs_prufer_ok), ("BFS", result.bfs_prufer_ok)]:
        print(f"Prüfer-controle {name}: {'zelfde boom' if prufer_ok else 'andere boom'}")
    for name, path in [("BFS", result.bfs_path), ("DFS", result.dfs_path)]:
        print(f"\n{name}-pad ({len(path) - 1} bogen)")
        for step, vertex in enumerate(path):
            print(f"{step:>5}  {label(vertex)}")


if __name__ == "__main__":
    main()
