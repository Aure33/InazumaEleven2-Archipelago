# Déroulé de l'histoire (généré)

Produit par `research/scripts/story_steps.py` à partir de Firestorm anglais. **Lecture de la ROM, rien n'est encore vérifié en jeu** (jalon M2). Constats : C26–C27 de [decisions.md](decisions.md).

- **Étape** = variable 65541 du script (chapitre × 10 000 + étape) : elle choisit la scène suivante et la carte d'arrivée de chaque zone. Son adresse en mémoire reste à trouver (M2).
- Chaque chapitre a un script de début `eve21CC0000` : ses fonctions de déclenchement vérifient la carte, l'étape et un déclencheur, puis jouent une scène `22CCxxxx`.
- Une scène règle l'**étape suivante**, lance des **matchs** (fiche de `games.dat`) et pose des **drapeaux** (ouverture d'une région 1–9 ou d'une zone 13–110 de la carte, voir `rom_names.md`).
- Déclencheurs : *arrivée* sur la carte, *zone* n (il faut y entrer à pied), *parler* au perso n, *début du chapitre*, *après un match* ; les autres sortes sont notées par leur n°. Lecture des sortes : hypothèse reprise d'IE1.
- † = étape qu'aucune scène ne règle : la scène n'est sans doute jamais jouée. Les 13 scènes absentes de la ROM française (`eve.pkb` français : 3 459 scripts contre 3 472) sont toutes dans ce cas ou sans déclencheur (C27).
- Le match 500 (Raimon) est lancé par beaucoup de scènes : sans doute un match d'entraînement ou une valeur par défaut (hypothèse).

## Jalons

Scènes qui lancent un match de l'histoire (fiches 1–50 de `games.dat`) ou finissent le chapitre (étape suivante = chapitre suivant × 10 000). **Fin de l'histoire** : le match contre les Dark Emperors (`22101200`, fiche 11) enchaîne `22101250` (fiche 28, films `a2m40` / `a2m41`), `22111200` puis `22111300`, qui règle l'étape 110000 ; le chapitre 11 est l'après-jeu (`22110100` met la variable GameClear 65547 à 1, C27). Une scène lance souvent deux fois le même match : le match et sa reprise après une défaite (hypothèse). Les variantes `2250xxxx` / `2251xxxx` sont celles de Firestorm / Blizzard.

| Chapitre | Scène | Version | Matchs de l'histoire | Étape suivante | Finit le chapitre | Enchaîne |
|---|---|---|---|---|---|---|
| 1 | `22010700` |  | 35 ??? (match secondaire), 5 Secret Service (match principal) | 10780 |  |  |
| 1 | `22010950` |  | 36 Enemies (match secondaire) | 11000 |  |  |
| 1 | `22011200` |  | 1 Gemini Storm (match principal), 16 Gemini Storm (match secondaire), 29 Gemini Storm (match secondaire) | 11300 |  |  |
| 1 | `22012100` |  |  | 20000 | 1 |  |
| 2 | `22020500` |  | 5 Secret Service (match principal), 30 Secret Service (match secondaire) | 20550 |  |  |
| 2 | `22021100` |  | 17 Gemini Storm (match secondaire) | 21150 |  |  |
| 2 | `22021200` |  |  | 30000 | 2 | `22500201`, `22510201` |
| 3 | `22031000` |  | 6 Alpine (match principal) | 31100 |  |  |
| 3 | `22031400` |  | 37 Agents (match secondaire) | 31500 |  |  |
| 3 | `22031500` |  | 18 Gemini Storm (match secondaire) | 40000 | 3 |  |
| 4 | `22040200` |  | 38 Delinquents (match secondaire) | 40300 |  |  |
| 4 | `22040400` |  | 7 Cloister (match principal) | 40500 |  |  |
| 4 | `22041000` |  | 22 Epsilon (match secondaire) | 50000 | 4 |  |
| 5 | `22050500` |  | 39 Agents (match secondaire) | 50600 |  |  |
| 5 | `22050900` |  | 40 Agents (match secondaire) | 51000 |  |  |
| 5 | `22051200` |  | 8 Royal Academy Rdx. (match principal), 32 Royal Academy Rdx. (match secondaire) | 60000 | 5 |  |
| 6 | `22060900` |  | 12 Triple C (match principal) | 61000 / 60950 |  |  |
| 6 | `22061300` |  | 19 Epsilon (match secondaire) | 70000 | 6 |  |
| 7 | `22070400` |  | 9 Fauxshore (match principal) | 70500 |  |  |
| 7 | `22070800` |  | 3 Genesis (match principal) | 70900 |  |  |
| 7 | `22070900` |  |  | 80000 | 7 |  |
| 8 | `22080400` |  | 24 Mary Times (match secondaire), 10 Mary Times (match principal) | 80500 |  |  |
| 8 | `22081200` |  | 41 Dora & Friends (match secondaire) | 81300 |  |  |
| 8 | `22081270` |  | 4 Advanced Epsilon (match principal) | 81300 |  | `22081300` |
| 8 | `22081300` |  | 25 Advanced Epsilon (match secondaire), 26 Advanced Epsilon (match secondaire) | 90000 | 8 |  |
| 9 | `22090400` |  | 33 Zeus (match secondaire) | 90700 |  |  |
| 9 | `22092400` |  | 13 Robot Guards (match principal) | 92430 |  |  |
| 9 | `22092500` |  | 23 Genesis (match secondaire) | 100000 | 9 |  |
| 10 | `22100900` |  | 42 Agents (match secondaire) | 101000 |  |  |
| 10 | `22100910` |  | 42 Agents (match secondaire) | 101000 / 100910 |  |  |
| 10 | `22101100` |  | 27 ??? (match secondaire) | 101200 |  |  |
| 10 | `22101200` |  | 11 Dark Emperors (match principal) |  |  | `22101250` |
| 10 | `22101250` |  | 28 Dark Emperors (match secondaire) |  |  | `22111200`, `22111300` |
| 11 | `22110900` |  | 43 Chaos (match secondaire) |  |  |  |
| 11 | `22111100` |  | 14 Forest Team (match principal) |  |  |  |
| 11 | `22111300` |  |  | 110000 | 10 |  |
| 11 | `22501102` | Firestorm | 20 Prominence (match secondaire) | 110900 |  |  |
| 11 | `22511102` | Blizzard | 21 Diamond Dust (match secondaire) | 110900 |  |  |

