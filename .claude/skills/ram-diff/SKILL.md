---
name: ram-diff
description: Procédure pour trouver ou confirmer une adresse mémoire d'Inazuma Eleven 2 (DS, Firestorm / Blizzard) dans BizHawk, pilotée par la télécommande (photos avant / après, traçage des accès, écriture sur les états de Claude) et notée dans research/ram_map.md. À utiliser dès qu'on cherche où le jeu range une valeur (coffre ouvert, objet, argent, étape d'histoire, position, état du jeu).
---

# Trouver une adresse mémoire (Inazuma Eleven 2)

Tout se fait :
- sur les copies de recherche (`ie2_research\ie2_fire_en.nds` d'abord, puis `ie2_bliz_en.nds`, puis le français) ;
- dans le **BizHawk de recherche** ;
- sur les **états de Claude** (emplacements 7, 8, 9 et états nommés).

Jamais sur les sauvegardes de l'utilisateur, et seulement quand il ne joue pas.

## 0. Préparer
1. Écrire la cible en une phrase : « l'octet qui passe de X à Y quand j'ouvre le coffre n° N ».
2. **Chercher d'abord dans la ROM** (skill `rom-explore`) : beaucoup d'adresses se lisent dans le code. Repartir de
   la fonction équivalente d'IE1 (`research/lecons_ie1.md` §2), retrouvée par une constante ou un texte. Une adresse
   lue dans le code reste une **hypothèse** tant qu'elle n'est pas vue en jeu.
3. Vérifier que l'utilisateur ne joue pas et qu'aucun de ses BizHawk / BizHawk Client n'est ouvert :
   `powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'EmuHawk|Archipelago' } | Select ProcessId,CommandLine"`.
4. Lancer BizHawk avec la télécommande (et le traçage si besoin, session `.luases` d'IE2, issue #11) :
   `EmuHawk.exe --lua=C:\Users\aurej\archipelago\ie2_research\remote.lua C:\Users\aurej\archipelago\ie2_research\ie2_fire_en.nds`
5. Se placer juste avant l'action et sauver dans un emplacement de Claude : `remote.py "save 9"`.

## 1. Photos avant / après
1. `remote.py "dump avant"`, faire **une seule** action (`press`, `touch`…), puis `remote.py "dump apres"`.
2. Prendre deux photos sans rien faire, pour le bruit : `"dump bruit1" "wait 60" "dump bruit2"`.
3. Comparer les photos (dans `ie2_research\dumps`, `D=/mnt/c/Users/aurej/archipelago/ie2_research/dumps`) :
   - drapeaux : `python3 research/scripts/ram_diff.py flags $D/avant.bin $D/apres.bin $D/bruit2.bin` ;
   - octets : `python3 research/scripts/ram_diff.py diff $D/avant.bin $D/apres.bin --noise $D/bruit1.bin $D/bruit2.bin` ;
   - valeur suivie : `python3 research/scripts/ram_diff.py value 0x0CAD51 1 $D/*.bin`.
4. Recharger (`"load 9"`), refaire l'action, et recommencer jusqu'à moins d'une dizaine de candidats.

## 2. Traçage (qui écrit, qui lit)
1. `python3 research/scripts/trace.py on "W 020CAD51"` (adresse **DS**, avec `02`), puis faire l'action.
2. `python3 research/scripts/trace.py show` : `pc` = instruction qui accède, `lr` = d'où elle a été appelée. Relier
   ces adresses au code désassemblé (`rom_find.py arm`).
3. `python3 research/scripts/trace.py off`.

## 3. Valider
1. Écrire sur l'état de Claude (`remote.py "write 0CAD51 05"`), puis regarder l'effet : menu, porte, coffre.
2. Persistance : sauvegarder **en jeu**, redémarrer (`reboot`), recharger. Même adresse, même valeur ?
3. Pour un drapeau, noter l'octet **et** le bit (bit 0 = 0x01, bit 7 = 0x80).
4. **Deux versions** : refaire la vérification sur Blizzard anglais (même adresse ? hypothèse C2), puis sur le
   français (décalage ? IE1 : EN = FR − 0x560 pour toute la BSS).

## 4. Noter (obligatoire)
Dans `research/ram_map.md`, pour chaque élément : offset Main RAM, adresse DS, taille, sens, Blizzard, français,
statut, comment trouvé, date. Le statut ✅ demande au moins 2 essais concordants en jeu, dont un après rechargement de
la partie. Ajouter le constat (C) dans `research/decisions.md`.

## Pièges connus (IE1)
- Les ordres `read` / `write` prennent un **offset « Main RAM »** (sans `02` : `0CAD51`) ; `trace.py` prend une
  **adresse DS** (`020CAD51`). Adresse DS = 0x02000000 + offset.
- Une téléportation (écrire la position) ne déclenche ni zone ni sortie : il faut **entrer à pied, depuis
  l'extérieur**.
- « Sortez votre stylet ! » : `swipe 60 170 200 40 15`. Clavier du nom : A et Start suffisent.
- Un état pris au tout début d'un chapitre force Mark vers l'objectif : prendre l'état un peu plus loin.
