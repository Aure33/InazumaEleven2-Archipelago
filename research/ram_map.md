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
| Copie de l'en-tête de la cartouche (titre, code du jeu à +0x0C, révision à +0x1E) | `3FFE00` | `0x027FFE00` | 0x200 | même | même | 🔍 | Matériel DS, vrai pour tous les jeux ; vu dans IE1 (IE1 C46) | 2026-12-04 |
| Coffres ouverts : bit `n & 7` de l'octet +0x6AAC + n / 8 de l'objet du terrain (n = n° du coffre ; nombre de coffres à +0x6AA4) | objet à trouver | ? | 128 octets | même code | même code | 🔍 | Code ARM9 `0x02053D20` (test) et `0x02053F2C` (pose), C19 | 2026-12-04 |
| Portes de sécurité de l'institut : bits `256 << (carte − 1)` de la variable de script `65591` | `0DB978` (déduit des variables globales) | `0x020DB978` | 2 octets ? | même script | même script | 🔍 | Scènes `22092000`–`22092250` (`0x700E` pose, `0x700F` teste), C22 | 2026-12-04 |

## États nommés de Claude

Dossier `ie2_research\states\` (ordres `save <nom>` / `load <nom>`). Un état par étape de l'histoire, nommé
`<version>_chXX_NN_<lieu>` (ex. `fire_ch01_01_maison`). Les captures `manuel_NN` de `dumps\` viennent des états faits par `save` (photo mémoire automatique).

| Nom | Version | StoryFlag | Où | Remarque |
|---|---|---|---|---|
| `fire_titre` | Firestorm EN | — | écran titre, sans sauvegarde (« New Game » seul) | point de départ d'une nouvelle partie |
| `fire_ch01_01_maison` | Firestorm EN | 10100 | `mr02i12` Mark's House, on a la main | nom de sauvegarde « D » |
| `fire_ch01_02_rue` | Firestorm EN | 10500 | `mr02b05` Mark's Street, on a la main | tâche « Training starts today! Head to the river bank! » |
| `bliz_titre` | Blizzard EN | — | écran titre, sans sauvegarde | |
| `bliz_ch01_01_chambre` | Blizzard EN | 10100 | `mr07i02` Mark's Room, dialogue d'ouverture | nom de sauvegarde « a » |
| `bliz_ch01_02_rue` | Blizzard EN | 10500 | `mr02b05` Mark's Street, on a la main | |
