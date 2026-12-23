# Inazuma Eleven 2 (DS) → Archipelago

## But
Ajouter *Inazuma Eleven 2* (Nintendo DS, Level-5 ; Europe 2012) à Archipelago, **les deux versions** : *Firestorm*
(Tempête de Feu) et *Blizzard* (Tempête de Glace). On utilise le client BizHawk générique, sans modifier la ROM : un
client Python lit et écrit la mémoire du jeu.

C'est le **4e jeu** de l'utilisateur. Les trois premiers sont terminés et servent de modèles :
- **`~/Coding/ArchipelagoRom/InazumaEleven-Archipelago`** (IE1) : le modèle direct, même moteur, mêmes formats de
  fichiers. Une partie à plusieurs y a été jouée, et la v0.9.0 publiée. **Lire
  [research/lecons_ie1.md](research/lecons_ie1.md) avant toute recherche.** Pour le détail, aller voir dans IE1 :
  - son journal `research/decisions.md` (C1–C70, D1–D50) ;
  - sa carte mémoire `research/ram_map.md` ;
  - son code (`worlds/inazuma_eleven/`, `research/scripts/`, `tools/`).
- `~/Coding/ArchipelagoRom/DragonBallZAttackoftheSaiyans-Archipelago` (AotS) : RPG avec coffres, chapitres, objets
  clés, pack PopTracker.
- `~/Coding/ArchipelagoRom/DragonBallZSupersonicWarriors2-Archipelago` : combats, déblocages.

Premier regard sur les ROM : [research/etude_rom.md](research/etude_rom.md). Décisions :
[research/decisions.md](research/decisions.md).

## Utilisateur
- Développeur Python à l'aise (Git, tests, CI). **Débutant** sur Archipelago, la rétro-ingénierie, la mémoire DS et
  le Lua.
- Explications **courtes et simples, en français**. Un mot technique est défini en une phrase la première fois.
- Veut que Claude fasse le maximum lui-même : le jeu est piloté par la télécommande BizHawk. Ne lui parler que de ce
  qui le concerne. Quand il doit agir : instructions numérotées, puis attendre son retour.
