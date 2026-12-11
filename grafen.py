"""Gegeven lijstenrepresentatie van een ongerichte graaf uit Les 1."""

from math import cos, pi, sin, tau
from pathlib import Path


class GraphList:
    def __init__(self):
        self._adj: dict[int, list[int]] = {}

    def add_vertex(self, u: int) -> None:
        """Voeg een geïsoleerde knoop toe; een bestaande knoop blijft intact."""
        if u not in self._adj:
            self._adj[u] = []

    def add_edge(self, u: int, v: int) -> None:
        """Voeg een ongerichte boog toe; ontbrekende knopen/lusjes: ValueError."""
        if u not in self._adj or v not in self._adj or u == v:
            raise ValueError("Een boog vereist twee verschillende bestaande knopen.")
        if v not in self._adj[u]:
            self._adj[u].append(v)
            self._adj[v].append(u)

    def is_vertex(self, u: int) -> bool:
        """Geef aan of u een knoop is."""
        return u in self._adj

    def is_edge(self, u: int, v: int) -> bool:
        """Onbekende knopen en zelfvriendschappen leveren False op."""
        return u in self._adj and v in self._adj[u]

    def vertices(self) -> list[int]:
        """Geef alle knopen terug in een nieuwe lijst."""
        return list(self._adj)

    def neighbours(self, u: int) -> list[int]:
        """Geef een kopie van de buren; onbekende knoop: ValueError."""
        if u not in self._adj:
            raise ValueError(f"Onbekende knoop: {u}")
        return self._adj[u].copy()

    def degree(self, u: int) -> int:
        """Geef de graad zonder een buurlijst te kopiëren; onbekend: ValueError."""
        if u not in self._adj:
            raise ValueError(f"Onbekende knoop: {u}")
        return len(self._adj[u])

    def edge_count(self) -> int:
        """Tel iedere ongerichte boog precies eenmaal."""
        return sum(len(neighbours) for neighbours in self._adj.values()) // 2


# Gegeven hulpmiddel om een kleine graaf te tekenen.
def draw_graph(graph: GraphList, filename: str | Path = "graaf.png") -> Path:
    """Teken de knopen op een cirkel en bewaar de graaf als PNG."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    vertices = graph.vertices()
    radius = 1 if len(vertices) > 1 else 0
    positions = {}
    for index, vertex in enumerate(vertices):
        angle = pi / 2 - tau * index / len(vertices)
        positions[vertex] = (radius * cos(angle), radius * sin(angle))

    figure = Figure(figsize=(5, 5), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots()
    axes.set_axis_off()
    axes.set(aspect="equal", xlim=(-1.25, 1.25), ylim=(-1.25, 1.25))

    for u, (x, y) in positions.items():
        for v in graph.neighbours(u):
            if u < v:
                other_x, other_y = positions[v]
                axes.plot((x, other_x), (y, other_y), color="#788892", zorder=1)

    for vertex, (x, y) in positions.items():
        axes.scatter(x, y, s=580, c="white", edgecolors="#176253", zorder=2)
        axes.text(x, y, str(vertex), ha="center", va="center", zorder=3)

    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, format="png", dpi=150)
    return path
