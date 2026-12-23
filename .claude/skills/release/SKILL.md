---
name: release
description: Publier une version stable du world Inazuma Eleven 2 (world_version, CHANGELOG, PR « Release X.Y.Z », tag vX.Y.Z, vérification de la release GitHub et de ses fichiers). À utiliser quand l'utilisateur demande de publier, ou quand un jalon se termine par une version.
---

# Publier une version (Inazuma Eleven 2)

1. Partir de `main` à jour, propre (`git status`), avec la CI verte.
2. Choisir le numéro :
   - nouvelle fonction → mineure (0.x.0) ;
   - correction → correctif (0.x.y) ;
   - 1.0.0 après la première partie à plusieurs finie (jalon M8).
3. Branche `release/X.Y.Z` :
   - `world_version` dans `worlds/inazuma_eleven_2/archipelago.json` ;
   - dans `CHANGELOG.md`, insérer `## X.Y.Z - AAAA-MM-JJ` (et une phrase de titre) sous `## Unreleased`, qui reste
     vide au-dessus ;
   - lancer les vérifications d'avant commit (`CLAUDE.md`), dont les tests du world et `tools/mass_seeds.py`.
4. Commit « Release X.Y.Z » (avec la ligne Co-Authored-By), push, PR « Release X.Y.Z ». Attendre la CI
   (`gh pr checks <n> --watch`), puis fusionner en squash.
5. `git switch main && git pull`, puis
   `git tag -a vX.Y.Z -m "Release X.Y.Z" && git push origin vX.Y.Z`. Si le tag est refusé par le contrôle des
   permissions, le demander à l'utilisateur.
6. Attendre le workflow `release.yml` (`gh run watch`), puis vérifier `gh release view vX.Y.Z` : l'apworld, le YAML
   et le pack PopTracker (s'il existe) sont présents, et ce n'est pas une pré-version.
7. Lancer `tools/release_pack.sh vX.Y.Z` (d'abord avec `--dry-run`) : il remplace le pack PopTracker de la CI (cases
   grises) par celui qui a les mini-cartes de la ROM (D49). Retélécharger le pack et regarder une image.
8. Mettre à jour `CLAUDE.md` (« État actuel »).
9. Dire à l'utilisateur, en français et en peu de mots, ce que contient la version, avec le lien.
