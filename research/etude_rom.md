# Inazuma Eleven 2 (DS) : premier regard sur les ROM

Date : 2026-12-04. Lu avec `ndspy` dans les copies de Claude (`ie2_research\`), rien n'est encore vérifié en jeu.
Script : lecture ponctuelle (pas encore d'outil dans le dépôt, ce sera l'issue #4).

## Les 4 ROM

| Version | Fichier de l'utilisateur (`D:\Rom DS\`) | Copie de Claude | Code | Rév. | SHA-1 | MD5 |
|---|---|---|---|---|---|---|
| Firestorm (anglais) | `Inazuma Eleven 2 - Firestorm (Europe).nds` | `ie2_fire_en.nds` | **`BEEP`** | 0 | `e4fc850fb5e574d5cce7b33ea333a4851eaea061` | `cb15824882aefc201a3fde17f161f10d` |
| Blizzard (anglais) | `Inazuma Eleven 2 - Blizzard (Europe).nds` | `ie2_bliz_en.nds` | **`BEBP`** | 0 | `18f2efd017f9e17779dbbb2c6834fd5e46b7459c` | `610b521de0f1e98588335279fc775899` |
| Tempête de Feu (français) | `Inazuma Eleven 2 - Tempete de Feu (F).nds` | `ie2_fire_fr.nds` | `BEEF` | 0 | `233487cc3526194a40cc0f83e6b69b771c48eb31` | `b1e149b7ffbf183b8499d41ad6094cfa` |
| Tempête de Glace (français) | `Inazuma Eleven 2 - Tempete de Glace (F).nds` | `ie2_bliz_fr.nds` | `BEBF` | 0 | `837e47ef6cffe38578a16c413e75d4cf88c9366f` | `39f84afdb728770976f1ccedbef3a915` |

En-tête commun :
- titre interne `INAZUMA11` (le même qu'IE1 !) ;
- éditeur `01` (Nintendo) ;
- taille 256 Mo.

Seul le code du jeu les distingue : 3e lettre `E` = Fire, `B` = Blizzard ; 4e lettre `P` = Europe anglais, `F` =
français.

| | Fire EN | Bliz EN | Fire FR | Bliz FR |
|---|---|---|---|---|
| Compilation (`ROM_TIME.TXT`) | 12/01/12 15:17 | 12/01/12 14:26 | 12/01/12 15:24 | 12/01/12 14:33 |
| ARM9 décompressé | 793 080 | 793 080 | 794 648 | 794 648 |
| Overlays ARM9 | 98 | 98 | 98 | 98 |
| Fichiers | 1 309 | 1 309 | 1 309 | 1 309 |

## Firestorm et Blizzard : presque le même jeu (C2)

À langue égale, les 1 309 fichiers ont les mêmes noms. Seuls diffèrent :
- `INAZUMA.INI`, dernière ligne : `; 0:ファイア/1:ブリザード` puis **`IZ_TYPE=0`** (Fire) ou **`IZ_TYPE=1`**
  (Blizzard) ;
- `ROM_TIME.TXT` ;
- 4 vidéos (`movie/<langue>/a2y01–03.mods`, `op00.mods`) ;
- les 34 images de fin (`pic2d/ending/<langue>/edd01–34.pac_`).

Les données propres à chaque version sont donc **dans les deux ROM**, en paires suffixées `B` / `F` :
`PracticeDataB/F.dat`, `PracticeGame0–4B/F.dat`, `BinderData_B/F.dat`, `rpgencountb/f.dat`. Le jeu choisit selon
`IZ_TYPE`.

Code :
- ARM7 identique ;
- ARM9 de même taille, environ 2 000 octets différents, dès `0x0200000E` (sans doute des données ou des chaînes de
  version, à voir) ;
- un seul overlay diffère : le n° 14.

**Hypothèse** à vérifier au jalon M2 : la mémoire est rangée pareil dans les deux versions (mêmes adresses).

## Anglais et français (C2)

Mêmes fichiers dans des dossiers `en/` ou `fr/` (1 137 fichiers de chaque côté). L'ARM9 français est plus long de
**1 568 octets (0x620)**. Dans IE1, l'écart de taille du code avait décalé toute la BSS (adresses EN = FR − 0x560,
IE1 C51). Il faut s'attendre ici à un décalage du même genre. **Hypothèse.**

## Contenu (Firestorm anglais)

| Dossier | Fichiers | Remarques |
|---|---|---|
| `data_iz/sound` | 479 | |
| `data_iz/pic3d` / `pic2d` | 315 / 204 | |
| `data_iz/logic` + `logic/en` | 36 + 62 | tables. Communes : `ScoutData.dat`, `HeadhuntData.dat`, `TokkunData.dat`, `TradeData.dat`, `games.dat`, `SetRestPoint.dat`, `missinfo.dat`. Par langue : `item.dat` / `.STR`, `command.dat` / `.STR`, `unitbase.dat` / `.STR`, `team.pkb`, `JinmyakuData.dat` (+ `JinmyakuLV.dat`), `gmapbase_01–10.dat`, `shop.dat`, `ClearCondition.dat`, `BinderData*.dat`, `clubinfo.dat` |
| `data_iz/script` | 17 | `treasurebox.dat` (16 400 octets = 1 025 cases de 16 octets, comme IE1 : à vérifier), `mrobj.pkh/.pkb` (objets des cartes, en paquet), `dgncrs.dat`, `dgnmatch.dat`, `dgntreasure.dat`, `rpgencountb/f.dat`, `act.pkb`, `help.pkb`, quelques `mrXXyYY.dat` |
| `data_iz/script/en` | 14 | `eve.pkb` / `evet.pkb` (3 472 scripts chacun), `mch` / `mcht`, `mr_mbld.pkb` / `mr_mdjd.pkb` (scripts de carte en paquet), `blogpost.dat` / `blogres.dat` |
| `data_iz/movie` | 75 | |
| `data_iz/model` | 52 | |

Fichiers de développement, comme dans IE1 : `DEBUG_SCRIPT_LIST.txt` (`-chap01-` à `-chap11-`), `EVENTINFO.TXT`,
`SCRIPTINFO.TXT`, `SCRIPTINFOMAP.TXT`, `MCSFILE.TXT`, `DEBUG_BGM_LIST.txt`, `INAZUMA.INI` (`DEBUG_MODE=1`,
`RPG_SCRIPT_NO=21010000`).

`EVENTINFO.TXT` donne le script de début de chaque chapitre : `eve21010000.ssd` = chapitre 1 … `eve21110000.ssd` =
chapitre 11 (IE1 : préfixe 91). `eve29010000` est un script de débogage.

## Les scripts se lisent avec l'outil d'IE1 (C3)

`research/scripts/ssd.py` (repris d'IE1) lit `script/en/eve.pkb` : **3 472 scripts, 0 échec**. On y retrouve les
mêmes commandes qu'IE1 :

| Opcode | Rôle dans IE1 | Nombre d'utilisations dans IE2 |
|---|---|---|
| `0x4037` | repère de la mini-carte | 3 148 |
| `0x4020` | boîte de déclenchement | 2 776 |
| `0x404B` | donner un objet | 2 469 |

`mr_mbld.pkb` et `mrobj.pkb` ne sont pas compressés en LZ10 : `ssd.read_raw_pack` les lit (C7).

## Suite

- Étude de faisabilité (#3) : faite, [faisabilite.md](faisabilite.md).
- Script d'extraction (#4) : fait, `research/scripts/extract_rom_data.py` → [rom_names.md](rom_names.md).
- Coffres (#5) : faits, C16–C19 de [decisions.md](decisions.md), sections « Coffres » et « Cartes » de [rom_names.md](rom_names.md).
- Objets clés et portes (#6) : faits, C20–C23 de [decisions.md](decisions.md), section « Objets clés et portes » de
  [rom_names.md](rom_names.md).
- Cartes, zones et chapitres (#7) : faits, C24–C25 et D17 de [decisions.md](decisions.md), section « Cartes » de
  [rom_names.md](rom_names.md) (régions, zones, graphe).
- Déroulé de l'histoire (#8) : fait, C26–C27 et D18 de [decisions.md](decisions.md),
  [story_flow.md](story_flow.md) (`research/scripts/story_steps.py`).
