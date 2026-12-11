# Kentucky Datalink

De lokale momentopname beschrijft het historische glasvezelnetwerk Kentucky Datalink uit augustus 2010. De dataset komt uit *The Internet Topology Zoo* van Simon Knight, Hung X. Nguyen, Nickolas Falkner, Rhys Bowden en Matthew Roughan (2011, [artikel](https://doi.org/10.1109/JSAC.2011.111002)).

[GraphML-bronbestand](https://github.com/mroughan/InternetTopologyZoo/blob/main/graphml/Kdl.graphml) · [CC BY 4.0](https://github.com/mroughan/InternetTopologyZoo/blob/main/LICENSE)

Voor deze opgave is GraphML omgezet naar JSON. De oorspronkelijke knoop-ID's bleven behouden. Vier dubbele ongerichte verbindingen zijn samengevoegd. Het lesmodel bevat daardoor 754 locaties en 895 verbindingen. Lege labels en de aanduiding None kregen de aanduiding 'Locatie' met hun ID. Een vraagteken achter een plaatsnaam is weggelaten. Elke plaatsnaam is uniek gemaakt: kwam een naam meer dan eens voor, dan houdt de knoop met het kleinste ID de naam en krijgen de volgende knopen, in volgorde van ID, het achtervoegsel -II, -III enzovoort. Zo werd Gary? bij de knopen 7, 240 en 243 Gary, Gary-II en Gary-III. In de keuzelijst van de visualisatie staat bij elke plaatsnaam het unieke knoop-ID.

SHA-256 van het oorspronkelijke GraphML-bestand

    f0ef1032bb89695c53dc7ff95cbbdb773eb1ca0a9f3b4396cd293bac1db961cf
