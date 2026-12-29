"""Template voor een gewortelde boom met gehele getallen als knooplabels."""

from pathlib import Path


class Tree:
    def __init__(self, root: int) -> None:
        """Maak een boom die alleen de wortel bevat."""
        self.root = root
        self._parents: dict[int, int | None] = {root: None}

    def add_child(self, parent: int, child: int) -> None:
        """Voeg een nieuw kind toe aan een bestaande ouder.

        Geef ValueError als de ouder ontbreekt of het kind al bestaat.
        """

        if parent not in self._parents:
            raise ValueError("Ouder: " + str(parent) + " ontbreekt in de boom.")
        
        if child in self._parents:
            raise ValueError("Kind: " + str(child) + " bestaat al in de ouder.")
        
        self._parents[child] = parent

    def vertices(self) -> list[int]:
        """Geef een nieuwe lijst met alle knooplabels."""
        return list(self._parents.keys())

    def parent_of(self, vertex: int) -> int | None:
        """Geef de ouder terug, of None voor de wortel.

        Geef ValueError als de knoop onbekend is.
        """

        if vertex not in self._parents:
            raise ValueError("Knoop: " + str(vertex) + " ontbreekt uit de boom.")

        # Voor de wortel is de ouder al None
        return self._parents[vertex]

    def leaves(self) -> list[int]:
        """Geef de knopen zonder kinderen, behalve de wortel."""
        result = []
        for item in self._parents:
            if item not in self._parents.values() and item != self.root:
                result.append(item)
        return result

    def remove_leaf(self, vertex: int) -> None:
        """Verwijder een blad en de boog naar de ouder.

        Geef ValueError voor een onbekende knoop, de wortel of een knoop met kinderen.
        """
        
        if vertex not in self._parents:
            raise ValueError("Knoop: " + str(vertex) + " is onbekend.")

        if vertex == self.root:
            raise ValueError("Knoop: " + str(vertex) + " is de wortel.")

        if vertex in self._parents.values():
            raise ValueError("Knoop: " + str(vertex) + " is een knoop met kinderen.")
        
        self._parents.pop(vertex)


# Gegeven hulpmiddel om een kleine boom te tekenen.
def draw_tree(tree: Tree, filename: str | Path = "boom.png") -> Path:
    """Bewaar een PNG met de wortel bovenaan en geef het bestandspad terug."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    parents = {vertex: tree.parent_of(vertex) for vertex in tree.vertices()}
    children: dict[int, list[int]] = {vertex: [] for vertex in parents}
    for vertex, parent in parents.items():
        if parent is not None:
            children[parent].append(vertex)

    positions: dict[int, tuple[float, int]] = {}
    level = [tree.root]
    depth = 0
    while level:
        for column, vertex in enumerate(level, start=1):
            positions[vertex] = (column / (len(level) + 1), -depth)
        level = [child for vertex in level for child in children[vertex]]
        depth += 1

    figure = Figure(figsize=(7, min(12, depth + 1)), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots()
    axes.set_axis_off()
    axes.set_xlim(0, 1)
    axes.set_ylim(-depth + 0.5, 0.5)

    for vertex, parent in parents.items():
        if parent is not None:
            x, y = positions[vertex]
            parent_x, parent_y = positions[parent]
            axes.plot((parent_x, x), (parent_y, y), color="#788892", zorder=1)

    for vertex, (x, y) in positions.items():
        color = "#cde8de" if vertex == tree.root else "white"
        axes.scatter(x, y, s=580, c=color, edgecolors="#176253", zorder=2)
        axes.text(x, y, str(vertex), ha="center", va="center", zorder=3)

    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, format="png", dpi=150)
    return path