## Chapitre 1

Script de début `eve21010000`. 42 scènes, dont 41 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 | — | carte générale ? | — | 10100 |  |  |
| — | `mr02b05` Mark's Street | parler (perso 1691) | `22010200` |  |  |  |
| — | `mr02b05` Mark's Street | sorte 4135 (zone 497) | `22010300` |  |  |  |
| — | `mr02b05` Mark's Street | parler (perso 1537) | `22010500` | 10600 |  |  |
| 10100 | `mr07i02` Mark's Room | arrivée | `22010100` |  |  |  |
| 10500 | `mr02b05` Mark's Street | zone (zone 227) | `22010500` | 10600 |  |  |
| 10500 | `mr02b05` Mark's Street | zone (zone 225) | `22500103` |  |  |  |
| 10500 | `mr02b05` Mark's Street | zone (zone 225) | `22510103` |  |  |  |
| 10600 | `mr02b03` River Bank Pitch | parler (perso 3) | `22500102` | 10700 |  | zone 13 |
| 10600 | `mr02b03` River Bank Pitch | parler (perso 3) | `22510102` | 10700 |  | zone 13 |
| 10700 | `mr07b01` Raimon Gate | arrivée | `22010700` | 10780 | 35 ???, 5 Secret Service |  |
| 10780 | `mr07b02` Raimon Club Room | arrivée | `22010780` | 10790 |  |  |
| 10790 | `mr07b02` Raimon Club Room | parler (perso 2004) | `22010790` | 10800 |  |  |
| 10800 | `mr07i06` Outside Bunker | parler (perso 1106) | `22010800` | 10900 |  |  |
| 10800 | `mr07i06` Outside Bunker | zone (zone 242) | `22010800` | 10900 |  |  |
| 10900 | `mr07i01` Governor's Bunker | arrivée | `22010900` | 10950 |  | zone 20 |
| 10950 | `mr07b02` Raimon Club Room | zone (zone 241) | `22010950` | 11000 | 36 Enemies |  |
| 10950–11199 | `mr07i01` Governor's Bunker | parler (perso 1103) | `22018500` |  |  |  |
| 10950–11199 | `mr07i01` Governor's Bunker | parler (perso 1106) | `22018600` |  |  |  |
| 10950–11199 | `mr07i01` Governor's Bunker | parler (perso 1105) | `22018700` |  |  |  |
| 11000 | `mr08b01` Umbrella Junior High | arrivée | `22011000` | 11200 |  |  |
| 11100 † | `mr08b01` Umbrella Junior High | zone (zone 215) | `22011100` | 11200 |  |  |
| 11200 | `mr08b01` Umbrella Junior High | zone (zone 201) | `22011200` | 11300 | 1 Gemini Storm, 16 Gemini Storm, 29 Gemini Storm | zone 21 |
| 11200 | `mr08b01` Umbrella Junior High | parler (perso 2110) | `22011200` | 11300 | 1 Gemini Storm, 16 Gemini Storm, 29 Gemini Storm | zone 21 |
| 11300 | `mr07b04` Raimon Gate | parler (perso 1103) | `22011300` | 11500 |  | zone 18 |
| 11301–11899 | `mr07b04` Raimon Gate | parler (perso 1103) | `22018200` |  |  |  |
| 11301–11899 | `mr07b04` Raimon Gate | parler (perso 261) | `22018300` |  |  |  |
| 11301–11899 | `mr07b04` Raimon Gate | parler (perso 1301) | `22018400` |  |  |  |
| 11500–11899 | `mr02b07` Inazuma Station | parler (perso 1091) | `22011360` |  |  |  |
| 11500–11899 | `mr02b07` Inazuma Station | parler (perso 1092) | `22011380` | 11900 |  |  |
| 11500–11899 | `mr02b07` Inazuma Station | parler (perso 1091) | `22011390` | 11900 |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 229) | `22011400` |  |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 229) | `22011450` | 11900 |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 226) | `22011500` | 11900 |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 230) | `22011600` | 11900 |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 228) | `22011700` | 11900 |  |  |
| 11500–11800 | `mr08b03` Umbrella Junior High | parler (perso 231) | `22011800` | 11900 |  |  |
| 11900 | `mr07b04` Raimon Gate | arrivée | `22011900` | 12100 |  |  |
| 11900–19999 | `mr07b04` Raimon Gate | parler (perso 2283) | `22018100` |  |  |  |
| 12000 † | `mr07b05` Raimon Club Room | arrivée | `22012000` | 12100 |  |  |
| 12100 | `mr07b04` Raimon Gate | parler (perso 1301) | `22012100` | 20000 |  |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22010600`.

## Chapitre 2

Script de début `eve21020000`. 23 scènes, dont 21 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 20000 | — | carte générale ? | — | 20100 |  |  |
| — | — | début du chapitre | `22020100` | 20130 |  | région 1 |
| 20100 | `mr09b02` Deer Park - Statue | arrivée | `22020100` | 20130 |  | région 1 |
| 20130 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22020130` | 20150 |  | région 2, zone 26 |
| 20130 | `mr99i03` Inazuma Bus | parler (perso 15) | `22028100` |  |  |  |
| 20150 | `mr09b03` Nara - East | arrivée | `22020150` | 20200 |  |  |
| 20200–20400 | `mr09b04` Nara - West | zone (zone 204) | `22020200` | 20300 |  |  |
| 20200–20399 | `mr09b04` Nara - West | parler (perso 2304) | `22020200` | 20300 |  |  |
| 20300 | `mr09b03` Nara - East | zone (zone 203) | `22020300` | 20400 |  |  |
| 20400 | `mr09b04` Nara - West | parler (perso 2304) | `22020400` | 20500 |  | zone 25 |
| 20500 | `mr09b02` Deer Park - Statue | zone (zone 205) | `22020500` | 20550 | 5 Secret Service, 30 Secret Service |  |
| 20500 | `mr09b02` Deer Park - Statue | parler (perso 2310) | `22020500` | 20550 | 5 Secret Service, 30 Secret Service |  |
| 20550 | `mr09b02` Deer Park - Statue | parler (perso 2305) | `22020550` | 20600 |  | zone 27 |
| 20550 | `mr09b02` Deer Park - Statue | parler (perso 2310) | `22028300` |  |  |  |
| 20550 | `mr09b01` Deer Park | parler (perso 2301) | `22028400` |  |  |  |
| 20550 | `mr09b02` Deer Park - Statue | parler (perso 2309) | `22028500` |  |  |  |
| 20600 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22020600` | 20700 |  |  |
| 20700–20899 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22020600` | 20700 |  |  |
| 20700 | `mr99i03` Inazuma Bus | arrivée | `22020700` | 20800 |  |  |
| 20900 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22020600` | 20700 |  |  |
| 20900 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22020900` | 21100 |  |  |
| 21000 † | `mr09b05` Deer TV Entrance | zone (zone 8) | `22021000` |  |  |  |
| 21100 | `mr09i04` Deer TV Roof | arrivée | `22021100` | 21150 | 17 Gemini Storm |  |
| 21100 | `mr09i04` Deer TV Roof | parler (perso 2110) | `22021100` | 21150 | 17 Gemini Storm |  |
| 21100 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22028600` |  |  |  |
| 21100 | `mr09b05` Deer TV Entrance | parler (perso 1753) | `22028700` |  |  |  |
| 21150 | — | carte générale ? | — | 21200 |  |  |
| 21200 | `mr99i03` Inazuma Bus | arrivée | `22021200` | 30000 |  |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22020800`, `22028000`.

