# Journal des décisions

Format : numéro — décision ou constat — raison. Les plus récentes en bas. « D » = décision, « C » = constat.
Les numéros d'IE1 sont cités « IE1 Cn » (journal `~/Coding/ArchipelagoRom/InazumaEleven-Archipelago/research/decisions.md`).

## 2026-12-04 — Cadrage et gestion de projet (issue #1)

| # | Décision / constat | Raison |
|---|---|---|
| C1 | **4 ROM européennes**, révision 0 : Firestorm EN `BEEP`, Blizzard EN `BEBP`, Tempête de Feu FR `BEEF`, Tempête de Glace FR `BEBF` ; titre interne `INAZUMA11` comme IE1 ; empreintes dans [etude_rom.md](etude_rom.md) | Lecture des ROM de l'utilisateur, copiées dans `ie2_research\` |
| C2 | **Firestorm et Blizzard ont les mêmes 1 309 fichiers**, sauf `INAZUMA.INI` (`IZ_TYPE=0` Fire, `1` Blizzard), `ROM_TIME.TXT`, 4 vidéos et 34 images de fin ; les données propres à chaque version sont en paires `B` / `F` dans les deux ROM (`PracticeData`, `PracticeGame0–4`, `BinderData_`, `rpgencount`). Code : ARM7 identique, ARM9 de même taille avec environ 2 000 octets différents, overlay 14 différent. Anglais / français : dossiers `en/` / `fr/`, ARM9 FR plus long de 0x620 octets | Comparaison des fichiers et du code décompressé (ndspy) |
| C3 | **Les scripts SSD ont le format d'IE1** : `ssd.py` lit les 3 472 scripts de `script/en/eve.pkb` sans erreur ; commandes d'IE1 présentes (`0x4037` 3 148 fois, `0x4020` 2 776, `0x404B` 2 469). Débuts de chapitre `eve21010000` … `eve21110000` (11 chapitres, `EVENTINFO.TXT`). Scripts de carte dans `script/en/mr_mbld.pkb` (non compressé en LZ10) | Lecture de la ROM |
| C4 | `treasurebox.dat` : 16 400 octets = 1 025 cases de 16 octets, la taille d'une case à 4 paires (objet, quantité) d'IE1 — à vérifier | Lecture de la ROM |
| D1 | **Les deux versions en même temps**, dans **un seul world**. La recherche se fait sur **Firestorm anglais** (`fire_en`) ; chaque constat est revu sur Blizzard anglais, puis sur le français | C2 : presque tout est commun, donc faire une version puis l'autre referait deux fois le même travail ; l'utilisateur veut l'anglais d'abord |
| D2 | Archipelago **0.6.8**, BizHawk 2.11.1 (cœur melonDS), client BizHawk générique, **ROM non modifiée** ; fichier de lancement `.apie2` (patch vide, comme IE1 D50) dès le jalon M4 | Même environnement qu'IE1, qui a marché ; le fichier de lancement a été demandé par l'utilisateur |
| D3 | Dossier du world `worlds/inazuma_eleven_2`, nom du jeu **`Inazuma Eleven 2`**. La version jouée sera une option du YAML (`version: firestorm / blizzard`), et le client refusera une ROM d'une autre version. **À confirmer** par l'étude de faisabilité, quand on connaîtra les différences de contenu | Un seul world : moins de code, une seule logique ; seuls les lieux propres à une version changent |
| D4 | Gestion de projet **identique à IE1** (IE1 D10–D18) : une issue → une branche `<type>/<n>-<slug>` → une PR « Closes #n », squash, fusion par Claude quand les tests sont verts ; kanban n° 4 ; anglais pour GitHub, français pour `research/` et `CLAUDE.md` ; labels d'IE1, plus `version: both` / `version: specific` | Méthode jugée très productive par l'utilisateur sur IE1 |
| D5 | Releases : pré-version `dev` à chaque push sur `main` (dès que le world existe), versions stables par tag `vX.Y.Z` = `world_version` ; `0.x` jusqu'à la première partie à plusieurs, puis `1.0.0` | Comme IE1 (D15, D16) |
| D6 | Jalons (voir `ROADMAP.md`) : M0 gestion de projet ; M1 données de la ROM (dont l'étude de faisabilité) ; M2 carte mémoire (dont le décalage EN / FR) ; M3 world minimal ; M4 client minimal + `.apie2` ; M5 toute l'histoire ; M6 pack PopTracker (points sur les mini-cartes dès le départ) ; M7 options ; M8 première partie à plusieurs (1.0.0) | Ordre d'IE1 corrigé par ses leçons ([lecons_ie1.md](lecons_ie1.md) §5) |
| D7 | Outils de recherche repris d'IE1 tels quels (`remote.lua`, `remote.py`, `ram_diff.py`, `trace.lua`, `trace.py`, `ssd.py`, `rom_find.py`, `rom_text.py`, `restart_research.ps1`, `winshot.ps1`) avec les chemins `ie2_research` ; `paths.py` connaît les 4 ROM (`IE2_ROM`). Les outils propres aux adresses d'IE1 (`where.py`, `play.py`, `open_chests.py`, `crawl.py`…) seront repris quand les adresses d'IE2 seront connues | Ne pas réécrire ce qui marche ; ne pas emporter d'adresses fausses |
| D8 | Périmètre (lieux, objets, objectif, options) **pas encore décidé** : l'étude de faisabilité (#3) le propose, l'utilisateur le valide, comme pour IE1 | Décision de l'utilisateur |

## 2026-12-04 — Vérification Discord (issue #2)

| # | Décision / constat | Raison |
|---|---|---|
| C5 | **Personne d'autre ne fait Inazuma Eleven 2** pour Archipelago | Vérifié par l'utilisateur |
| D9 | Partir du principe qu'**aucun jeu Inazuma Eleven n'existe dans Archipelago** ; l'utilisateur vérifie toujours le Discord avant de commencer un jeu : ne plus le lui demander | Consigne de l'utilisateur |


## 2026-12-04 — Étude de faisabilité (issue #3)

Détail et chiffres : [faisabilite.md](faisabilite.md). Tout est lu dans la ROM (Firestorm EN, comparé à Blizzard EN).

| # | Décision / constat | Raison |
|---|---|---|
| C6 | **Coffres** : `treasurebox.dat` a le format d'IE1 (u32 nombre = 1 024, 12 octets, cases de 16 octets = 4 × (objet, quantité)) ; **182 cases non vides**, dont **164 posées sur une carte** par les fiches de type 3 de `script/mrobj.pkb` (fiches de 56 octets, n° de coffre à +0x28, comme IE1). 18 coffres (921–993) ne sont sur aucune carte connue ; 2 coffres posés sont vides (71, 72) | Lecture de la ROM |
| C7 | **N° des cartes dans les paquets** (`mrobj`, `mr_mbld`, `mr_mdjd`, non compressés : u32 n°, u32 position, u32 taille dès `0x30`) = (XX × 36 + lettre en base 36) × 100 + YY ; ex. 4707 = `mr01b07`, 37101 = `mr10b01` | Correspondance vérifiée sur les 210 scripts de carte et `SCRIPTINFOMAP.TXT` |
| C8 | **Le chapitre d'apparition d'un coffre n'est pas dans le script de carte** : le `0x4021 (4, n° dans la carte, 0, x)` qui suit sa boîte a toujours x = 1 (IE1 : le chapitre). Il faudra dater les coffres par l'accès à leur carte | Lecture des 164 coffres |
| C9 | **Objets** : `item.dat` a le format d'IE1 (48 octets, catégorie à l'octet 33) ; 273 manuels, 254 équipements, 33 formations, 34 objets clés dont 23 restes d'IE1 jamais utilisés par les scripts d'IE2. Les scripts **comptent** (`0x409D`) les cartes magnétiques 1–4 (portes de l'institut, scènes `22092000`–`22092250`), la Secret warehouse key, le Shadow lizard et l'Old pin badge ; ils **retirent** (`0x40A5`) Memory boots et Mystery pendant. `0x404B` donne toujours un objet, appelé par des fonctions locales (n° de l'objet en paramètre) ; ~12 dons d'histoire réels | Lecture des 3 472 scripts `eve` |
| C10 | **Matchs** (`logic/games.dat`, 48 octets, u16 n° 0 = équipe) : 1–15 matchs principaux, 16–44 secondaires, 51–88 revanches, 101–281 rencontres (170 équipes), 350–495 équipes spéciales. **11 chapitres** ; le réseau `JinmyakuData.dat` (format nouveau : carte de nœuds) a 44 recrues avec consigne et 9 fins de chapitre | Lecture de la ROM |
| C11 | **Firestorm / Blizzard** : scripts, coffres, objets, matchs, réseau identiques octet pour octet. Diffèrent : match n° 20 Prominence (Fire) / n° 21 Diamond Dust (Blizzard), `PracticeGame3` (équipe 47 / 48), `BinderData_F` / `_B` (Prominence / Diamond Dust), 29 cases de `rpgencountf` / `b`, ~10 octets de l'ARM9 et 5 de l'overlay 14 | Comparaison des fichiers et du code |
| C12 | La forêt du Fuji a deux séries de cartes : « histoire » (`mr16b02`–`b19`, 8 coffres) et « après la fin » (`mr16b20`–`b40`, 11 coffres) ; l'institut (`mr16i`, 19 coffres) contient les 3 coffres de cartes magnétiques (791, 831, 901) | `SCRIPTINFOMAP.TXT` + coffres |
| D10 | **Périmètre v1** (validé par l'utilisateur) : lieux = coffres (164 + ceux qu'on situera), matchs de l'histoire gagnés (sans doublons ni défaites voulues), 9 fins de chapitre, ~12 dons de l'histoire, soit ~215 lieux. Objets = objets d'origine de ces lieux : soins et points en filler ; équipement, manuels, formations en utile ; cartes magnétiques 1–4 (et objets de quête que le jeu vérifie dans le sac) en progression | [faisabilite.md](faisabilite.md) §7 ; même forme qu'IE1, qui a marché |
| D11 | **Pas d'option `version`** (option B, remplace la partie « option du YAML » de D3) : un seul world pour Firestorm et Blizzard ; le lieu propre à la version porte les deux noms (« Exclusive Match (Prominence / Diamond Dust) ») ; le client accepte les 4 ROM (`BEEP`, `BEBP`, `BEEF`, `BEBF`). Une option `version` ne viendra que si une option ajoute du contenu propre à une version (équipes de rencontre) | C11 : la v1 n'a qu'un nom de lieu qui diffère ; l'ami qui génère n'a pas à connaître la version de chacun |
| D12 | **Objectif** : fin de l'histoire par défaut, et option « fin d'un chapitre » (comme IE1 `goal: chapter`) dès qu'on sait dater les chapitres | Choix de l'utilisateur |
| D13 | Options d'après la v1 (jalon M7) : à choisir plus tard parmi recrues du réseau, paliers de recrutement, paliers de défis, après-jeu, techniques bloquées, DeathLink, équipes de rencontre | Pas encore de priorité donnée par l'utilisateur |

## 2026-12-04 — Script d'extraction (issue #4)

| # | Décision / constat | Raison |
|---|---|---|
| C13 | **Textes des scripts** : enregistrement = u16 n° d'instruction, u16 sorte, **u16 taille**, u16 rang du texte dans l'instruction, texte (IE1 lisait une taille sur 4 octets, ce qui s'arrêtait au 1er texte de rang non nul). Le paquet `script/fr/eve.pkh` finit par une entrée de bourrage (`0xFFFFFFFF` × 3) | `ssd.records`, `read_pack` corrigés ; tests |
| C14 | **Noms officiels des cartes** : les scripts d'arrivée `2504xxxx` posent la mini-carte par la forme longue de `0x4037 (1, « mrXXyYY_mn », nom du lieu, …)` : 182 cartes nommées en anglais et en français (« Deer Park », « Alpine - Pitch »…). Dans IE1, il avait fallu une table de l'ARM9 (IE1 C54). Seules `mr01i28` et `mr06b01` (cartes à coffres) n'ont pas de nom | `extract_rom_data.py`, section « Cartes » de `rom_names.md` |
| C15 | Les points 512 / 513 n'ont qu'un nom japonais dans `item.dat` ; noms officiels d'après les consignes du réseau : **Friendship points** / Points d'amitié, **Prestige points** / Points de motivation. Les 2 premiers Ko de l'ARM9 sont la zone sécurisée chiffrée (motif `FFDE FFE7`) : ils diffèrent entre versions sans que le code change ; hors d'elle, Firestorm et Blizzard diffèrent sur 10 octets isolés de l'ARM9 et 5 de l'overlay 14 | Lecture de la ROM |
| D14 | `research/scripts/extract_rom_data.py` écrit `research/rom_names.md` (noms et nombres seulement) depuis Firestorm EN (référence), Blizzard EN (différences) et Tempête de Feu (noms français) ; il refuse une ROM au SHA-1 inattendu. `rom_names.md` est la source des noms du world (comme IE1 D23) | Issue #4 |
