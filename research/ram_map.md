# Carte mémoire d'Inazuma Eleven 2

Une ligne par élément, avec sa source. Statut : 🔍 hypothèse (lue dans le code ou reprise d'IE1), 🟡 vu une fois en
jeu, ✅ au moins 2 essais concordants en jeu, dont un après rechargement de la partie. Procédure : skill `ram-diff`.

- **Offset** = offset dans le domaine « Main RAM » de BizHawk (ordres `read` / `write` de la télécommande).
- **Adresse DS** = 0x02000000 + offset (`trace.py`, code ARM).
- Version de référence : **Firestorm anglais** (`BEEP`). Colonnes Blizzard et français : même adresse ? décalage ?

À retrouver en priorité (voir [lecons_ie1.md](lecons_ie1.md) §2) : inventaire, coffres ouverts, octets libres
sauvegardés (compteur des objets reçus), StoryFlag, compteur d'étapes, position du joueur, carte en cours, copie de
l'en-tête, score et chrono des matchs.

| Élément | Offset (Fire EN) | Adresse DS | Taille | Blizzard EN | Français | Statut | Comment trouvé | Date |
|---|---|---|---|---|---|---|---|---|
| **Étape de l'histoire** (StoryFlag, variable globale 65541 des scripts) | `0DB8B0` | `0x020DB8B0` | u32 | même | ? | ✅ | Valeur 10100 cherchée dans une photo de la 1re scène (une seule adresse plausible, IE1 : `0x0DC5E8`), puis 10100 → 10500 dans la rue de Mark sur Firestorm et sur Blizzard, relue après rechargement des états. Écrite par le script depuis `0x02161E54` (overlay), remise à 0 à la nouvelle partie par `0x0200931C` (traçage, Blizzard). Valeurs et scènes : [story_flow.md](story_flow.md) | 2026-12-05 |
| Variables globales des scripts | `0DB89C` + 4 × (n − 65536) | `0x020DB89C` | u32 chacune | même | ? | 🟡 | Déduit de l'étape (65541). Vu : 65542 = script du chapitre en cours (`21010000`), 65543 = n° d'un script `2508xxxx` qui suit l'étape (25080000 → 25080001 quand l'écran « Task » change ; guide de la tâche en cours ? hypothèse), 65546 = 1, 65561 = 1, 65570 = 1, 65571 = 3079. GameClear (65547) = `0DB8C8`, portes de l'institut (65591) = `0DB978` : pas encore vus changer | 2026-12-05 |
| Copie de l'en-tête de la cartouche (titre, code du jeu à +0x0C, révision à +0x1E) | `3FFE00` | `0x027FFE00` | 0x200 | même | même | ✅ | Lu en jeu : `INAZUMA11`, `BEEP` (Firestorm) / `BEBP` (Blizzard), `01` | 2026-12-05 |
| **Quantité de l'objet n° *n*** (n° de `item.dat`) | `0C9E10` + *n* | `0x020C9E10` + *n* | 1 octet | même | ? | ✅ | Sac vide au départ ; 5 écrit en +1 → « Mineral water 5 » dans le sac (Blizzard), 3 en +2 → « Sports drink 3 » (Firestorm) ; gardé par la sauvegarde du jeu (sauvegarde, redémarrage, Continue). IE1 : `0x0CACEC` + *n* | 2026-12-05 |
| **Points de prestige** / **d'amitié** (menu) | `0CA224` / `0CA228` | `0x020CA224` | u32 chacun | même | ? | 🟡 | 100 et 10 affichés dans le menu, une seule paire (100, 10) dans la photo ; même valeur sur Firestorm. IE1 : `0x0CB100` / `0x0CB104` | 2026-12-05 |
| **Coffre n° *n* ouvert** | `0DFC44` + *n* // 8, bit *n* % 8 | `0x020DFC44` | 1 bit, 1024 coffres (128 octets) | même | ? | ✅ | Objet du terrain = `0x020D9198` (nombre de coffres 1024 à +0x6AA4, bits à +0x6AAC, C19). Traçage : en entrant dans `mr02b05`, le jeu lit `0x020DFC54` pour le coffre 131 (r1 = 0x83, pc `0x02053D54`, Blizzard). Coffre 1 ouvert à la porte de Raimon (Firestorm) : `0DFC44` 00 → 02, Mineral water 0 → 1. Bit posé par écriture avant d'ouvrir : le coffre ne propose plus « Examine » et ne donne rien | 2026-12-05 |
| **Compteur des objets reçus** (4 octets libres) | `0DFCC0` | `0x020DFCC0` | u32 | même | ? | ✅ | Les 4 derniers octets de la table des coffres : coffres 992–1023, aucun n'est posé (le plus grand coffre posé est 982, `rom_names.md`). `DE AD BE EF` écrit, sauvegarde en jeu, redémarrage, Continue : **relu `DE AD BE EF`** ; l'octet d'après (`0DFCC4`, 28 octets jusqu'à la fiche de Mark en `0DFCE0`) revient à 0, **pas sauvegardé** (Blizzard) | 2026-12-05 |
| **Carte en cours** (code) / carte précédente | `0D3AC8` / `0D3AE8` | `0x020D3AC8` | texte 8 octets | même | ? | ✅ | `mr07i02` dans la chambre, `mr02b05` / `mr02i12` dans la rue (Firestorm et Blizzard) ; **vide à l'écran titre** (test « une partie est chargée ») | 2026-12-05 |
| **Position du joueur** (X, Y, Z) | `187324` (à écrire) ; `187318` (copie) | `0x02187324` | 3 × s32 (4096 = 1 unité de carte) | même | ? | 🟡 | Photos avant / après 2 pas ; parmi 8 copies, écrire `187324` téléporte (les autres, dont `1864A8`, `1DDE6C`, sont réécrites depuis elle), Firestorm et Blizzard. Même repère que les boîtes `0x4020` des scripts de carte (coffre 131 en x = −17, z = 27). Adresse du tas : à revérifier sur d'autres cartes. IE1 : `0x183988` | 2026-12-05 |
| **Phase de match** | `0CA27D` | `0x020CA27D` | u8 | ? | ? | 🟡 | 0 hors match, 1 de l'écran d'avant-match à la fin du mini-match « Score the first goal! » (ch. 1, porte de Raimon), revenu à 0 à la fin. IE1 : `0x0CB159` (même décalage −0xEDC que l'inventaire) | 2026-12-05 |
| **Chrono du match** (écoulé) | `0C9D60` (copie `0C9D64`) | `0x020C9D60` | u32 | ? | ? | 🟡 | En 1/30 s : 732 → 888 entre deux photos à 14:36 et 14:30 (le chrono affiché descend de la limite) ; **26 868 écrit → le mini-match s'arrête** et l'histoire continue (étape 10700 → 10780). Limite du match = 27 000 (15:00) en `0C9D68` (4 copies). IE1 : `0x0CAC40` | 2026-12-05 |
| Buts (statistique ?) nous / eux | `0C9DEA` / `0C9DEB` ? | `0x020C9DEA` | 1 octet chacun | ? | ? | 🔍 | Déduit d'IE1 (`0x0CACC6`, −0xEDC) ; 1 écrit → le score affiché reste 0-0. Rôle à trouver avec un vrai but. Score affiché : pas encore trouvé | 2026-12-05 |
| **Joueurs arrivés dans l'équipe** | `0CA47C` + *i* // 8, bit *i* % 8 (copie `0CA5A8`) | `0x020CA47C` | 1 bit par fiche | ? | ? | 🟡 | `FE 1F` au ch. 1 = bits 1–12 (Raimon), comme IE1 (`0x0CB354`, −0xED8) | 2026-12-05 |
| Fiche de joueur n° 0 (Mark) | `0DFCE0` | `0x020DFCE0` | ? | même | ? | 🔍 | « Mark Evans » juste après la table des coffres, comme IE1 (`0x0E09E0`) | 2026-12-05 |
| Portes de sécurité de l'institut : bits `256 << (carte − 1)` de la variable de script `65591` | `0DB978` (déduit des variables globales) | `0x020DB978` | 2 octets ? | même script | même script | 🔍 | Scènes `22092000`–`22092250` (`0x700E` pose, `0x700F` teste), C22 | 2026-12-04 |

## États nommés de Claude

Dossier `ie2_research\states\` (ordres `save <nom>` / `load <nom>`). Un état par étape de l'histoire, nommé
`<version>_chXX_NN_<lieu>` (ex. `fire_ch01_01_maison`). Les captures `manuel_NN` de `dumps\` viennent des états faits par `save` (photo mémoire automatique).

| Nom | Version | StoryFlag | Où | Remarque |
|---|---|---|---|---|
| `fire_titre` | Firestorm EN | — | écran titre, sans sauvegarde (« New Game » seul) | point de départ d'une nouvelle partie |
| `fire_ch01_01_maison` | Firestorm EN | 10100 | `mr02i12` Mark's House, on a la main | nom de sauvegarde « D » |
| `fire_ch01_02_rue` | Firestorm EN | 10500 | `mr02b05` Mark's Street, on a la main | tâche « Training starts today! Head to the river bank! » |
| `fire_ch01_03_rue_10600` | Firestorm EN | 10600 | `mr02b05`, tutoriel « Save » ouvert | après la scène `22010500` (zone 227 ; un passant bloque, téléporté derrière lui) |
| `fire_ch01_04_rue_libre` | Firestorm EN | 10600 | `mr02b05`, près de la sortie ouest | |
| `fire_ch01_05_riviere` | Firestorm EN | 10600 | `mr02b04` River Bank | |
| `fire_ch01_06_terrain` | Firestorm EN | 10600 | `mr02b03` River Bank Pitch | l'équipe est à droite |
| `fire_ch01_07_terrain_10700` | Firestorm EN | 10700 | `mr02b03`, après la scène de l'équipe | tâche « What was that?! Head for Raimon! » |
| `fire_ch01_08_carte_raimon` | Firestorm EN | 10700 | carte générale (`globalmap`), zone « Raimon » ouverte | |
| `fire_ch01_09_match1_avant` | Firestorm EN | 10700 | écran d'avant-match « Score the first goal! » contre « ??? » | |
| `fire_ch01_10_match1_pendant` | Firestorm EN | 10700 | pendant le mini-match, buts `0C9DEA` = 1 écrit | |
| `fire_ch01_11_raimon_10780` | Firestorm EN | 10780 | `mr07b01` Raimon Gate, on a la main | tâche « Investigate the area to the west! » ; coffres 1–5 fermés |
| `fire_ch01_12_coffre1` | Firestorm EN | 10780 | idem, coffre 1 ouvert | |
| `bliz_titre` | Blizzard EN | — | écran titre, sans sauvegarde | |
| `bliz_ch01_01_chambre` | Blizzard EN | 10100 | `mr07i02` Mark's Room, dialogue d'ouverture | nom de sauvegarde « a » |
| `bliz_ch01_02_rue` | Blizzard EN | 10500 | `mr02b05` Mark's Street, on a la main | |
| `bliz_ch01_03_rue_sauvee` | Blizzard EN | 10500 | idem, après Continue | **modifié** : compteur `0DFCC0` = `DE AD BE EF`, Mineral water ×5 ; la SaveRAM de Claude (Blizzard) contient cette partie |