## Chapitre 3

Script de début `eve21030000`. 22 scènes, dont 21 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 30000 ou 0 | — | carte générale ? | — | 30100 |  |  |
| — | — | début du chapitre | `22030100` | 30150 |  |  |
| 30000–30449 | `mr10b05` Northern Ridge | zone (zone 214) | `22038100` |  |  |  |
| 30100 | `mr99i03` Inazuma Bus | arrivée | `22030100` | 30150 |  |  |
| 30150 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22030150` | 30170 |  | région 3, zone 39 |
| 30170 | `mr10b03` Snowy Street - East | arrivée | `22030170` | 30200 |  | région 3, zone 39 |
| 30200 | `mr10b03` Snowy Street - East | zone (zone 206) | `22030200` | 30300 |  |  |
| 30200 | `mr10b03` Snowy Street - East | parler (perso 1118) | `22038200` |  |  |  |
| 30300 | `mr10b03` Snowy Street - East | parler (perso 1118) | `22030300` | 30400 |  | zone 38 |
| 30400 | `mr10b05` Northern Ridge | zone (zone 209) | `22030400` | 30500 |  |  |
| 30500 | `mr10b05` Northern Ridge | zone (zone 214) | `22030500` | 30600 |  |  |
| 30600 | `mr10b08` Northern Ridge | arrivée | `22030600` | 30700 |  |  |
| 30700 | `mr10b02` Alpine - Pitch | arrivée | `22030700` | 30800 |  | zone 37 |
| 30800 | `mr10b01` Alpine - School | parler (perso 1549) | `22030800` | 30900 |  |  |
| 30900 | `mr10b01` Alpine - School | parler (perso 1549) | `22030800` | 30900 |  |  |
| 30900 | `mr10b01` Alpine - School | parler (perso 13) | `22030900` | 31000 |  |  |
| 31000 | `mr10b02` Alpine - Pitch | parler (perso 2329) | `22031000` | 31100 | 6 Alpine |  |
| 31100 | `mr10b05` Northern Ridge | parler (perso 2329) | `22031100` | 31200 | 500 Raimon | zone 14 |
| 31200 | `mr10b05` Northern Ridge | zone (zone 212) | `22031200` | 31300 |  |  |
| 31300 | `mr99i03` Inazuma Bus | parler (perso 15) | `22031300` | 31400 | 500 Raimon |  |
| 31400 | `mr10b05` Northern Ridge | zone (zone 209) | `22031400` | 31500 | 37 Agents |  |
| 31400 | `mr10b05` Northern Ridge | parler (perso 2281) | `22031400` | 31500 | 37 Agents |  |
| 31400 | `mr10b05` Northern Ridge | parler (perso 2329) | `22038000` |  |  |  |
| 31500 | `mr10b02` Alpine - Pitch | parler (perso 2110) | `22031500` | 40000 | 18 Gemini Storm |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22031250`.

