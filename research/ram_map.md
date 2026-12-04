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
| Copie de l'en-tête de la cartouche (titre, code du jeu à +0x0C, révision à +0x1E) | `3FFE00` | `0x027FFE00` | 0x200 | même | même | 🔍 | Matériel DS, vrai pour tous les jeux ; vu dans IE1 (IE1 C46) | 2026-12-04 |
| Coffres ouverts : bit `n & 7` de l'octet +0x6AAC + n / 8 de l'objet du terrain (n = n° du coffre ; nombre de coffres à +0x6AA4) | objet à trouver | ? | 128 octets | même code | même code | 🔍 | Code ARM9 `0x02053D20` (test) et `0x02053F2C` (pose), C19 | 2026-12-04 |
| Portes de sécurité de l'institut : bits `256 << (carte − 1)` de la variable de script `65591` | variable à situer | ? | 2 octets ? | même script | même script | 🔍 | Scènes `22092000`–`22092250` (`0x700E` pose, `0x700F` teste), C22 | 2026-12-04 |

## États nommés de Claude

Dossier `ie2_research\states\` (ordres `save <nom>` / `load <nom>`). Un état par étape de l'histoire, nommé
`<version>_chXX_NN_<étape>` (ex. `fire_ch01_01_debut`).

| Nom | Version | StoryFlag | Où | Remarque |
|---|---|---|---|---|