- Étapes découpées selon un **résultat testable**, jamais selon une durée.
- **La version anglaise est la principale** (il l'a redit plusieurs fois sur IE1). Recherche, noms et essais se font
  d'abord sur l'anglais ; le français vient ensuite.
- Il vérifie lui-même le Discord d'Archipelago avant chaque nouveau jeu : partir du principe qu'aucun Inazuma n'y
  existe, ne pas le lui demander (D9).
- Il joue en multijoueur avec des amis : c'est souvent un ami qui génère et héberge la partie (archipelago.gg).

## État actuel
- 2026-12-04 : projet créé par la conversation d'IE1. Les 4 ROM sont lues et copiées dans le dossier de recherche.
  Premier regard sur les ROM fait (C1–C4) : Firestorm et Blizzard ont les mêmes fichiers et presque le même code,
  donc on fait **les deux en même temps** (D1, D3).
  - En place : gestion de projet (kanban n° 4, jalons M0–M8, issues), CI, outils de recherche repris d'IE1, skills.
  - #2 fait : le jeu n'est pas pris (C5, D9). **Aucune action de l'utilisateur n'est attendue pour commencer.**
  - #3 fait : étude de faisabilité ([research/faisabilite.md](research/faisabilite.md), C6–C12) validée par
    l'utilisateur (D10–D13) : ~215 lieux (coffres, matchs, fins de chapitre, dons), cartes magnétiques en
    progression, objectif fin d'histoire ou chapitre, **un seul world sans option de version** (D11).
  - #4 fait : `research/scripts/extract_rom_data.py` écrit [research/rom_names.md](research/rom_names.md) (objets,
    coffres, cartes avec leurs noms officiels EN/FR, matchs, réseau, objets des scripts, techniques, différences
    Firestorm / Blizzard). `ssd.py` lit les textes et paquets d'IE2 (C13), `rom_find.py` a les chemins d'IE2.
  - #5 fait : 164 coffres posés = les lieux « coffre » (D15). Le contenu dépend de la version (paire `IZ_TYPE`,
    10 coffres diffèrent, C16). Chapitre de chaque coffre = **hypothèse** tirée des scripts (C17), dont 11 « après la
    fin ». Les 18 coffres non posés sont inutilisés (C18). Bit « coffre ouvert » trouvé dans le code (C19).
  - #6 fait : 2 portes à clé seulement (entrepôt secret, cabane du phare), clés vendues au G-Mart de la gare (C20) ;
    4 portes de sécurité de l'institut ouvertes par les cartes magnétiques (scènes, barrières : hypothèse, C22).
    Progression v1 = 4 cartes + 2 clés (D16). **Level 3 card key et Old pin badge sans source dans la ROM** (C21).
  - #7 fait : 9 régions et 27 zones de la carte générale, ouvertes par des scènes (C24) ; graphe des 210 cartes et
    chapitre de chaque carte par le graphe (C25), qui corrige C17 (hôpital et rivière ch. 1, tour ch. 3). Pas de nom
    anglais de zone dans la ROM. Liste des vérifications en jeu pour M2 : D17.
  - #8 fait : `research/scripts/story_steps.py` écrit [research/story_flow.md](research/story_flow.md) (déclencheurs
    des débuts de chapitre `21CC0000`, étape 65541, scènes, matchs, jalons ; C27). Les fonctions locales changent de
    n° d'un script à l'autre : leur rôle se lit dans leur corps (C26), ce qui corrige les ouvertures de zones de #7
    (Académie Royale au ch. 5). **Fin de l'histoire = Dark Emperors (ch. 10), ch. 11 = après-jeu** (D18).
  - M1 terminé. **M2 commencé le 2026-12-05.**
  - #9 fait : télécommande et traçage marchent sur IE2 (C28), états `fire_…` / `bliz_…` listés dans
    [research/ram_map.md](research/ram_map.md). **Étape de l'histoire = `0x020DB8B0`, même adresse dans les deux
    versions** (C29).
  - #10 fait : carte mémoire (C30–C34) : inventaire, coffres, compteur sauvegardé (`0x020DFCC0`), carte, position,
    score, Défis, scène en cours, retour au titre. Mêmes adresses dans Firestorm et Blizzard.
  - #11 fait : **Blizzard EN = Firestorm EN ; français = anglais + `0x620`** (C35, D21), vérifié en jeu sur les 2 ROM
    françaises. **M2 terminé.** Suivant : M3 (#12, world minimal du chapitre 1).
  - #12 en grande partie fait : world du chapitre 1 (`worlds/inazuma_eleven_2`, données par
    `research/scripts/build_world_data.py`, relié au clone d'Archipelago), 32 coffres + 3 matchs, objectif étape
    20000 ; tests et 100 seeds verts. Publié dans la v0.1.0 (D40).
  - #13 en grande partie fait : client (`client.py`, `ram.py`, `rom.py`, `.apie2`), essai réel réussi sur Firestorm et
    Blizzard EN (C36) ; 35 coffres au ch. 1 (C37). Essai réel : `tools/live_test.sh` (serveur, client), session
    `test_session.luases` ; réglage `inazuma_eleven_2_settings` ajouté au `host.yaml` de Claude. Publié dans la
    v0.1.0 (D40).
  - **v0.1.0 publiée le 2026-12-07** : toute l'histoire, une seule version au lieu de v0.1.0 + v0.2.0 (D40).
  - #14 fait (2026-12-07) : world de toute l'histoire (D25–D29), option `goal_chapter`, tests et 200 seeds verts, dons
    de l'histoire (D36, C55, vus en jeu C59) ; essai réel du client aux ch. 9–10, jusqu'à l'objectif (C78).
  - #15 fait (2026-12-07) : pack PopTracker (`tools/build_poptracker.py`, points de `research/scripts/minimap.py`,
    D30), essayé sur une seed de chaque version **sans souris** : `--ap-host` / `--ap-slot` et `winshot.ps1` (C79).
    `tools/check_poptracker.py` compare le pack au world (CI). Paliers de Défis ajoutés au pack.
  - **v0.1.1 publiée le 2026-12-07** : pack PopTracker avec les paliers de Défis. Reste #17 (première partie à
    plusieurs, `needs-user`), puis v1.0.0.
  - #17 commencé (2026-12-08) : **partie à plusieurs jouée par Claude** (Mark IE2 + Goku AotS, v0.1.1), finie sans
    blocage ni erreur (C80). La v1.0.0 attend l'accord de l'utilisateur.
  - **La v1.0.0 attend aussi** (choix de l'utilisateur, 2026-12-08) : `progressive_chapters` (#55), les matchs amicaux
    et leurs notes (#56, après #55), puis son propre essai du DeathLink.
  - #55 fait (2026-12-08) : **option `progressive_chapters`** comme IE1 (C81, D41), essayée avec le vrai client.
  - #56 fait (2026-12-08) : **options `friendly_matches` et `friendly_match_grades`** (C82, D42), essayées avec le
    vrai client. **Reste avant la v1.0.0 : l'essai du DeathLink par l'utilisateur, puis son accord.**
  - 2026-12-08 : partie à plusieurs rejouée avec toutes les options (C86) ; elle a trouvé une mort renvoyée à tort au
    match final, corrigée (C87).
  - **La v1.0.0 attend aussi la chaîne de relations** (choix de l'utilisateur, 2026-12-08, idée d'un joueur) : étude
    #67, option « un lieu par recrue » #68, objectif « chaîne complète » #69.
  - #67 fait (2026-12-08) : réseau étudié (C88–C92). Recruté = bit `0x020CA47C` + fiche. 149 joueurs par la carte du
    réseau, 44 par la recherche du vidéophone (27 après un match contre leur équipe, bit `0x020CA350` ; 17 selon le
    niveau d'équipe). ~14 points d'amitié par match pour ~36 000 points à payer : **aide aux points à décider avec
    l'utilisateur avant #68**.
  - 2026-12-08 : **chaîne de relations repoussée après la v1.0.0** (choix de l'utilisateur, D43) : #68 et #69 sortis du
    jalon M8.
  - 2026-12-09 : **la v1.0.0 attend aussi 4 nouveautés reprises d'IE1** (demande de l'utilisateur) : #73 `exp_multiplier`,
    #74 coffres qui annoncent leur objet, #75 `shop_checks`, #76 autres équipes des matchs amicaux. Puis son essai du
    DeathLink (#17) et son accord.
  - #76 fait (2026-12-09) : 11 autres équipes sur le parcours Extra (capitaine à battre sur sa carte), 67 équipes
    Premium après la fin (C93, C94, [research/matchs_amicaux.md](research/matchs_amicaux.md)). **Option à choisir par
    l'utilisateur.** Suivant : #73. Pas de BizHawk tant que la conversation d'IE1 n'a pas fini son issue.
  - 2026-12-09 : #73 (`exp_multiplier`), #74 (coffres qui annoncent leur objet) et #85 (vrais indicateurs de match du
    DeathLink) fusionnés ; #75 (`shop_checks`, 25 boutiques, C100, D47) codé et essayé en jeu. Restent #80 (essai du
    capitaine en jeu, PR #82) et #81 (but « battre Chaos », recherche PR #83).
  - #80 fait : option `friendly_match_extra_teams` (D44), capitaine d'Umbrella battu en jeu (C102).
  - #81 fait (2026-12-09) : option `goal` = `premium_route` (battre Chaos, parcours Premium 3 ; D48, C101).
  - 2026-12-10 : #90 corrigé (**Chaos attendait une connexion sans fil**, le client la remplace, C103) et #92 (noms
    perdus après une reconnexion, C104) ; boutiques vues sur Blizzard et en français. **Reste avant la v1.0.0 : l'essai
    du DeathLink par l'utilisateur (#17), puis son accord.**
  - 2026-12-10 : but `premium_route` joué de bout en bout (C105), messages des lieux réparés (#94, C106), docs des
    joueurs à jour (#96), onglets du pack PopTracker rendus lisibles (#98).
  - **v0.2.0 publiée le 2026-12-10** (demande de l'utilisateur) : toutes les nouveautés depuis la v0.1.1. Les 4 versions essayées
    ensuite avec le vrai client (C107). #100 (recruter Nakata) repoussée après la v1.0.0.
  - 2026-12-15 : outil du Launcher qui ajoute les mini-cartes au pack depuis la ROM du joueur (#104). Idées de
    testeurs gardées pour après la v1.0.0 : #107 (doc), #108, #109.
  - #110 fait (2026-12-23) : **le pack PopTracker des versions stables contient les mini-cartes** (D49) :
    `tools/release_pack.sh vX.Y.Z` après chaque version, jamais dans Git. Pack de la v0.2.0 remplacé.
  - #29 fait (2026-12-06) : **toute l'histoire jouée sur Firestorm EN** avec `research/scripts/play.py` (C56–C72,
    états `fire_ch02_17` à `fire_ch11_01_110200`). Fin = étape 110100 puis 110200, GameClear `0x020DB8C8` = 1 à 110200
    (C71). Level 3 card key donnée après les Robot Guards (C68), Old pin badge par le centre d'entraînement (C62),
    barrières confirmées (C67). Logique corrigée (D37) : Robot Guards = cartes 1–2, Défi 41 retiré. Pas vérifié : une défaite
    imposée après le ch. 2 (C72, issue #49).
  - #50 fait (2026-12-07) : **D27 relâchée (D38)** : objets de progression dans toutes les régions (C73), sauf
    l'Académie Royale Redux (C74) et, objectif au ch. 10, l'institut, qui quitte la carte au ch. 10 (C75).
  - #49 fait (2026-12-07) : défaites des ch. 7, 8, 10 perdues en jeu (C76). Une revanche immédiate (« one more
    game? ») n'envoyait pas de mort ; **DeathLink corrigé (D39)** avec la fiche du match en cours (`0E82FC`).
  - #16 : proposition d'options dans [research/options.md](research/options.md), **à valider par l'utilisateur**.
  - #16 fait : options de la v1 = DeathLink, paliers de Défis (#43), dons de l'histoire (D33).
  - #41 fait : **DeathLink codé et essayé en jeu** (D34, C52). Pas de fin de partie dans IE2 (C50) : une défaite
    n'est envoyée qu'au retour du contrôle à l'étape du match. Faux 2e joueur : `tools/friend.py`.
  - #43 fait : option `challenge_wins` codée (D35, C53 : 7 Défis dans l'histoire depuis D37, retirés du compteur). Essayé avec le vrai client
    (C54).
  - Récap de la nuit du 2026-12-05 en tête de [research/nuit_2026-12-05.md](research/nuit_2026-12-05.md).
  - Tests du world : `cd ../Archipelago && AP_TEST_WORLDS=inazuma_eleven_2 .venv/bin/python -m pytest -q
    test/general test/multiworld worlds/inazuma_eleven_2` ; `python3 tools/mass_seeds.py --count 100`.
  - Travail de nuit du 2026-12-05 : journal [research/nuit_2026-12-05.md](research/nuit_2026-12-05.md).

## Gestion de projet
- Kanban : <https://github.com/users/Aure33/projects/4>.
  - Projet n° 4, id `PVT_kwHOBm9efc4Buo2U`.
  - Champ Status `PVTSSF_lAHOBm9efc4Buo2UzhssXWI` : Backlog `a4371af1`, Ready `4e1a1aab`, In progress `f5ab9e8e`,
    In review `dc00e66f`, Done `ebbc7391`.
  - Le projet n° 3 est celui d'IE1. Les n° 1 et 2 (« untitled ») ne sont pas à nous : n'y pas toucher.
- Méthode ([CONTRIBUTING.md](CONTRIBUTING.md)) : **une issue → une branche `<type>/<n>-<slug>` → une PR « Closes
  #n »**. Claude fusionne en squash quand les tests sont verts et la liste « Done when » cochée.
- Tenir le kanban à jour avec `gh project item-edit` : In progress au début, In review à l'ouverture de la PR, Done
  après la fusion. Une nouvelle issue est ajoutée au projet avec `gh project item-add 4 --owner Aure33 --url <url>`.
- Une issue `needs-user` attend l'utilisateur.
- Labels `version: both` / `version: specific` : est-ce que ça diffère entre Firestorm et Blizzard ?
- Langues : anglais pour les issues, jalons, PR, `ROADMAP.md`, `CONTRIBUTING.md` et `CHANGELOG.md` ; français pour
  `research/` et ce fichier. Chaque changement visible par les joueurs va dans `## Unreleased` du `CHANGELOG.md`.
- Commits terminés par « Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com> » ; corps des PR terminé par
  « 🤖 Generated with [Claude Code](https://claude.com/claude-code) ».
- `gh pr edit` échoue sur ce compte (erreur des « Projects classic ») : modifier le corps d'une PR avec
  `gh api -X PATCH repos/Aure33/InazumaEleven2-Archipelago/pulls/<n> -f body=…`.
- Releases :
  - pré-version `dev` reconstruite à chaque push sur `main`, dès que `worlds/inazuma_eleven_2` existe ;
  - stable = tag `vX.Y.Z` égal à `world_version` (procédure : skill `release`), puis `tools/release_pack.sh vX.Y.Z`
    pour le pack avec les mini-cartes (D49).
- Avant un commit :
  - `tools/check_no_game_files.sh` ;
  - `uvx ruff check research tools` ;
  - `research/.venv/bin/python -m pytest -q research/tests` ;
  - plus tard, les tests du world et `tools/mass_seeds.py` (à reprendre d'IE1 au jalon M3).

## Environnement
| Élément | Emplacement |
|---|---|
| Ce dépôt | `~/Coding/ArchipelagoRom/InazumaEleven2-Archipelago` (WSL2 Ubuntu 24.04), GitHub `Aure33/InazumaEleven2-Archipelago` (privé) |
| Archipelago (sources, venv) | `~/Coding/ArchipelagoRom/Archipelago` (tag `0.6.8`, `.venv`, Python 3.12) : le world y sera relié par un lien symbolique (`worlds/inazuma_eleven_2`, masqué par `.git/info/exclude` du clone) |
| Archipelago de l'utilisateur (Windows) | `C:\ProgramData\Archipelago` (`custom_worlds\`, `Players\`, `output\`) : **le sien**. N'y toucher que s'il le demande, et jamais pendant que son BizHawk Client est ouvert |
| Archipelago de Claude (Windows) | `C:\Users\aurej\archipelago\Archipelago-research` : copie 0.6.8 (version installée) pour les essais réels ; son `host.yaml` est à Claude |
| BizHawk de l'utilisateur | `C:\Users\aurej\Downloads\BizHawk-2.11.1-win-x64\EmuHawk.exe` : **le sien**, n'y pas toucher |
| BizHawk de recherche (à Claude) | `C:\Users\aurej\archipelago\BizHawk-research\EmuHawk.exe`, partagé avec IE1. Stylet détaché de la souris, horloge du DS fixée au 2010-01-01 (IE1 C36, C37, D29) : ne pas changer ces réglages. Ses SaveRAM et états portent le nom du jeu, donc IE1 et IE2 ne se mélangent pas |
| PopTracker de Claude | `C:\Users\aurej\archipelago\PopTracker-research\poptracker.exe` (prêté à l'utilisateur pour ses parties d'IE1) |
| melonDS | `C:\Users\aurej\Downloads\melonDS.exe` : à l'utilisateur, **ne pas y toucher**, ni à ses sauvegardes |
| ROM de l'utilisateur | `D:\Rom DS\Inazuma Eleven 2 - Firestorm (Europe).nds`, `… - Blizzard (Europe).nds`, `… - Tempete de Feu (F).nds`, `… - Tempete de Glace (F).nds` : **jamais dans Git**, **ne jamais toucher à ses sauvegardes** |
| Dossier de recherche (Windows) | `C:\Users\aurej\archipelago\ie2_research\` (chemin WSL dans `research/scripts/paths.py` ; autre PC : variable `IE2_RESEARCH_DIR`). Contient les copies de Claude des 4 ROM (`ie2_fire_en.nds`, `ie2_fire_fr.nds`, `ie2_bliz_en.nds`, `ie2_bliz_fr.nds`), `remote.lua`, `trace.lua`, et les dossiers `remote/` (ordres, captures), `dumps/` (photos de la mémoire), `states/` (états nommés) |
| Outils Python de recherche | `research/.venv` de ce dépôt (`python3 -m venv research/.venv && research/.venv/bin/pip install -r research/requirements.txt`) |

BizHawk et son script Lua tournent sous **Windows**, comme le BizHawk Client : il ne parle au script que par
`localhost` côté Windows. Le code, les tests et la génération se font dans WSL.

**Lancer BizHawk pour la recherche** (ne ferme que le BizHawk de Claude ; `-Rom ie2_bliz_en.nds` pour Blizzard ;
`-Lua C:\Users\aurej\archipelago\ie2_research\trace_session.luases` pour la télécommande + le traçage) :
```
powershell.exe -ExecutionPolicy Bypass -File C:\Users\aurej\archipelago\ie2_research\restart_research.ps1
```
On le pilote ensuite avec `python3 research/scripts/remote.py "shot ecran" "read <offset hex> <octets>"`.
- Ordres : `press`, `wait`, `shot`, `dump`, `read`, `write`, `save`, `load`, `touch`, `swipe`, `buttons`, `frame`,
  `speed`, `saveram`, `reboot`.
- `read` / `write` prennent un **offset « Main RAM »** (sans `02`). `trace.py` prend une **adresse DS** (avec `02`).
- Les `.lua` et `restart_research.ps1` de `research/scripts/` sont recopiés dans `ie2_research\` : BizHawk et
  PowerShell lisent ces copies.
- La ROM de travail des scripts Python se choisit avec `IE2_ROM=fire_en|fire_fr|bliz_en|bliz_fr` (`fire_en` par
  défaut).

## Sécurité (règles absolues, apprises sur les 3 jeux précédents)
- L'utilisateur joue sur le même PC. **Ne jamais lancer d'essai pendant qu'il joue** : le lui demander.
- **Avant tout essai réel, vérifier qu'aucun BizHawk Client de l'utilisateur n'est ouvert** (`Get-CimInstance
  Win32_Process`). Sinon il se branche sur le BizHawk de Claude (port 43055) et se déconnecte de sa room. C'est
  arrivé sur IE1 le 2026-12-04.
- Ne fermer que ses propres processus : par PID, après avoir vérifié leur ligne de commande.
- Ne remplacer un apworld de `custom_worlds` que BizHawk Client fermé.
- Pas de souris ni de clavier de l'utilisateur sans son accord. Tout passe par la télécommande Lua et la mémoire.
- Jamais de ROM, de sauvegarde, d'état de sauvegarde, de photo de la mémoire ni de fichier extrait de la ROM dans le
  dépôt. Les nombres et les noms tirés de la ROM sont permis, avec leur source.
- L'adresse mail de l'utilisateur est privée.
- Éviter les commandes `rm` que le contrôle de sécurité refuse : écrire plutôt dans un dossier neuf.

## Méthode de travail (ce qui a été le plus productif sur IE1)
1. **Lire la ROM d'abord** : les fichiers et tables avec ndspy, les scripts SSD (`ssd.py`), et le code ARM avec
   capstone (`rom_find.py arm`). La plupart des adresses mémoire d'IE1 ont été trouvées dans le code avant tout
   essai.
2. **Vérifier en jeu** avec la télécommande, sur les états de Claude : photos avant / après (skill `ram-diff`),
   traçage des accès, puis écriture en mémoire pour confirmer.
3. **Noter** chaque fait avec sa source :
   - `research/decisions.md` : C = constat, D = décision ;
   - `research/ram_map.md` : adresses, avec un statut ✅ après 2 essais.
   Pas d'invention : une donnée sans source est marquée « hypothèse ».
4. **Faire les deux versions en même temps** : chaque constat est vérifié sur Firestorm EN, puis sur Blizzard EN
   (même adresse ?), puis sur le français (décalage).
5. Skills du dépôt : `ram-diff` (adresse mémoire), `rom-explore` (lire la ROM), `live-test` (essai réel Archipelago),
   `release` (publier).

## Conventions
- Langues : code, noms d'objets et de lieux, docs du world en **anglais** (noms officiels tirés de la ROM anglaise) ;
  recherche, journal et ce fichier en **français**.
- World à créer dans `worlds/inazuma_eleven_2/`, nom du jeu **`Inazuma Eleven 2`** (D3). Imports internes relatifs,
  imports d'Archipelago absolus. Python typé, style Archipelago (`docs/style.md` du clone). Toutes les adresses
  mémoire dans `ram.py`, commentées.
- Vérifier l'API dans le clone 0.6.8 d'Archipelago, pas de mémoire.
- Projets tiers sans licence (randomizers, traductions de fans) : lire pour apprendre, ne pas copier de code,
  revérifier les données.
- À chaque étape terminée : mettre à jour ce fichier (« État actuel ») et `research/`.
