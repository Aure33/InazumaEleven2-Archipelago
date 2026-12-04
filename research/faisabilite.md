# Étude de faisabilité : lieux, objets, objectif, Firestorm / Blizzard

Date : 2026-12-04 (issue #3). Tout ce qui est marqué **ROM** a été lu dans les copies de Claude (`ndspy`),
d'abord Firestorm anglais (`BEEP`), puis comparé à Blizzard anglais (`BEBP`). Rien n'est encore vérifié en jeu.
Ce qui vient de mes souvenirs du jeu ou d'IE1 est marqué **hypothèse**.

Contrainte, la même qu'IE1 : **pas de patch de la ROM**. Le client lit et écrit la mémoire : il voit presque tout,
donne des objets facilement, mais **ne peut pas empêcher** le jeu de faire quelque chose (ouvrir une porte, lancer
un match). Il peut seulement reprendre ou effacer après coup.

## 1. Ce que la ROM contient (faits)

| Donnée | Nombre | Source (ROM) |
|---|---|---|
| Objets nommés | 9 soins, 5 « notes » + 34 objets clés, **273 manuels de techniques**, 79 maillots, 81 crampons, 51 gants, 30 bracelets, 13 pendentifs, 33 formations (23 offensives `F-`, 10 défensives `B-`), 2 sortes de points (512 amitié, 513 prestige) | `logic/en/item.dat` (fiches de 48 octets, catégorie à l'octet 33, comme IE1) |
| Coffres | table de 1 024 cases, **182 avec un objet** ; **164 posés sur une carte** (avec contenu), 18 (n° 921–993) sur aucune carte connue, 2 posés mais vides (71, 72) | `script/treasurebox.dat` (format d'IE1) + `script/mrobj.pkb` (fiches de type 3) |
| Contenu des coffres | 78 soins, 41 équipements, 33 lots de points, 33 manuels, 6 formations, **3 cartes magnétiques** (niveaux 1, 2, 4) ; 12 coffres ont plusieurs objets | idem |
| Coffres par région | Inazuma 53, forêt du Fuji + institut 38, Hokkaido 16, Nara 12, Okinawa 11, Kyoto 10, Osaka 10, Ehime 7, Fukuoka 7 ; 24 coffres sont posés sur plusieurs cartes (variantes du soir, par exemple) | carte du coffre |
| Matchs | 374 fiches : **1–15** les matchs principaux de l'histoire (Gemini Storm, Epsilon, Genesis, Epsilon Plus, Secret Service, Alpine, Cloister, Royal Academy Redux, Fauxshore, Mary Times, Dark Emperors, Triple C, Robot Guards, Forest Team, Young Inazuma) ; **16–44** des matchs secondaires (revanches, mini-matchs, Prominence n° 20, Diamond Dust n° 21, Chaos n° 43, The Nakata Allstars…) ; **51–88** 38 revanches (anciennes équipes d'IE1 et d'IE2) ; **101–281** 182 matchs de rencontre (170 équipes) ; **350–495** 68 équipes spéciales (Inazuma 08, Team Blaze, New Genesis…) | `logic/games.dat` (fiches de 48 octets, u16 n° 0 = équipe), noms dans `logic/en/team.pkb` (fiches de 320 octets) |
| Réseau de relations (« Jinmyaku ») | **44 recrues** (« Jimmy Mach joined your team! ») avec leur consigne (27 « Scout X in Y », 17 « Recruit X from Z »), **9 fins de chapitre** (« Chapter 2 completed! » … 10) | `logic/en/JinmyakuData.dat` (format différent d'IE1 : carte de nœuds reliés) |
| Défis | 11 conditions (« que des joueurs Air », « que des filles », « niveau < 35 », « sans technique de tir »…) | `logic/en/ClearCondition.dat` |
| Chapitres | **11** (33, 21, 20, 16, 17, 37, 13, 17, 24, 19 et 31 scènes) | `DEBUG_SCRIPT_LIST.txt`, `EVENTINFO.TXT` |
| Joueurs | 2 400 fiches, 1 999 nommées (1 912 noms différents) | `logic/en/unitbase.dat` (fiches de 96 octets) |
| Dons de l'histoire | une douzaine : Moonsault, Megaton Head, Inazuma Drop, Promise pendant, 5 objets clés de quête, et un lot de 11 manuels contre les Old pin badges ; les débuts de chapitre redonnent maillot et gants de Raimon (sans intérêt) | scripts `eve` : fonctions locales qui appellent `0x404B` (donner) avec le n° en paramètre, comme IE1 C11 |

Cartes : le n° d'une carte dans les paquets (`mrobj`, `mr_mbld`, `mr_mdjd`) est son code écrit en base 36 : `mr01b07`
= (1 × 36 + « b ») × 100 + 7 = 4707. Régions (`SCRIPTINFOMAP.TXT`) : `mr01`–`mr08` Inazuma, `mr09` Nara,
`mr10` Hokkaido, `mr11` Kyoto, `mr12` Ehime, `mr13` Osaka, `mr14` Fukuoka, `mr15` Okinawa, `mr16` forêt du Fuji
et institut de l'Académie Alius, `mr18` caravane, `mr99` Diète.

## 2. Ce qui change par rapport à IE1

1. **Le chapitre d'apparition d'un coffre n'est plus dans le script de carte** : dans IE2, le 4e argument du
   `0x4021` d'un coffre vaut toujours 1. Il faudra donc dater chaque coffre par **la carte et le moment où on peut
   y aller** (issue #7). C'est la leçon n° 3 d'IE1 : à faire dès le départ.
2. **Le voyage en caravane** : on change de région par la caravane. **Question n° 1 de la recherche en jeu** :
   peut-on revenir dans une région déjà visitée ? Si non, ses coffres seraient manqués pour toujours, ce qu'un
   randomizer ne doit jamais permettre (hypothèse : on peut revenir, au moins après la fin).
3. **La forêt du Fuji existe en deux versions** : « histoire » (B-01 à B-18, 8 coffres) et « après la fin »
   (B-01 à B-20 + carte du boss, 11 coffres). L'institut (19 coffres) a 4 portes à **cartes magnétiques**.
4. **Peu d'objets clés servent vraiment** : sur 34, 23 sont des restes d'IE1 (clés des clubs, du dojo, du
   gymnase…) jamais utilisés par les scripts d'IE2.

Ordre d'ouverture des régions sur la carte du Japon, d'après les scènes qui les ouvrent (#7, C24) : Tokyo et
Nara (ch. 2), Hokkaido (3), Kyoto (4), Ehime (5), Osaka (6), Fukuoka (7), Okinawa (8), forêt du Fuji et institut
(9). Au ch. 1, on circule dans Inazuma par la carte de Tokyo, dont les zones s'ajoutent une à une.

## 3. Lieux possibles

| Idée | Nombre | Faisabilité | Avis |
|---|---|---|---|
| **Coffres** | 164 (+ 18 à situer) | Haute : même méthode qu'IE1 (bit du coffre, reprise de l'objet d'origine) | **Oui, v1** |
| **Matchs de l'histoire** gagnés | 15 principaux + une partie des 29 secondaires (environ 25–30 en tout, sans les doublons ni les défaites voulues par l'histoire) | Haute (étape d'histoire, comme IE1 D33) | **Oui, v1** |
| **Fins de chapitre** | 9 | Haute | **Oui, v1** |
| **Dons de l'histoire** | ~12 | Haute (objet reçu, puis repris) | **Oui, v1** |
| **Recrues du réseau** | 44 | Moyenne : bit du joueur dans l'équipe (IE1 C43) ; ce sont des quêtes secondaires, dont le coût (points de prestige, niveau) reste à voir | **Option** (comme IE1 `special_recruits`) |
| **Revanches et équipes spéciales** | 38 + 68 | Moyenne : surtout après la fin | **Option** (avec une fin « après-jeu ») |
| **Défis** (conditions) | 11 conditions | Moyenne | **Option**, en paliers comme IE1 D41 |
| **Équipes de rencontre** battues | 170 | Faible pour l'instant : il faut savoir si le jeu garde la trace d'une équipe battue ; **29 cases changent entre Firestorm et Blizzard** | **Plus tard** |
| **Recrutement libre** | ~1 900 joueurs | Détecter : facile ; liste et conditions : longues | **Option, en paliers** (comme IE1 D42) |

Total v1 (lignes « Oui ») : **environ 215 lieux** (164 + ~28 + 9 + ~12), autant qu'IE1.

## 4. Objets possibles

| Idée | Faisabilité | Avis |
|---|---|---|
| Soins, points d'amitié et de prestige | Haute (écrire la quantité, IE1 C44) | **Filler** |
| Équipement, manuels, formations | Haute | **Utile** |
| **Cartes magnétiques niveaux 1–4** | Haute : les 4 portes de l'institut les comptent dans le sac (`0x409D`) sans les retirer, comme les clés d'IE1 (C27) | **Progression** |
| **Secret warehouse key, Lighthouse room key** | Haute : les 2 seules portes à clé (2 et 4 coffres), clés vendues au G-Mart de la gare (C20) ; le client annule l'achat en gardant la quantité reçue | **Progression** (D16) |
| Objets de quête (Deer crackers, Cloister Strip, Memory boots, Mystery pendant, Secret Scrapbook, Shadow lizard, Old pin badge) | Étudiés au #6 (C23) : aucun ne règle un accès | Laissés à l'histoire (D16) |
| Techniques de l'histoire bloquées jusqu'à leur réception | Moyenne (IE1 D38, expérimental) | **Option** |
| Pièges | Moyenne | Plus tard |

**Le problème de la progression reste celui d'IE1** : l'histoire avance seule, et seules 4 cartes magnétiques sont
de vraies clés dans l'histoire (plus 2 clés de porte annexes, C20). Le world reste jouable et utile (on reçoit des manuels et de l'équipement des autres
mondes), mais les autres joueurs attendront rarement un objet d'IE2. Les pistes pour plus de progression (options,
après la v1) : techniques bloquées, recrues reçues comme objets, fins plus longues.

## 5. Objectif

| Option | Pour | Contre |
|---|---|---|
| **Battre les Dark Emperors** (fin de l'histoire, fin du ch. 10, trouvé au #8 : D18 ; Genesis finit le ch. 9) | Clair, comme IE1 | Ignore l'après-jeu (ch. 11) |
| Fin d'un chapitre au choix (comme IE1 `goal: chapter`) | Parties plus courtes | — |
| Après-jeu (forêt « après la fin », équipes spéciales) | Long | Recherche en plus |

Recommandation : **fin de l'histoire** par défaut, et l'option « chapitre » dès la v1 (déjà faite dans IE1).

## 6. Firestorm et Blizzard

Les deux ROM ont **les mêmes scripts, coffres, objets, matchs, boutiques et réseau** (fichiers identiques octet pour
octet). Ce qui change (ROM) :

| Différence | Firestorm | Blizzard | Effet sur le world |
|---|---|---|---|
| Match secondaire | n° 20 **Prominence** | n° 21 **Diamond Dust** | un seul lieu, au nom propre à la version |
| Match d'entraînement (`PracticeGame3`) | Prominence (équipe 47) | Diamond Dust (48) | idem, s'il devient un lieu |
| Contenu de 10 coffres (C16, trouvé au #5) | paire 0 de la case | paire 1 (Titanium bracelet, Earthquake, Tsunami Wall…) | objet d'origine propre à la version ; les deux objets existent dans les deux ROM |
| Classeur (`BinderData_F` / `_B`) | Prominence | Diamond Dust | recrues exclusives (hypothèse : Torch / Gazelle) |
| Rencontres (`rpgencountf` / `b`) | 29 cases sur ~180 changent d'équipe | | seulement pour une option « équipes de rencontre » |
| Code | ARM9 : environ 10 octets ; overlay 14 : 5 octets | | sans doute les tests de `IZ_TYPE` ; mêmes adresses mémoire ? (hypothèse, jalon M2) |
| Images de fin, 4 vidéos | | | aucun |

**Conséquence** : un seul world, une seule logique. La v1 n'a besoin de la version que pour **un nom de lieu**. Deux
façons de faire :
- **A. Option `version` dans le YAML** (D3) : noms exacts, le client refuse une ROM de l'autre version.
- **B. World sans option de version** : le lieu s'appelle par exemple « Exclusive Match (Prominence / Diamond
  Dust) », le client accepte les 4 ROM. Avantage : l'ami qui génère n'a pas à savoir quelle version chacun joue.

Ma recommandation : **B** pour la v1, et une option `version` seulement si une option ajoute du contenu propre à
une version (équipes de rencontre).

## 7. Proposition pour la v1 (validée le 2026-12-04, D10–D13)

- **Lieux (~215)** : coffres, matchs de l'histoire gagnés, fins de chapitre, dons de l'histoire.
- **Objets** : les objets d'origine de ces lieux. Soins et points en filler ; équipement, manuels et formations en
  utile ; cartes magnétiques (et objets de quête vérifiés par le jeu) en progression.
- **Objectif** : fin de l'histoire, ou fin d'un chapitre au choix.
- **Firestorm / Blizzard** : un world commun, sans option de version (B).
- **Options après la v1** (jalon M7), à choisir plus tard : recrues du réseau, recrutement en paliers, défis en
  paliers, revanches et équipes spéciales (avec une fin « après-jeu »), techniques bloquées, DeathLink, équipes de
  rencontre.

## 8. Recherches à faire en premier

Dans la ROM (jalon M1) :
1. ~~Situer les 18 coffres n° 921–993 et les 4 cartes à coffres sans script~~ : fait au #5, coffres inutilisés et
   cartes restes (C18) ; `dgntreasure.dat` = butin tiré au hasard du centre d'entraînement.
2. ~~Dater chaque carte~~ : fait au #7 par le graphe des cartes et les ouvertures de zones (C24, C25) ; 38 cartes
   hors du graphe gardent l'estimation C17. Écarts à vérifier en jeu (D17).
3. ~~Matchs de l'histoire dans l'ordre, fin de l'histoire~~ : fait au #8, [story_flow.md](story_flow.md) (C26, C27,
   D18) ; les défaites voulues restent à voir en jeu.
4. ~~Objets de quête et portes (#6)~~ : fait, C20–C23 ; reste à trouver en jeu la source de la Level 3 card key
   et de l'Old pin badge (C21).

En jeu (jalon M2) :
1. **Peut-on revenir dans une région déjà visitée ?** (décide si des coffres peuvent être manqués).
2. Bit d'un coffre, inventaire, étape d'histoire, compteur libre sauvegardé (comme IE1).
   Source de la Level 3 card key ; barrières de l'institut (C22) ; clés du G-Mart de la gare (C20).
3. Chapitres de C25 qui changent C17 (tour, rivière, hôpital), entrée du phare et du centre d'entraînement,
   drapeaux de région et de zone en mémoire (D17).
3. Mêmes adresses dans Firestorm et Blizzard ? Décalage du français ?
