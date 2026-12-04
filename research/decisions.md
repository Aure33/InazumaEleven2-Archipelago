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