## Chapitre 4

Script de début `eve21040000`. 17 scènes, dont 17 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 40000 | — | carte générale ? | — | 40100 |  |  |
| — | — | début du chapitre | `22040100` | 40150 |  |  |
| — | `mr11b04` Kyoto - East Street | parler (perso 1683) | `22040720` | 40800 |  |  |
| — | `mr11b03` Kyoto - Main Street | parler (perso 1717) | `22048100` |  |  |  |
| 40100 | `mr11b03` Kyoto - Main Street | arrivée | `22040100` | 40150 |  |  |
| 40100–40799 | `mr11b03` Kyoto - Main Street | zone (zone 229) | `22048100` |  |  |  |
| 40150 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22040150` | 40170 |  | région 4, zone 50 |
| 40170 | `mr11b03` Kyoto - Main Street | arrivée | `22040170` | 40200 |  | région 4, zone 50 |
| 40200 | `mr11b04` Kyoto - East Street | arrivée | `22040200` | 40300 | 38 Delinquents | zone 49 |
| 40200 | `mr11b04` Kyoto - East Street | parler (perso 2560) | `22040200` | 40300 | 38 Delinquents | zone 49 |
| 40300 | `mr11b02` Cloister | arrivée | `22040300` | 40400 |  |  |
| 40400 | `mr11b02` Cloister | parler (perso 2341) | `22040400` | 40500 | 7 Cloister |  |
| 40500 | `mr11b02` Cloister | parler (perso 14) | `22040500` | 40600 |  |  |
| 40500 | `mr11b02` Cloister | parler (perso 2341) | `22048000` |  |  |  |
| 40600 | `mr11b02` Cloister | parler (perso 2341) | `22040600` | 40700 |  |  |
| 40700 | `mr11b03` Kyoto - Main Street | arrivée | `22040700` | 40710 |  |  |
| 40710–40899 | `mr11b03` Kyoto - Main Street | parler (perso 1714) | `22040710` | 40800 |  |  |
| 40800 | `mr11b03` Kyoto - Main Street | parler (perso 1717) | `22040800` | 40900 |  |  |
| 40800 | `mr11b03` Kyoto - Main Street | zone (zone 229) | `22040800` | 40900 |  |  |
| 40900 | `mr11b01` Cloister Entrance | arrivée | `22040900` | 40950 |  |  |
| 40950 | `mr11b02` Cloister | arrivée | `22040950` | 41000 | 500 Raimon |  |
| 41000 | `mr11b02` Cloister | parler (perso 2121) | `22041000` | 50000 | 22 Epsilon |  |

## Chapitre 5

Script de début `eve21050000`. 17 scènes, dont 17 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 50000 | — | carte générale ? | — | 50100 |  |  |
| — | — | début du chapitre | `22050100` | 50110 |  |  |
| –50400 | `mr12b03` Ehime - West Street | parler (perso 1718) | `22058100` |  |  |  |
| 50100 | `mr12b05` Royal Academy Rdx. | arrivée | `22050100` | 50110 |  |  |
| 50110 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22050110` | 50200 |  | région 5, zone 62 |
| 50200 | `mr12b03` Ehime - West Street | arrivée | `22050200` | 50300 |  |  |
| 50300 | `mr12b03` Ehime - West Street | parler (perso 1713) | `22050300` | 50310 |  |  |
| 50310–50499 | `mr12b03` Ehime - West Street | parler (perso 1713) | `22050310` | 50400 |  |  |
| 50400–50499 | `mr12i03` Kool Kit | parler (perso 1735) | `22050400` | 50500 |  |  |
| 50500–50599 | `mr12i03` Kool Kit | parler (perso 1735) | `22050400` | 50500 |  |  |
| 50500 | `mr12b03` Ehime - West Street | parler (perso 1718) | `22050500` | 50600 | 39 Agents | zone 61 |
| 50600 | `mr12b06` Docks | arrivée | `22050600` | 50700 |  | zone 19 |
| 50600–50899 | `mr12b06` Docks | parler (perso 261) | `22058200` |  |  |  |
| 50700 | `mr03b01` Royal Academy | arrivée | `22050700` | 50800 |  |  |
| 50700–50899 | `mr12b06` Docks | zone (zone 230) | `22058200` |  |  |  |
| 50800 | `mr03i01` Royal Academy Gate | arrivée | `22050800` | 50900 |  |  |
| 50900 | `mr12b06` Docks | zone (zone 231) | `22050900` | 51000 | 40 Agents |  |
| 50900 | `mr12b06` Docks | parler (perso 261) | `22050900` | 51000 | 40 Agents |  |
| 50900 | `mr12b06` Docks | parler (perso 26) | `22058300` |  |  |  |
| 51000 | `mr12b06` Docks | parler (perso 2004) | `22051000` | 51100 |  |  |
| 51000 | `mr12b06` Docks | parler (perso 261) | `22058200` |  |  |  |
| 51100 | `mr12b05` Royal Academy Rdx. | arrivée | `22051100` | 51200 |  |  |
| 51200 | `mr12b05` Royal Academy Rdx. | parler | `22051200` | 60000 | 8 Royal Academy Rdx., 32 Royal Academy Rdx. |  |

