"""Gegeven invoer voor het voorbeeld en de lokale Kentucky Datalink-selectie."""

from dataclasses import dataclass
import json
from pathlib import Path

from grafen import GraphList


@dataclass(frozen=True)
class Netwerk:
    titel: str
    graaf: GraphList
    namen: dict[int, str]
    start: int


def maak_netwerk(titel, namen, bogen, start):
    graaf = GraphList()
    for knoop in namen:
        graaf.add_vertex(knoop)
    for eerste, tweede in bogen:
        graaf.add_edge(eerste, tweede)
    return Netwerk(titel, graaf, namen, start)


def laad_voorbeeld() -> Netwerk:
    namen = dict(enumerate(("Bron", "A", "B", "C", "D", "E")))
    bogen = [(0, 1), (0, 2), (1, 3), (2, 4), (2, 5), (3, 4)]
    return maak_netwerk("Voorbeeldnetwerk", namen, bogen, 0)


def laad_kentucky() -> Netwerk:
    bestand = Path(__file__).with_name("data") / "kentucky_datalink.json"
    data = json.loads(bestand.read_text(encoding="utf-8"))
    namen = {knoop: naam for knoop, naam in data["locaties"]}
    return maak_netwerk("Kentucky Datalink", namen, data["verbindingen"], data["start"])
