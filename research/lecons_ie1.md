# Leçons d'Inazuma Eleven 1 (à lire avant toute recherche)

IE1 (`~/Coding/ArchipelagoRom/InazumaEleven-Archipelago`) a le même moteur qu'IE2 (Level-5) : mêmes dossiers
`data_iz/`, mêmes scripts SSD, mêmes noms de fichiers (C1–C4 d'IE2). Ce document résume ce qui a marché, ce qui a
coûté du temps, et ce qu'il faut refaire ou éviter. Les numéros « C » et « D » renvoient au journal d'IE1,
`research/decisions.md` : y aller pour le détail.

Mis à jour le 2026-12-05 (issue #26) avec ce qu'IE1 a appris depuis : sa première vraie partie à plusieurs, la v0.9.1,
D51–D54, C71 et ses PR #105, #108, #109, #113, #114 (v0.10.0, issue #41).

**Les adresses d'IE1 ne valent pas pour IE2.** Elles indiquent seulement *quoi* chercher et *comment*. Toute donnée
reprise d'IE1 est une **hypothèse** tant qu'elle n'est pas revue dans la ROM ou en jeu d'IE2.

## 1. Lire la ROM (le plus rentable)

Outils : `ndspy` (fichiers, LZ10, code), `capstone` (désassemblage ARM), scripts d'IE1 repris ici (`ssd.py`,
`rom_find.py`, `rom_text.py`) et ceux d'IE1 à adapter au besoin (`extract_rom_data.py`, `map_boxes.py`,
`minimap.py`, `story_steps.py`, `build_world_data.py`). Skill `rom-explore`.

- **ARM9 compressé** : `ndspy.code.MainCodeFile(rom.arm9, 0x02000000, rom.arm9PostData).save(compress=False)`.
  Overlays : `rom.loadArm9Overlays()`, chacun `.save(compress=False)` (IE1 C5).
- **Scripts SSD** (IE1 C9, **même format dans IE2**, C3) :
  - paquets `.pkh` / `.pkb` : `eve` (événements), `evet` (leurs textes), `mch` (matchs) ;
  - IE1 : scripts de carte `mrXXyYY.mbld` / `.mdjd` séparés. IE2 : un paquet `mr_mbld.pkb`, non compressé en LZ10 ;
  - instruction = u16 n°, u16 taille, u16 opcode, u8 nombre d'arguments, types sur 4 bits (1 constante, 3 texte,
    4 saut, 5 variable locale, 6 globale), un s32 par argument ;
  - `0x3001` déclare une fonction (n° `0x20xx`), et l'opcode `0x20xx` l'appelle.
