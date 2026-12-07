---
name: live-test
description: Procédure d'essai réel d'Inazuma Eleven 2 avec Archipelago (serveur dans WSL, BizHawk Client et BizHawk de recherche sous Windows, ROM de Claude), avec les vérifications de sécurité pour ne jamais gêner la partie de l'utilisateur. À utiliser pour vérifier le client, un objet reçu, un lieu envoyé, le DeathLink, le fichier .apie2 ou le pack PopTracker.
---

# Essai réel (Inazuma Eleven 2)

Le modèle est IE1 : `tools/live_test.sh`, `tools/friend.py`, `tools/mass_seeds.py` du dépôt
`~/Coding/ArchipelagoRom/InazumaEleven-Archipelago`. Ils sont à reprendre ici au jalon M3/M4 ; adapter les noms
(`inazuma_eleven_2`, `ie2_research`).

## 0. Sécurité (à chaque fois)
1. **L'utilisateur ne joue pas** : sinon, lui demander avant.
2. **Aucun programme de l'utilisateur ne doit pouvoir se brancher sur l'essai** :
   `powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'EmuHawk|Archipelago|poptracker' } | Select ProcessId,CommandLine"`.
   - Un `C:\ProgramData\Archipelago\…` (son Launcher ou son BizHawk Client) ouvert : **ne pas lancer**. Son client se
     brancherait sur le BizHawk de Claude (port 43055) et se déconnecterait de sa room (arrivé sur IE1 le
     2026-12-04). Lui demander de le fermer.
   - Ne jamais fermer un de ses programmes. Fermer les siens : par PID, après avoir vérifié la ligne de commande.
3. Utiliser seulement les copies de Claude :
   - `C:\Users\aurej\archipelago\Archipelago-research` (son `host.yaml` est à Claude) ;
   - `C:\Users\aurej\archipelago\BizHawk-research` ;
   - `C:\Users\aurej\archipelago\PopTracker-research` ;
   - les ROM `ie2_research\ie2_*.nds`.
4. Remplacer l'apworld de `Archipelago-research\custom_worlds` seulement quand son BizHawk Client est fermé.
5. Ne pas toucher à `C:\ProgramData\Archipelago` (celui de l'utilisateur) sauf demande explicite.

## 1. Seed
1. YAML d'IE2 (modèle de la release `dev` ou du clone), plus un 2e jeu simple (APQuest) si besoin.
2. Générer dans WSL :
   `cd ~/Coding/ArchipelagoRom/Archipelago && .venv/bin/python Generate.py --player_files_path <dossier> --outputpath <dossier>`.
3. Garder le zip et le `.apie2` hors du dépôt : scratchpad, ou `ie2_research\live\`.

## 2. Serveur et client
- Serveur dans WSL : `live_test.sh server <fichier .archipelago>` (port 38281). Le client Windows le voit par
  `localhost`.
- BizHawk de recherche avec la ROM et `connector_bizhawk_generic.lua`, ou bien ouverture du `.apie2` par le Launcher
  de recherche : `ArchipelagoLauncher.exe "<fichier .apie2>"`.
- Client en mode texte piloté depuis WSL (`live_test.sh client`, `to-client`, `logs`), ou client graphique (son
  journal est dans `Archipelago-research\logs\BizHawkClient_*.txt`).

## 3. Vérifier
- Lieu envoyé (coffre ouvert), objet reçu (inventaire), objet d'origine repris, rechargement sans doublon, lieux
  ouverts hors ligne renvoyés, objectif.
- DeathLink : `friend.py` (faux 2e joueur), dans les deux sens, sans écho.
- Pack PopTracker, **sans souris** (C79) : `poptracker.exe --load-pack ap_inazuma_eleven_2 --pack-variant standard
  --ap-host localhost:38281 --ap-slot Mark` (PopTracker de Claude, sauvegarder puis remettre
  `portable-config\PopTracker\PopTracker.json` et `pack-conf.json` : il est prêté à l'utilisateur), capture avec
  `winshot.ps1 -Process poptracker -Title ""`. Il ouvre l'onglet de la zone envoyée par le client.
- **Les deux versions** : refaire au moins l'essai de base sur Blizzard, et sur le français une fois les adresses
  connues.

## 4. Après
- Fermer ses programmes, par PID.
- Noter le résultat (C) dans `research/decisions.md`.
- Remettre le `host.yaml` de Claude s'il a été modifié pour l'essai.