## Chapitre 6

Script de début `eve21060000`. 36 scènes, dont 34 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 60000 | — | carte générale ? | — | 60100 |  |  |
| — | — | début du chapitre | `22060100` | 60200 |  |  |
| 60100 | `mr12b06` Docks | arrivée | `22060100` | 60200 |  |  |
| 60200 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22060200` | 60300 |  | région 6, zone 74 |
| 60300 | `mr13b04` Osaka | arrivée | `22060300` | 60350 |  |  |
| 60350 | `mr13b05` Shopping Area | parler (perso 1756) | `22060350` | 60400 |  | zone 73 |
| 60400 | `mr13b01` Entrance | arrivée | `22060400` | 60450 |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | parler (perso 15) | `22060450` | 60500 |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | parler (perso 13) | `22060460` | 60500 |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | parler (perso 14) | `22060470` | 60500 |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | parler (perso 2310) | `22060480` | 60500 |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | zone (zone 232) | `22069000` |  |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | zone (zone 233) | `22069100` |  |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | zone (zone 234) | `22069200` |  |  |  |
| 60450 | `mr13b02` Naniwa Land Plaza | zone (zone 235) | `22069300` |  |  |  |
| 60500–69999 | `mr13b02` Naniwa Land Plaza | parler (perso 1731) | `22060500` | 60700 |  |  |
| 60500–60799 | `mr13b02` Naniwa Land Plaza | zone (zone 217) | `22060600` | 60700 |  |  |
| 60500–60899 | `mr13b03` Naniwa Land Ride | parler (perso 1097) | `22068000` |  |  |  |
| 60500–60800 | `mr13b03` Naniwa Land Ride | parler (perso 13) | `22068010` |  |  |  |
| 60500–60800 | `mr13b03` Naniwa Land Ride | parler (perso 15) | `22068020` |  |  |  |
| 60500–60800 | `mr13b03` Naniwa Land Ride | parler (perso 14) | `22068030` |  |  |  |
| 60500–60800 | `mr13b03` Naniwa Land Ride | parler (perso 2310) | `22068040` |  |  |  |
| 60500–60899 | `mr13b02` Naniwa Land Plaza | parler (perso 2) | `22068100` |  |  |  |
| 60500–60899 | `mr13b02` Naniwa Land Plaza | parler (perso 2352) | `22068300` |  |  |  |
| 60500–60899 | `mr13b03` Naniwa Land Ride | parler (perso 1661) | `22068400` |  |  |  |
| 60500–60899 | `mr13b02` Naniwa Land Plaza | zone (zone 236) | `22069400` |  |  |  |
| 60700 | `mr13b03` Naniwa Land Ride | parler (perso 2329) | `22060700` | 60800 |  |  |
| 60800 | `mr13b02` Naniwa Land Plaza | parler (perso 5) | `22060800` | 60900 |  |  |
| 60900 | `mr13b02` Naniwa Land Plaza | parler (perso 2450) | `22060900` | 61000 / 60950 | 12 Triple C |  |
| 60950 | `mr13b02` Naniwa Land Plaza | parler (perso 2450) | `22060950` | 61000 |  |  |
| 61000 | `mr13b03` Naniwa Land Ride | parler (perso 2450) | `22061000` | 61050 |  |  |
| 61050 | `mr17d00` Training Facility | arrivée | `22061050` | 61100 |  |  |
| 61200 | `mr13b03` Naniwa Land Ride | parler (perso 15) | `22061200` | 61250 |  |  |
| 61200 | `mr17d00` Training Facility | parler (perso 13) | `22068800` |  |  |  |
| 61200 | `mr17d00` Training Facility | parler (perso 14) | `22068900` |  |  |  |
| 61250 | `mr13i04` Pancake Café | arrivée | `22061250` | 61300 |  |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22061300`, `22069500`.