- **Commandes de script repérées dans IE1**. L'aiguillage des `0x40xx` est dans l'overlay 15 (`0x0214AE78` dans IE1),
  et son numéro de cas = opcode − 0x4001.

  | Opcode | Rôle (IE1) |
  |---|---|
  | `0x404B` / `0x404C` | donner un objet (objet, quantité) |
  | `0x409D` | compter un objet |
  | `0x40A5` | retirer un objet |
  | `0x2014` | « Vous obtenez : %s ! », puis don (ouverture de coffre, dons de l'histoire) |
  | `0x4020` | boîte de déclenchement (type, X, Y, Z, largeur, hauteur, profondeur, angle…) avant une porte ou un coffre |
  | `0x4021` | porte ou lien, 23 arguments dont le dernier est la clé ; coffre : `(4, n° dans la carte, 0, chapitre d'apparition)` |
  | `0x4027` | sortie vers une autre carte |
  | `0x4037` | repère de la mini-carte : (1, fichier, nom du lieu, décalage X, décalage Z, échelle X, échelle Z, ?) (C70) |
  | `0x7001` | écrire une variable (ex. 65573 = compteur d'étapes) |
  | `0x4047` | lancer un sous-script |

- **Coffres** (C6, C65). Le coffre n° n lit la case n − 1 de `treasurebox.dat` : 4 paires (u16 objet,
  u16 quantité). Les cartes les placent par les fiches de type 3 de `mrXXyYYobj.dat` (n° à +0x28). **Le chapitre
  d'apparition est dans le script de carte** (`0x4021 (4, …, chapitre)`). Dans IE1, 111 coffres sur 142 étaient
  d'abord dans la logique trop tôt, faute de l'avoir lu. Le lire **dès le départ**.
- **Noms officiels** (C17, C54, D23) :
  - `command.dat` + `command.STR` : techniques, cases de 32 octets ;
  - `item.dat` / `item.STR`, `unitbase.dat` / `.STR`, `team.pkb` ;
  - `JinmyakuData.dat` : étapes, u16 type, u16 n°, texte ;
  - les **noms des pièces** sont dans une table de l'ARM9 (C54), pas dans un fichier texte. Une pièce sans nom à
    l'écran a été relevée sur la mini-carte anglaise.
- **Texte FR** (C2) : ASCII + accents sur un octet `0xB1`–`0xCF` (Latin-1 minuscule décalé) + Shift-JIS.
  `rom_text.py` vient d'IE1 : le revérifier.
- **Mini-cartes** (C48) : `map2d/<carte>_mn.pac_`, LZ10, palette 16 couleurs, grille 32 × 32, dessins 8 × 8 en
  4 bits (`minimap.py render`). Les pastilles des coffres se placent par le repère `0x4037` et le centre de la boîte
  `0x4020` du coffre (C70). Les collisions `.bcd` ont des sommets en s16 × 16.
- **Fichiers de développement** laissés dans la ROM, très utiles :
  - `DEBUG_SCRIPT_LIST.txt` : scripts par chapitre ;
  - `EVENTINFO.TXT` : débuts de chapitre ;
  - `SCRIPTINFO.TXT` : techniques ;
  - `SCRIPTINFOMAP.TXT`, `INAZUMA.INI`.
- **Code ARM** : `rom_find.py arm <adresse> <n> [overlay]`, `callers`, `text`, `event`, `opcode`. Trouver une
  fonction par une constante ou un texte, puis la désassembler, a donné la plupart des adresses mémoire avant tout
  essai (inventaire C10, mini-matchs C67, repère de la mini-carte C70).

## 2. La mémoire (ce qu'il faut retrouver dans IE2)

Méthode : skill `ram-diff`. Toujours sur les états de Claude, jamais sur une partie de l'utilisateur.

| Quoi | Ce qu'IE1 a montré | Réf. IE1 |
|---|---|---|
| Inventaire | 1 octet par objet (n° 1–1023, plafond 99). **Écrire la quantité suffit** pour donner ou retirer n'importe quel objet : soin, clé, équipement, manuel | C10, C21, C44 |
| Coffres ouverts | 1 bit par coffre. Poser le bit vide le coffre (« C'est vide. ») | C28, C29 |
| Compteur des objets reçus | 4 octets libres à la fin de la table des coffres, **sauvegardés avec la partie** : le client y garde le nombre d'objets donnés, donc pas de doublon après un rechargement | C46 |
| Histoire | `StoryFlag` = chapitre × 1000 + étape. **Après la fin il revient en arrière** (10135) : l'objectif a été lu sur le compteur d'étapes (255), pas sur StoryFlag | C42, C43, D30 |
| Position du joueur | 3 × s32, deux copies. Les écrire **téléporte**. Mais une zone ou une sortie ne se déclenche **qu'en y entrant à pied, depuis l'extérieur** | C30, C32, C41 |
| En-tête de la cartouche | copie en mémoire à `0x027FFE00` : titre, code du jeu à +0x0C, révision à +0x1E. Sert au client à reconnaître la version | C46 |
| Carte en cours | texte `mrXXyYY` ; vide à l'écran titre, ce qui donne le test « une partie est chargée » | D35 |
| Version anglaise | **adresses EN = FR − 0x560** : toute la BSS est décalée, trouvé par les paramètres du module ARM9 (`0xDEC00621 0x2106C0DE`) puis vérifié en jeu. Dans IE2, l'ARM9 EN est plus court de 0x620 : chercher un décalage de ce genre | C51, C52 |
| Matchs | score et chrono en mémoire. Un match d'histoire finit sur un événement, pas au chrono : écrire 21-0 toutes les 100 images et choisir l'action de gauche des duels (`play.py win`) | C33, C38 |
| Défis (mini-matchs au hasard) | le jeu compte **tous** les mini-matchs gagnés, ceux de l'histoire aussi : le client retire ceux de l'histoire. Compteurs séparés : joués, gagnés, perdus, fuis | C61, C67, D47 |
| Scène en cours | deux valeurs, « scène occupée » et « étape de scène » (FR `0x020E093C`, `0x020E0950`) : (0, 0) quand on contrôle Mark, (1, 2) pendant un dialogue, un message de coffre, une cinématique ou un match. **Indispensable avant d'écrire le retour à l'écran titre** (§ 4 bis) | C71 |
| Recrues | 1 bit par joueur dans l'équipe | C43, C62 |
| Personnages | après la fin, Mark n'est plus le n° 0 du tableau des personnages | C68 |
| DeathLink | règles revues après la première partie et à la v0.10.0 : voir § 4 bis | C63, D44, D51–D54 |

## 3. Outils et pièges de la télécommande BizHawk

- `remote.lua` + `remote.py` : `read` / `write` en **offset Main RAM** (sans `02`), `trace.py` en **adresse DS**.
- États nommés : `save <nom>` / `load <nom>` (dossier `states/`). En faire un par étape de l'histoire (IE1 :
  `ch02_01_debut` … `ch10_13_apres_fin`), listés dans `ram_map.md`.
- `speed 800` pour accélérer.
- **BizHawk de recherche** (C36, C37, D29) :
  - **stylet détaché de la souris**, sinon le stylet piloté par Lua est écrasé par la souris ;
  - **horloge du DS fixée** : avec l'heure réelle, les états de plus d'un jour figeaient l'image.
- **« Sortez votre stylet ! »** (avant chaque match) attend un **glissé** vers le haut à droite :
  `swipe 60 170 200 40 15` (`play.py stylet`). Dans le BizHawk de recherche, la souris n'y fait rien : l'utilisateur
  s'est fait piéger en ouvrant ce BizHawk au lieu du sien.
- Nom de la partie : le clavier tactile ne répond pas, A et Start suffisent (C22).
- Portes en biais : appuyer sur A en diagonale (C41).
- Un état pris **au début d'un chapitre** ne mesure pas l'accès aux cartes : le jeu ramène Mark de force vers
  l'objectif (C47).
- Des scripts hors du script de chapitre changent aussi StoryFlag (C40). Écrire la valeur suivante permet de
  continuer.
- Certaines zones ne partent qu'en marchant dans un sens précis (C42) : `play.py exit`.
- BizHawk peut rester coincé dans Windows (C50) : plus aucun EmuHawk ne démarre, il faut redémarrer Windows. C'est à
  demander à l'utilisateur.
- `restart_research.ps1` ne ferme que les EmuHawk de Claude ; ne pas l'utiliser si d'autres EmuHawk de recherche
  tournent.
- **BizHawk nomme la SaveRAM d'après le jeu** (base de données), pas d'après le fichier : deux copies de la même ROM
  partagent la même sauvegarde.
- `winshot.ps1` capture une fenêtre sans la mettre au premier plan.
- **Jamais deux `remote.py` en même temps** : ils écrivent le même fichier d'ordres.
- `play.py kickoff` peut tourner très longtemps sur un écran inconnu : le lancer sous `timeout`.
- Écrire dans le tube d'entrée du client bloque si aucun client ne le lit.
- **Un état BizHawk contient la SaveRAM** : le charger remplace la sauvegarde du jeu. Copier la SaveRAM de recherche
  avant un essai réel.
- De vieux états peuvent faire planter BizHawk : ne pas les parcourir tous à l'aveugle.

## 4. Archipelago : ce qui a marché

- **Client** (D32) :
  - `items_handling = 0b111` ;
  - un coffre donne encore son objet d'origine, que le client reprend aussitôt ;
  - les objets reçus sont écrits dans l'inventaire, et leur nombre est gardé dans la sauvegarde (C46) ;
  - un coffre ouvert hors ligne est envoyé à la reconnexion ;
  - le client ne touche qu'aux lieux de la seed (`ctx.server_locations`) ;
  - il n'écrit rien tant que la carte lue n'a pas la forme `mrXXyYY`.
- **Clés des portes** (C27, D26) : le jeu les vérifie dans le sac à chaque passage, sans les consommer. Ce sont des
  objets de progression, et le client garde leur quantité égale au nombre reçu.
- **Plusieurs versions** (D35) : `ram.RELEASES = {code du jeu: adresses}`, choisies par l'en-tête lu en mémoire.
  Pour IE2 : 4 codes (`BEEP`, `BEBP`, `BEEF`, `BEBF`).
- **Fichier `.apie1`** (D50) : un `APProcedurePatch` vide (`procedure = []`) écrit à la génération, plus le
  `patch_suffix` du client. L'ouvrir copie la ROM après avoir vérifié son en-tête, lance BizHawk avec le connecteur
  et ouvre le BizHawk Client. Le faire **dès le jalon M4** (`.apie2`). Après la première partie :
  - le joueur veut seulement qu'il ouvre BizHawk, la ROM et le BizHawk Client. Il tape lui-même l'adresse de la
    room : **pas de connexion automatique** ;
  - une erreur « No handler for .apie1 » est apparue une fois, sans cause confirmée (sans doute un apworld installé
    plus vieux que le fichier). Essayer le fichier sur une vraie installation, avec le nouvel apworld en place ;
  - le double-clic sous Windows n'est pas vérifié : documenter « Open Patch » dans le Launcher.
- **Logique fine par lieu dès le départ** :
  - chapitre d'apparition de chaque coffre (C65) ;
  - clés ;
  - passants qui bloquent une zone : la galerie d'IE1 n'était ouverte qu'au milieu du chapitre 6 (C66), ce que
    l'explorateur `crawl.py` ne voyait pas ;
  - lieux que seule l'histoire visite : exclus.
  Le world et le pack PopTracker partagent la même logique.
- **Ne jamais bloquer le départ** : assez de lieux en sphère 1, et les objets indispensables tôt.
- **Retours de la première partie** :
  - au début, le pool semblait « que des soins », et les techniques ne sont venues que plus tard : vérifier la part
    d'objets utiles dans le pool d'IE2 ;
  - les blocages (soft locks) inquiètent les joueurs : savoir les expliquer, et garder une logique stricte par lieu ;
  - « Continuer » sur une sauvegarde finie envoie tout d'un coup : dire aux joueurs de commencer une **nouvelle
    partie**.
- **Options ajoutées dans IE1**, à prévoir dans l'étude de faisabilité :
  - fins au choix (`chapter`, `royal_academy`, `zeus`, `inazuma_08`) ;
  - matchs amicaux ;
  - paliers de Défis gagnés ;
  - paliers de recrues ;
  - recrues spéciales ;
  - techniques de l'histoire bloquées jusqu'à leur réception ;
  - DeathLink ;
  - coffres d'après la fin.
- **Noms** : noms officiels de la ROM anglaise (D23, D37).
- **Pack PopTracker** (D34, D49) :
  - une fiche par pièce, avec la mini-carte et une pastille sur chaque coffre ;
  - les mini-cartes viennent de la ROM, donc ne vont jamais dans Git : le pack de la CI a des cases grises, et
    `tools/release_pack.sh` met celui des versions stables avec les mini-cartes (IE2 D49, IE1 D65) ; pixels dans `tools/poptracker_pins.json` ;
  - clés en objets « progressive » à une étape qui bouclent, pour qu'un clic gauche allume et éteigne ;
  - le client envoie le chapitre et la carte en cours au data storage.
- **Outils** à reprendre d'IE1 :
  - `tools/mass_seeds.py` : des centaines de seeds, aussi en CI ;
  - `tools/live_test.sh` : serveur dans WSL, client Windows ;
  - `tools/friend.py` : faux 2e joueur DeathLink ;
  - `tools/build_poptracker.py`.
- **Partie à plusieurs** : l'utilisateur joue avec des amis, et c'est souvent un ami qui génère. Les apworlds vont
  dans `custom_worlds`, les YAML dans `Players`. On lance Generate, puis le zip va sur archipelago.gg/uploads, puis
  Create New Room. Le site héberge sans problème les jeux « maison ».

## 4 bis. DeathLink (règles choisies par l'utilisateur, pièges trouvés)

Règles depuis la **v0.10.0 d'IE1** (D54), reprises pour IE2 (D32 d'IE2, issue #41). Modèle : `death.py` et `client.py`
(`handle_death_link`, `take_points`) d'IE1.

- **Toute défaite envoie une mort** : matchs avec ou sans Game Over, matchs amicaux et Défis. L'utilisateur veut la
  tension.
- **Ne compte pas** : la fuite, et les défaites que l'histoire impose. Les tirs au but perdus ne sont toujours pas
  vus dans IE1.
- **Mort reçue pendant un match** : forcer **0-40**, réécrit jusqu'à la fin. Un but d'écart ne suffisait pas : la
  2e mi-temps avait encore 15–20 s de temps additionnel pour égaliser.
- **Mort reçue hors match** : option `death_link_penalty`.
  - `points` (défaut) : perdre **20 % des deux compteurs de points, arrondi au-dessus**
    (`total - (total + 4) // 5`). Dans IE2 : Prestige et Amitié. Le retour au titre était jugé trop violent, le jeu se
    sauvegardant partout.
  - `title_screen` : retour à l'écran titre (dernière sauvegarde).
  - Une seed générée avant l'option n'a pas de valeur dans `slot_data` : la traiter comme `points`.
- **Mort reçue à l'écran titre** : abandonnée.
- **Les points se retirent tout de suite, même pendant un dialogue** (essayé : le dialogue continue). L'écriture est
  gardée par la carte en cours et les deux valeurs de points ; si la garde échoue, la mort reste en attente.
- **Prévenir le joueur** avec `bizhawk.display_message` et le journal du client. Message **court** : BizHawk coupe à la
  largeur de la fenêtre (environ 48 caractères pour 528 px) et l'affiche environ 2 s.
- **Retour au titre seulement : attendre qu'aucune scène ne tourne.** Le demander pendant une scène fige le jeu (le
  texte reste, A ne fait plus rien). Vérifier les deux valeurs de « scène en cours » (§ 2). **Trouver ces valeurs dans
  IE2 avant d'écrire le retour à l'écran titre.**
- **Client relancé pendant une défaite forcée** : le nouveau client renvoyait la mort. Si la toute première lecture est
  déjà en match à 0-40 exactement, la défaite est forcée (test `test_client_restarted_during_a_forced_loss`).
- **Trous connus d'IE1, non corrigés** : sur l'écran Fuir / Commencer, fuir après une mort reçue ne coûte rien ; avec
  0 point une mort ne coûte rien ; recharger la sauvegarde annule la perte de points.
- **Défaites aux Défis** : lues quand le compteur « Défis perdus » monte. Le compteur des fuites est à part.
- **Certains mini-jeux de tir de l'histoire comptent comme Défis perdus.** On les reconnaît par la paire (étape de
  l'histoire, adversaire), lue **pendant** le tir, car l'histoire avance juste après.
- **Défaites imposées** : reconnues par des plages d'étapes. Le jeu peut poser l'étape **avant** le coup d'envoi
  (Zeus se joue à 10270, pas à 10269) : lire la valeur en jeu, ne pas la déduire des scripts.
- Mort reçue pendant que le jeu sauvegarde : essayé à plusieurs moments, la sauvegarde était l'ancienne ou la
  nouvelle, jamais abîmée.
- Pièges des essais : un `press A` d'une image est ignoré par les dialogues (utiliser `press A 8`, et faire un essai
  témoin sans mort) ; `remote.py write` veut des octets séparés par des espaces ; les captures du client ne montrent pas
  les messages de BizHawk (capturer la fenêtre).
