# Carte mémoire d'Inazuma Eleven 2

Une ligne par élément, avec sa source. Statut : 🔍 hypothèse (lue dans le code ou reprise d'IE1), 🟡 vu une fois en
jeu, ✅ au moins 2 essais concordants en jeu, dont un après rechargement de la partie. Procédure : skill `ram-diff`.

- **Offset** = offset dans le domaine « Main RAM » de BizHawk (ordres `read` / `write` de la télécommande).
- **Adresse DS** = 0x02000000 + offset (`trace.py`, code ARM).
- Version de référence : **Firestorm anglais** (`BEEP`). Colonnes Blizzard et français : même adresse ? décalage ?
- **Blizzard anglais : mêmes adresses que Firestorm anglais. Français (les deux versions) : adresse anglaise **+ 0x620**
  (C35).** La colonne « Français » donne l'offset français.

À retrouver en priorité (voir [lecons_ie1.md](lecons_ie1.md) §2) : inventaire, coffres ouverts, octets libres
sauvegardés (compteur des objets reçus), StoryFlag, compteur d'étapes, position du joueur, carte en cours, copie de
l'en-tête, score et chrono des matchs.

| Élément | Offset (Fire EN) | Adresse DS | Taille | Blizzard EN | Français | Statut | Comment trouvé | Date |
|---|---|---|---|---|---|---|---|---|
| **Étape de l'histoire** (StoryFlag, variable globale 65541 des scripts) | `0DB8B0` | `0x020DB8B0` | u32 | même | `0DBED0` | ✅ | Valeur 10100 cherchée dans une photo de la 1re scène (une seule adresse plausible, IE1 : `0x0DC5E8`), puis 10100 → 10500 dans la rue de Mark sur Firestorm et sur Blizzard, relue après rechargement des états. Écrite par le script depuis `0x02161E54` (overlay), remise à 0 à la nouvelle partie par `0x0200931C` (traçage, Blizzard). Valeurs et scènes : [story_flow.md](story_flow.md) | 2026-12-05 |
| Variables globales des scripts | `0DB89C` + 4 × (n − 65536) | `0x020DB89C` | u32 chacune | même | `0DBEBC` | 🟡 | Déduit de l'étape (65541). Vu : 65542 = script du chapitre en cours (`21010000`), 65543 = n° d'un script `2508xxxx` qui suit l'étape (25080000 → 25080001 quand l'écran « Task » change ; guide de la tâche en cours ? hypothèse), 65545 (`0DB8C0`) = résultat du dernier match lu par les scènes (1, 3 ; C76), 65546 = 1, 65561 = 1, 65570 = 1, 65571 = 3079. GameClear (65547) = `0DB8C8` : 0 → 1 à l'étape 110200 (C71) ; portes de l'institut (65591) = `0DB978`, bits `256 << (k − 1)` (C67) | 2026-12-06 |
| Copie de l'en-tête de la cartouche (titre, code du jeu à +0x0C, révision à +0x1E) | `3FFE00` | `0x027FFE00` | 0x200 | même | même (`BEEF` / `BEBF`) | ✅ | Lu en jeu : `INAZUMA11`, `BEEP` (Firestorm) / `BEBP` (Blizzard), `01` | 2026-12-05 |
| **Quantité de l'objet n° *n*** (n° de `item.dat`) | `0C9E10` + *n* | `0x020C9E10` + *n* | 1 octet | même | `0CA430` | ✅ | Sac vide au départ ; 5 écrit en +1 → « Mineral water 5 » dans le sac (Blizzard), 3 en +2 → « Sports drink 3 » (Firestorm) ; gardé par la sauvegarde du jeu (sauvegarde, redémarrage, Continue). IE1 : `0x0CACEC` + *n* | 2026-12-05 |
| **Points de prestige** / **d'amitié** (menu) | `0CA224` / `0CA228` | `0x020CA224` | u32 chacun | même | `0CA844` | 🟡 | 100 et 10 affichés dans le menu, une seule paire (100, 10) dans la photo ; même valeur sur Firestorm. IE1 : `0x0CB100` / `0x0CB104` | 2026-12-05 |
| **Coffre n° *n* ouvert** | `0DFC44` + *n* // 8, bit *n* % 8 | `0x020DFC44` | 1 bit, 1024 coffres (128 octets) | même | `0E0264` | ✅ | Objet du terrain = `0x020D9198` (nombre de coffres 1024 à +0x6AA4, bits à +0x6AAC, C19). Traçage : en entrant dans `mr02b05`, le jeu lit `0x020DFC54` pour le coffre 131 (r1 = 0x83, pc `0x02053D54`, Blizzard). Coffre 1 ouvert à la porte de Raimon (Firestorm) : `0DFC44` 00 → 02, Mineral water 0 → 1. Bit posé par écriture avant d'ouvrir : le coffre ne propose plus « Examine » et ne donne rien | 2026-12-05 |
| **Compteur des objets reçus** (4 octets libres) | `0DFCC0` | `0x020DFCC0` | u32 | même | `0E02E0` | ✅ | Les 4 derniers octets de la table des coffres : coffres 992–1023, aucun n'est posé (le plus grand coffre posé est 982, `rom_names.md`). `DE AD BE EF` écrit, sauvegarde en jeu, redémarrage, Continue : **relu `DE AD BE EF`** ; l'octet d'après (`0DFCC4`, 28 octets jusqu'à la fiche de Mark en `0DFCE0`) revient à 0, **pas sauvegardé** (Blizzard) | 2026-12-05 |
| **Carte en cours** (code) / carte précédente | `0D3AC8` / `0D3AE8` | `0x020D3AC8` | texte 8 octets | même | `0D40E8` | ✅ | `mr07i02` dans la chambre, `mr02b05` / `mr02i12` dans la rue (Firestorm et Blizzard) ; **vide à l'écran titre** (test « une partie est chargée ») | 2026-12-05 |
| **Position du joueur** (X, Y, Z) | `187324` (à écrire) ; `187318` (copie) | `0x02187324` | 3 × s32 (4096 = 1 unité de carte) | même | `187944` | ✅ | Photos avant / après 2 pas ; parmi 8 copies, écrire `187324` téléporte (les autres, dont `1864A8`, `1DDE6C`, sont réécrites depuis elle), Firestorm et Blizzard. Même repère que les boîtes `0x4020` des scripts de carte (coffre 131 en x = −17, z = 27). Revérifié sur `mr07b01` (Raimon Gate) : écrire X − 6 et Z + 3 téléporte. IE1 : `0x183988` | 2026-12-05 |
| **En match** | `0CA255` | `0x020CA255` | u8 | même (code) | `0CB075` (hypothèse, +0x620) | ✅ | 1 de l'écran d'avant-match à la fermeture de l'écran des résultats, 0 sur la carte (vu sur 10 états : matchs d'histoire, Défis, hors match, Secret Service perdu 0-3 « Full Time ») | 2026-12-09 (C98) |
| **Match fini** | `0C9DDD` | `0x020C9DDD` | u8 | même (code) | `0CA3FD` (hypothèse) | ✅ | 0 pendant un match, 1 dès le coup de sifflet final et jusqu'au match suivant (reste à 1 sur la carte) ; période `0C9DDF` (1 puis 2…, 5 = fini) | 2026-12-09 (C98) |
| **Forme de l'équipe adverse** (ancienne « phase de match », fausse, #85) | `0CA27D` | `0x020CA27D` | u8 | même (code) | `0CA89D` | ✅ | 0 hors match, 1 de l'écran d'avant-match à la fin du mini-match « Score the first goal! » (ch. 1, porte de Raimon), revenu à 0 à la fin. **2 pendant tout le match du Secret Service**, mi-temps et « Full Time » compris (C50) : 1 ou 2 = en match. **C97 : ce n'est pas une phase** : 2 si l'adversaire mène de 3 buts ou plus, 0 s'il est mené de 3 ou plus, 1 sinon. IE1 : `0x0CB159` (même décalage −0xEDC que l'inventaire) | 2026-12-05 |
| **Chrono du match** (écoulé) | `0C9D60` (copie `0C9D64`) | `0x020C9D60` | u32 | même (code) | `0CA380` | ✅ | En 1/30 s : 732 → 888 entre deux photos à 14:36 et 14:30 (le chrono affiché descend de la limite) ; **26 868 écrit → le mini-match s'arrête** et l'histoire continue (étape 10700 → 10780). Limite du match = 27 000 (15:00) en `0C9D68` (4 copies). IE1 : `0x0CAC40` | 2026-12-05 |
| **Score du match** (buts nous / eux) | `0C9DE8` / `0C9DE9` | `0x020C9DE8` | 1 octet chacun | même (code) | `0CA408` | ✅ | But adverse naturel : photo à « GOAL 0-1 » → `00 01`. Puis écrit en jeu : `00 01` → Défi perdu, `01 00` → Défi gagné (compteurs). **C'est le score qui décide du résultat.** IE1 : `0x0CACC6` (−0xEDE). `0C9DEA` / `0C9DEB`, essayés d'abord, sont autre chose (rôle inconnu) | 2026-12-05 |
| **Personnages de la carte** | `187324` + `D4` × n (position) ; n° à position − `64` | `0x02187324` | s32 × 3, puis u16 | à vérifier | `187944` (hypothèse) | n° vus : 2004, 1106 retrouvés par `play.py talk` (Firestorm) | Rang 0 = le joueur. IE1 : même pas `0xD4` | 2026-12-05 |
| **Score affiché** | `0F9A58` / `0F9A59` (copie `0F9A60`) | `0x020F9A58` | 1 octet chacun | même (code) | `0FA078` | ✅ | `07 05` écrit → « 7 - 5 » à l'écran ; ne change pas le résultat. IE1 : `0x0FA68C` | 2026-12-05 |
| **Défis** (mini-matchs) : joués / gagnés / perdus | `0CA280` / `0CA284` / `0CA288` | `0x020CA284` (gagnés) | u32 chacun | même (code) | `0CA8A0` | ✅ | 1/1/0 après une victoire, 1/0/1 après une défaite naturelle puis une forcée. Mis à jour après l'écran de résultat ; gardés ensuite. Fuite (`0CA28C`) : +1 en fuyant un Défi, « joués » inchangé (C51) | 2026-12-05 |
| **Fiche du match en cours** (copie de `games.dat`, 48 octets) ; mot 6 = mi-temps du coup d'envoi | `0E82FC` ; mot 6 : `0E8308` (u16) | `0x020E82FC` | 24 × u16 | même (Défi de la porte de Raimon) | `0E891C` (hypothèse, +0x620) | ✅ | Mot 0 = équipe adverse (41 Dark Emperors, 40 Mary Times, 31 Gemini Storm, 70 au Défi de la porte), mot 6 = 1, ou 2 pour la 2e partie d'un match coupé par une scène (fiches 16, 24, 25, 28), mot 23 = n° propre (12, 30, 26). Écrite pendant la scène, avant que la phase passe à 1 (lu image par image) ; hors match, une autre fiche peut s'y trouver (équipe 1, mot 6 = `01 01`, C77). Lue par le client pendant un match (D39) | 2026-12-07 (C76) |
| Adversaire du dernier Défi (n° de `games.dat`) | `0CA240` | `0x020CA240` | u16 | même (code) | `0CA860` | 🟡 | 70 pendant « Score the first goal! ». IE1 : `0x0CB11C` | 2026-12-05 |
| **Scène en cours** | `0DFC20` | `0x020DFC20` | u32 | même (code) | `0E0240` | ✅ | 1 pendant un dialogue, une cinématique ou un événement de match ; 0 quand on a la main. IE1 : `0x0E093C` (−0xD1C) | 2026-12-05 |
| **Étape du gestionnaire de scènes** | `0DFC34` | `0x020DFC34` | u32 | même (code) | `0E0254` | ✅ | 2 pendant une scène, 0 sinon (aussi 0 pendant un duel ou un tutoriel de match). IE1 : `0x0E0950` | 2026-12-05 |
| **Scène demandée** (retour à l'écran titre) | `0DFC08` | `0x020DFC08` | u32 | même (code) | `0E0228` | ✅ | Écrire 1 puis 5 dans `0DFC34`, avec le contrôle libre → écran titre ; refait par le client après un dialogue (C52). IE1 : `0x0E0924` (C63). **Pendant un dialogue : à ne pas faire** (IE1 C71 : gel) | 2026-12-05 |
| **Joueurs arrivés dans l'équipe** | `0CA47C` + *i* // 8, bit *i* % 8 (copie `0CA5A8`) | `0x020CA47C` | 1 bit par fiche | même (code) | `0CAA9C` | 🟡 | `FE 1F` au ch. 1 = bits 1–12 (Raimon), comme IE1 (`0x0CB354`, −0xED8) | 2026-12-05 |
| Fiche de joueur n° 0 (Mark) | `0DFCE0` | `0x020DFCE0` | ? | même | `0E0300` | 🔍 | « Mark Evans » juste après la table des coffres, comme IE1 (`0x0E09E0`) | 2026-12-05 |
| Portes de sécurité de l'institut : bits `256 << (carte − 1)` de la variable de script `65591` | `0DB978` (déduit des variables globales) | `0x020DB978` | 2 octets ? | même script | `0DBF98` | 🔍 | Scènes `22092000`–`22092250` (`0x700E` pose, `0x700F` teste), C22 | 2026-12-04 |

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
| `fire_ch01_13_match1_but` | Firestorm EN | 10700 | fin du mini-match après un but | |
| `fire_ch01_14_match1_jeu` | Firestorm EN | 10700 | mini-match en cours, tutoriel « Shooting » ouvert | point de départ pour forcer un résultat |
| `fire_ch01_15_club_10790` | Firestorm EN | 10790 | `mr07b02` Raimon Club Room | |
| `fire_ch01_16_bunker` | Firestorm EN | 10900 | `mr07i01` Governor's Bunker, scène | |
| `fire_ch01_17_enemies` | Firestorm EN | 10950 | écran d'avant-Défi contre « Enemies » | |
| `fire_ch01_18_raimon_11000` | Firestorm EN | 11000 | `mr07b02`, on a la main | |
| `fire_ch01_19_carte_umbrella` | Firestorm EN | 11000 | carte générale | |
| `fire_ch01_20_umbrella_11200` | Firestorm EN | 11200 | `mr08b01` Umbrella Junior High, on a la main | |
| `fire_ch01_21_gemini` | Firestorm EN | 11200 | « Get your stylus ready! » du 1er match contre Gemini Storm | |
| `fire_ch01_22_gemini_jeu` | Firestorm EN | 11200 | 1er match en cours | |
| `fire_ch01_23_gemini2` | Firestorm EN | 11200 | « Get your stylus ready! » du 2e match (défaite imposée) | |
| `fire_ch01_24_hopital_11300` | Firestorm EN | 11300 | `mr07i03` Hospital 1F, on a la main | |
| `fire_ch01_25_raimon_11500` | Firestorm EN | 11500 | `mr07b04` Raimon Gate reconstruit | |
| `fire_ch01_26_gare` | Firestorm EN | 11500 | `mr02b07` Inazuma Station | |
| `fire_ch01_27_complet_11900` | Firestorm EN | 11900 | `mr02b05` Mark's Street | |
| `fire_ch01_28_raimon_12100` | Firestorm EN | 12100 | `mr07b04`, avant la fin du ch. 1 | |
| `fire_ch02_01_bus_20130` | Firestorm EN | 20130 | `mr99i03` bus Inazuma | |
| `fire_ch02_02_bus_20150` | Firestorm EN | 20150 | bus | |
| `fire_ch02_03_carte_japon` | Firestorm EN | 20150 | carte du Japon (Tokyo, Nara) | |
| `fire_ch02_04_nara_20200` | Firestorm EN | 20200 | `mr09b03` Nara - East | |
| `fire_ch02_05_nara_20300` | Firestorm EN | 20300 | Nara - West | |
| `fire_ch02_06_nara_20400` | Firestorm EN | 20400 | Nara - East | |
| `fire_ch02_07_nara_20500` | Firestorm EN | 20500 | Nara - West | |
| `fire_ch02_08_secret_service` | Firestorm EN | 20500 | avant le match contre le Secret Service | |
| `fire_ch02_09_statue_20550` | Firestorm EN | 20550 | `mr09b02` statue | |
| `fire_ch02_10_carte_nara_20600` | Firestorm EN | 20600 | carte de Nara | |
| `fire_ch02_11_tv_20700` | Firestorm EN | 20700 | `mr09b05` Deer TV Entrance | |
| `fire_ch02_12_bus_20800` | Firestorm EN | 20800 | bus, « Use the Connection System » | |
| `fire_ch02_13_connection` | Firestorm EN | 20800 | machine « Connection Map » | |
| `fire_ch02_14_conwell` | Firestorm EN | 20800 | bus, Conwell en cours de recrutement | |
| `fire_ch02_08b_ss_mi_temps` | Firestorm EN | 20500 | Secret Service, avant le coup d'envoi de la 2e mi-temps, 0-3 | remplacements du tutoriel faits |
| `fire_ch02_08c_ss_perdu_fin` | Firestorm EN | 20500 | Secret Service, écran « Full Time » perdu | |
| `fire_ch02_20_defi_debut` | Firestorm EN | 20500 | `mr09b04`, début d'un Défi au hasard (« The Hind Legs ») | |
| `fire_ch02_21_defi_fuir_commencer` | Firestorm EN | 20500 | même Défi, écran Run away / Start | |
| `frf_titre` | Tempête de Feu | — | écran titre | |
| `frf_ch01_01_rue` | Tempête de Feu | 10500 | `mr02b05`, on a la main | nom de sauvegarde « 1 » |
| `blizf_titre` | Tempête de Glace | — | écran titre | |
| `blizf_ch01_01_rue` | Tempête de Glace | 10500 | `mr02b05`, on a la main | |
| `bliz_titre` | Blizzard EN | — | écran titre, sans sauvegarde | |
| `bliz_ch01_01_chambre` | Blizzard EN | 10100 | `mr07i02` Mark's Room, dialogue d'ouverture | nom de sauvegarde « a » |
| `bliz_ch01_02_rue` | Blizzard EN | 10500 | `mr02b05` Mark's Street, on a la main | |
| `bliz_ch01_03_rue_sauvee` | Blizzard EN | 10500 | idem, après Continue | **modifié** : compteur `0DFCC0` = `DE AD BE EF`, Mineral water ×5 ; la SaveRAM de Claude (Blizzard) contient cette partie |

## Matchs amicaux, « Extra Competition Route » (C82)

| Donnée | Offset EN | Français | Type | Statut |
|---|---|---|---|---|
| Victoires et meilleure note de la case *n* | `0CA76C` + 2 × *n* | + `0x620` | u16 : victoires << 5 \| note (4 B, 8 A, 12 S) | ✅ |
| Équipes connues (1 bit par case) | `0CA7B0` | `0CADD0` | u32 | lu |
| Cases atteignables (1 bit par case) | `0CA7B8` | `0CADD8` | u32 | lu |

## Joueurs et réseau de relations (C89)
| Adresse DS | Taille | Contenu | Statut |
|---|---|---|---|
| `0x020CA47C` | 300 octets | joueur recruté : bit « fiche » de `unitbase.dat` ; français `+0x620` | ✅ |
| `0x020CA350` | 300 octets | joueur affronté en match (« come across ») : ouvre la recherche des recrues locales (C91) | ✅ |
| `0x020CA5A8` | 300 octets | joueurs vus (adversaires compris) | hypothèse |
| `0x020CA75A` | octet | n° de la dernière case scoutée sur la carte du réseau | 🟡 |
| `0x020DB8D4` / `D8` | u32 | variables 65550 (3 = joueur à aller voir) et 65551 (son n°) | 🟡 |

## Points d'attente des chapitres (C81)

| Chapitre retenu | Étape calme | Valeur écrite pour retenir | La suite se déclenche |
|---|---|---|---|
| 2 | 20130 | 20129 | parler à Mr Veteran (perso 1118) dans le bus `mr99i03` |
| 3 | 30150 | 30149 | idem |
| 4 | 40150 | 40149 | idem |
| 5 | 50110 | 50109 | idem |
| 6 | 60200 | 60199 | idem |
| 7 | 70150 | 70149 | idem |
| 8 | 80150 | 80149 | idem |
| 9 | 90200 | 90199 | parler à Lina (perso 1301) dans le bus |
| 10 | 100150 | 100149 | choisir une région sur la carte du Japon depuis le bus |