## Chapitre 7

Script de début `eve21070000`. 13 scènes, dont 13 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 70000 | — | carte générale ? | — | 70100 |  |  |
| — | — | début du chapitre | `22070100` | 70150 |  |  |
| 70100 | `mr99b01` | arrivée | `22070100` | 70150 |  |  |
| 70150 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22070150` | 70200 |  | région 7, zone 86 |
| 70200 | `mr14b02` Downtown Fukuoka | arrivée | `22070200` | 70300 |  |  |
| 70300 | `mr14b02` Downtown Fukuoka | zone (zone 219) | `22070300` | 70310 |  |  |
| 70310 | `mr14b02` Downtown Fukuoka | parler (perso 2381) | `22070310` | 70350 |  | zone 85 |
| 70350 | `mr14b01` Fauxshore | arrivée | `22070350` | 70400 |  |  |
| 70400 | `mr14b01` Fauxshore | parler (perso 2390) | `22070400` | 70500 | 9 Fauxshore |  |
| 70500 | `mr14b03` Old Park | zone (zone 220) | `22070500` | 70600 |  |  |
| 70600 | `mr14b01` Fauxshore | arrivée | `22070600` | 70700 |  |  |
| 70700 | `mr14b01` Fauxshore | arrivée | `22070700` | 70750 | 500 Raimon |  |
| 70750 | `mr14b01` Fauxshore | arrivée | `22070750` | 70800 | 500 Raimon |  |
| 70800 | `mr14b01` Fauxshore | parler (perso 2150) | `22070800` | 70900 | 3 Genesis |  |
| 70900 | `mr99i03` Inazuma Bus | parler (perso 1301) | `22070900` | 80000 |  |  |

## Chapitre 8

Script de début `eve21080000`. 18 scènes, dont 17 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 80000 | — | carte générale ? | — | 80100 |  |  |
| — | — | début du chapitre | `22080100` | 80150 |  |  |
| 80100 | `mr15b03` Okinawa | arrivée | `22080100` | 80150 |  |  |
| 80150 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22080150` | 80200 |  | région 8, zone 98 |
| 80200 | `mr15b03` Okinawa | arrivée | `22080200` | 80250 |  |  |
| 80250 | `mr15b03` Okinawa | parler (perso 15) | `22080250` | 80300 | 500 Raimon | zone 97 |
| 80300 | `mr15b01` Mary Times | arrivée | `22080300` | 80400 |  |  |
| 80400 | `mr15b01` Mary Times | parler (perso 2404) | `22080400` | 80500 | 500 Raimon, 24 Mary Times, 10 Mary Times |  |
| 80500 | `mr15b03` Okinawa | arrivée | `22080500` | 80600 | 500 Raimon |  |
| 80600 | `mr99i03` Inazuma Bus | parler (perso 15) | `22080600` | 80700 |  |  |
| 80700 | `mr15b01` Mary Times | parler (perso 2404) | `22080700` | 80800 |  |  |
| 80800 | `mr15b03` Okinawa | arrivée | `22080800` | 80900 |  |  |
| 80900 | `mr15b03` Okinawa | parler (perso 2404) | `22080900` | 81000 |  |  |
| 81000 | `mr15b03` Okinawa | parler (perso 2404) | `22081000` | 81100 |  |  |
| 81100 | `mr15b01` Mary Times | parler (perso 1315) | `22081100` | 81250 |  |  |
| 81100 | `mr15b03` Okinawa | parler (perso 2407) | `22088000` |  |  |  |
| 81250 | `mr15i05` Lighthouse GF | arrivée | `22081250` | 81270 |  |  |
| 81270 | `mr15b01` Mary Times | parler (perso 1301) | `22081270` | 81300 | 4 Advanced Epsilon |  |
| 81300 | `mr15b01` Mary Times | parler (perso 2161) | `22081300` | 90000 | 25 Advanced Epsilon, 26 Advanced Epsilon |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22081200`.

## Chapitre 9

Script de début `eve21090000`. 35 scènes, dont 29 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 90000 | — | carte générale ? | — | 90100 |  |  |
| — | — | début du chapitre | `22090100` | 90200 |  |  |
| — | `mr16i10` Laboratory GF | zone (zone 304) | `22092000` |  |  |  |
| — | `mr16i13` Laboratory 1F | zone (zone 305) | `22092100` |  |  |  |
| — | `mr16i20` Laboratory 2F | zone (zone 306) | `22092200` |  |  |  |
| — | `mr16i33` Laboratory 3F | zone (zone 307) | `22092250` |  |  |  |
| 90100 | `mr16i06` Alius Academy Pitch | arrivée | `22090100` | 90200 |  |  |
| 90200 | `mr99i03` Inazuma Bus | parler (perso 1301) | `22090200` | 90300 |  |  |
| 90300 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22090250` |  |  |  |
| 90300 | `mr07b03` New Raimon | arrivée | `22090300` | 90350 |  |  |
| 90350 | `mr07b03` New Raimon | parler (perso 15) | `22500901` | 90400 | 500 Raimon |  |
| 90350 | `mr07b03` New Raimon | parler (perso 15) | `22510901` | 90400 | 500 Raimon |  |
| 90400 | `mr07b03` New Raimon | parler (perso 190) | `22090400` | 90700 | 33 Zeus |  |
| 90700 | `mr07b03` New Raimon | parler (perso 15) | `22090700` | 90800 |  |  |
| 90800 | `mr02b03` River Bank Pitch | parler (perso 271) | `22090800` |  |  |  |
| 91000 | `mr99i03` Inazuma Bus | arrivée | `22091000` | 91100 |  |  |
| 91100 | `mr99i03` Inazuma Bus | parler (perso 1301) | `22091100` | 91200 |  | région 9, zone 110 |
| 91200 | `mr16b01` Forest Entrance | arrivée | `22091200` | 91500 |  |  |
| 91500 | `mr16b01` Forest Entrance | parler (perso 2003) | `22091500` | 91700 |  |  |
| 91700 | `mr16b01` Forest Entrance | parler (perso 1301) | `22091700` | 91800 |  | zone 109 |
| 91800 | `mr16i07` Laboratory Car Park | arrivée | `22091800` | 92300 |  |  |
| 91900 † | `mr16i07` Laboratory Car Park | arrivée | `22091900` | 92300 |  |  |
| 92300 | `mr16i20` Laboratory 2F | zone (zone 309) | `22092300` | 92350 |  |  |
| 92350 | `mr16i05` Alius Crystal Room | arrivée | `22092350` | 92400 |  |  |
| 92400 | `mr16i05` Alius Crystal Room | parler (perso 2201) | `22092400` | 92430 | 13 Robot Guards |  |
| 92430 | `mr16i09` Alius Crystal Room | parler (perso 2004) | `22092430` | 92450 |  |  |
| 92430 | `mr16i05` Alius Crystal Room | parler (perso 15) | `22098000` |  |  |  |
| 92450 | `mr16i33` Laboratory 3F | zone (zone 243) | `22092450` | 92500 |  |  |
| 92500 | `mr16i06` Alius Academy Pitch | arrivée | `22092500` | 100000 | 500 Raimon, 23 Genesis |  |
| 92500 | `mr16i06` Alius Academy Pitch | parler (perso 2151) | `22092500` | 100000 | 500 Raimon, 23 Genesis |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22090500`, `22090600`, `22090900`, `22091300`, `22091400`, `22091600`.

## Chapitre 10

Script de début `eve21100000`. 24 scènes, dont 22 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 ou 100000 | — | carte générale ? | — | 100100 |  |  |
| — | — | début du chapitre | `22100100` | 100150 |  |  |
| 100100 | `mr16b01` Forest Entrance | arrivée | `22100100` | 100150 |  |  |
| 100150 | — | carte générale ? | — | 100200 |  |  |
| 100150 | `mr99i03` Inazuma Bus | parler (perso 1118) | `22100150` |  |  |  |
| 100200 | `mr99i03` Inazuma Bus | arrivée | `22100200` | 100300 |  |  |
| 100300 | `mr07b03` New Raimon | arrivée | `22100300` | 100310 |  |  |
| 100300–100399 | `mr01b07` Inazuma Hospital | zone (zone 239) | `22109000` |  |  |  |
| 100310 | `mr07b03` New Raimon | parler (perso 1601) | `22100310` | 100400 |  |  |
| 100400 | `mr01i29` Hospital Reception | arrivée | `22100400` | 100600 |  |  |
| 100600 | `mr02b04` River Bank | arrivée | `22100600` | 100700 |  |  |
| 100700 | `mr02b03` River Bank Pitch | parler (perso 1106) | `22100700` | 100710 |  |  |
| 100700–100899 | `mr02b03` River Bank Pitch | parler (perso 1674) | `22100710` | 100800 |  |  |
| 100710 | `mr02b03` River Bank Pitch | parler (perso 1106) | `22108000` |  |  |  |
| 100800 | `mr02b02` Tower | parler (perso 261) | `22100800` | 100900 |  |  |
| 100900 | `mr02b02` Tower | zone (zone 238) | `22100900` | 101000 | 42 Agents |  |
| 101000 | `mr99i03` Inazuma Bus | arrivée | `22101000` | 101050 |  |  |
| 101050– | `mr07b03` New Raimon | arrivée | `22101050` | 101100 |  |  |
| 101100– | `mr07b03` New Raimon | parler (perso 2481) | `22101100` | 101200 | 27 ??? |  |
| 101100– | `mr07b03` New Raimon | zone (zone 240) | `22109100` |  |  |  |
| 101200– | `mr07b03` New Raimon | parler (perso 2430) | `22101200` |  | 11 Dark Emperors |  |
| 101200– | `mr07b03` New Raimon | parler (perso 2431) | `22108100` |  |  |  |

Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : `22100500`, `22100910`.

## Chapitre 11

Script de début `eve21110000`. 14 scènes, dont 14 jouées par un déclencheur ou enchaînées par une autre scène.

| Étape | Carte(s) | Déclencheur | Scène | Étape suivante | Matchs lancés | Ouvre |
|---|---|---|---|---|---|---|
| 0 | — | carte générale ? | — | 110100 |  |  |
| — | — | début du chapitre | `22110100` | 110200 |  |  |
| — | `mr03i01` Royal Academy Gate | parler (perso 2090) | `22110900` |  | 43 Chaos |  |
| 100300 | `mr07b03` New Raimon | arrivée | `22100300` | 100310 |  |  |
| 100310 | `mr07b03` New Raimon | parler (perso 1601) | `22100310` | 100400 |  |  |
| 101050– | `mr07b03` New Raimon | arrivée | `22101050` | 101100 |  |  |
| 101100– | `mr07b03` New Raimon | parler (perso 2481) | `22101100` | 101200 | 27 ??? |  |
| 101100– | `mr07b03` New Raimon | zone (zone 240) | `22109100` |  |  |  |
| 101200– | `mr07b03` New Raimon | parler (perso 2430) | `22101200` |  | 11 Dark Emperors |  |
| 101200– | `mr07b03` New Raimon | parler (perso 2431) | `22108100` |  |  |  |
| 110100 | `mr99i03` Inazuma Bus | arrivée | `22110100` | 110200 |  |  |
| 110200– | `mr02b10` Warehouse | parler (perso 1711) | `22110200` | 110250 |  |  |
| 110250 | `mr16b01` Forest Entrance | parler (perso 2250) | `22501101` | 110300 |  |  |
| 110250 | `mr16b01` Forest Entrance | parler (perso 2250) | `22511101` | 110300 |  |  |
| 110300 | `mr16b40` Deep Forest Cave | arrivée | `22110300` | 110400 |  |  |
| 110400 | `mr16b40` Deep Forest Cave | parler (perso 2250) | `22501102` | 110900 | 20 Prominence |  |
| 110400 | `mr16b40` Deep Forest Cave | parler (perso 2250) | `22511102` | 110900 | 21 Diamond Dust |  |
| 110900 | `mr16b40` Deep Forest Cave | arrivée | `22111000` | 111000 |  |  |
| 111000– | `mr16b40` Deep Forest Cave | parler (perso 2181) | `22111100` |  | 14 Forest Team |  |

## Autres scripts `23xxxxxx`

1587 scripts hors chapitres (personnages des cartes : défis, recrues ? à voir). Matchs les plus lancés : 496 The Sharp Shooters ×187, 498 The Sharp Shooters ×105, 497 The Sharp Shooters ×81, 495 The Sharp Shooters ×21. Règlent l'étape : `23002517` (étape 20900).