- États pour les essais : un au milieu d'un dialogue, un avec le contrôle libre, un sur l'écran d'un Défi (Fuir /
  Commencer).

## 5. Ce qui a coûté du temps (à ne pas refaire)

1. Essayer le stylet Lua avant d'avoir détaché la souris dans la config du BizHawk de recherche (C34 → C37).
2. Des états de sauvegarde avec l'heure réelle : figés deux jours plus tard (C36). Horloge fixe dès le départ.
3. Logique par chapitre de zone au lieu du chapitre de chaque coffre (C65) : 111 coffres trop tôt.
4. Adresses de la version anglaise découvertes tard (C51) : chercher le décalage **dès le jalon M2**, sur les deux
   versions.
5. Lancer un essai réel sans vérifier qu'un BizHawk Client ou un Launcher de l'utilisateur était encore ouvert.
   Vérifier **à chaque essai** : un accord donné plus tôt ne vaut pas pour la suite.
6. Points du tracker en rangée sous la mini-carte au lieu d'être sur la carte : l'utilisateur voulait comme dans
   AotS (D49). Placer les points **dès la première version du pack**.
7. Clés « toggle » de PopTracker : on ne pouvait les éteindre qu'au clic droit (D49).
8. Le `README` disait « rien n'est jouable » bien après la v0.5 : le tenir à jour.
9. Des tests unitaires passaient alors que les règles du DeathLink étaient fausses : la 1re mi-temps contre Zeus et
   plusieurs tirs de l'histoire auraient envoyé une mort. Seul le jeu des vrais cas, avec le client et un faux
   2e joueur (`tools/friend.py`), l'a montré.
