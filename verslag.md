# Verslag deel 6: Kentucky Datalink

Naam:

Beantwoord de vragen met de uitvoer van `python analyse.py > uitvoer.txt`. Vermeld bij elke locatie de naam en het knoop-ID.
Beide paden vertrekken vanuit Rolla (knoop 0). Tel de lengtes in bogen.

## 1. Langere DFS-paden

Voor hoeveel van de 754 locaties is het DFS-pad vanaf Rolla langer dan het BFS-pad vanaf Rolla?

Antwoord: Het aantal locaties met een langere DFS-pad zijn er in totaal 729

## 2. Grootste omweg

Welke locatie heeft het grootste verschil? Hoeveel bogen telt het DFS-pad en hoeveel het BFS-pad?

Locatie: Greenwoord (202)

DFS-pad (bogen): 275 bogen, 276 knopen van 0 tot 275

BFS-pad (bogen): 14 bogen, 15 knopen van 0 tot 14

## 3. Langs een buur

Bij welke stap komt het DFS-pad voor het eerst langs een directe buur van deze locatie? Welke buur is dat?

Stap: 222

Buur: Indinapolis (408)

## 4. Waarom DFS die boog niet volgt

Waarom volgt DFS bij die buur niet meteen de boog naar de doellocatie? Bepaal met `neighbours()` in welke volgorde de bogen vanuit die buur op de stack kwamen. Leg uit welke bogen eerder van de stack kwamen en wat er daarna gebeurde.

Antwoord: Bij een DFS algorithme worden de kandidaatbogen geplaatst in een LIFO-volgorde (wat er als laatste werd toegevoegd gaat als eerste eruit). En bij het vinden van een knoop v worden zijn bogen in de volgorde van neighbours() op de stack geplaatst. Zodra DFS bij stap 222 Indianapolus (408) vindt en op de stack plaatst, wordt de boog (408, 202) naar Greenwood pas gebruikt als het bovenop de stack komt te staan. Als 202 in neighbours(408) eerder stond dan andere buren wordt eerst een andere tak volledig doorzocht voordat de directe boog (408, 202) aan de beurt komt.

## 5. Nooit korter

Waarom is er geen enkele locatie waarvoor het DFS-pad korter is dan het BFS-pad?

Antwoord: De afstand van BFS is de lengte (bogen) van een korste pad in de graaf van start naar v. Elk pas in de DFS-spanningsboom is een geldige pad in dezelfde graaf van start naar v. Daardoor geldt altijd lengte_DFS(v) >= afstand_BFS(v). Strikt korter is onmogelijk (wiskundig)
