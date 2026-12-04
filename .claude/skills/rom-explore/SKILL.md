---
name: rom-explore
description: Méthode pour lire la ROM d'Inazuma Eleven 2 (DS) sans émulateur : fichiers et tables (ndspy), scripts SSD (ssd.py), textes, code ARM9 et overlays (capstone, rom_find.py), comparaison Firestorm / Blizzard / anglais / français. À utiliser avant toute recherche en mémoire, pour trouver un format de fichier, une table de noms, une commande de script ou la fonction qui écrit une valeur.
---

# Lire la ROM (Inazuma Eleven 2)

Toujours sur les **copies de Claude** (`/mnt/c/Users/aurej/archipelago/ie2_research/ie2_*.nds`), jamais sur
`D:\Rom DS`. Python : `research/.venv/bin/python`. ROM de travail : `IE2_ROM=fire_en|bliz_en|fire_fr|bliz_fr`
(`research/scripts/paths.py`). Rien de la ROM ne va dans Git : seulement des noms, des nombres et des constats, avec
leur source.

## 1. Partir d'IE1
IE1 a le même moteur. Avant de chercher, regarder ce qu'IE1 a trouvé pour la même chose :
- `research/lecons_ie1.md` (résumé) ;
- puis le journal d'IE1 (`~/Coding/ArchipelagoRom/InazumaEleven-Archipelago/research/decisions.md`) ;
- et ses scripts (`research/scripts/extract_rom_data.py`, `map_boxes.py`, `minimap.py`, `story_steps.py`).
Reprendre leur méthode, et revérifier chaque format sur IE2.

## 2. Fichiers et tables
```python
import ndspy.rom
from paths import ROM
rom = ndspy.rom.NintendoDSRom(ROM.read_bytes())
data = rom.getFileByName("data_iz/logic/en/item.dat")
```
- `ndspy.lz10.decompress` pour les `.pac_` et les entrées de paquet compressées. Les paquets `.pkh` / `.pkb` se lisent
  avec `ssd.read_pack`, qui suppose du LZ10 : `mr_mbld.pkb` et `mrobj.pkb` ne le sont pas, à lire en brut.
- Dossiers par langue : `en/`, `fr/`. Paires propres à chaque version : suffixes `B` / `F` (`PracticeDataB.dat`…),
  choisies par `IZ_TYPE` de `INAZUMA.INI`.
- Une table : chercher sa taille de fiche (taille du fichier / nombre attendu), puis recouper un champ avec un nom
  connu.

## 3. Scripts SSD
- `ssd.parse(données)` : instructions (opcode, arguments typés, textes).
- `eve.pkb` : événements, n° = clé du paquet ; `evet.pkb` : leurs textes.
- Débuts de chapitre `21010000` … `21110000`.
- Commandes connues d'IE1 : tableau du §1 de `lecons_ie1.md`. Chercher qui utilise une commande :
  `rom_find.py opcode 4037`. Une commande inconnue : son cas dans l'aiguillage des `0x40xx`, cas = opcode − 0x4001.

## 4. Code ARM
- ARM9 décompressé : `ndspy.code.MainCodeFile(rom.arm9, 0x02000000, rom.arm9PostData).save(compress=False)`.
- Overlays : `rom.loadArm9Overlays()` (adresse de chargement `.ramAddress`).
- `rom_find.py arm <adresse> <n> [overlay]` désassemble ; `rom_find.py callers <adresse>` donne les BL vers une
  fonction et les mots égaux à l'adresse ; `rom_find.py text "<texte>"` trouve un texte dans les fichiers.
- Pour trouver où une valeur est rangée en mémoire : trouver la fonction qui la manipule par une constante (n°
  d'objet, n° de script, texte affiché), puis lire l'adresse de base qu'elle charge (`ldr rX, =0x020…`).
- Bornes de la BSS : paramètres du module ARM9, à côté de la signature `0xDEC00621 0x2106C0DE` (IE1 C51). Comparer
  ces bornes entre versions donne le décalage des adresses.

## 5. Comparer les versions
- Fire / Blizzard : mêmes fichiers (C2). Pour une table, comparer les deux ROM octet par octet ; pour le code, l'ARM9
  et l'overlay 14 diffèrent.
- Anglais / français : mêmes tables dans `en/` / `fr/`, code décalé (ARM9 FR plus long de 0x620).

## 6. Noter
- Constat (C) ou décision (D) dans `research/decisions.md`, avec la méthode (« lecture de la ROM, fichier X »).
- Un nom tiré de la ROM va dans `research/rom_names.md` **par le script d'extraction**, jamais à la main (IE1 D19).
- Un outil réutilisable va dans `research/scripts/`, avec un test dans `research/tests/` qui n'a pas besoin de la ROM.
