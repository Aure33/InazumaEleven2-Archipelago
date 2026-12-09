# Options du world : proposition (issue #16)

Rédigée dans la nuit du 2026-12-05. **Choix de l'utilisateur le 2026-12-06 (D33)** : DeathLink, paliers de Défis
gagnés, dons de l'histoire pour la v1 ; le reste plus tard.

## Ce que le world a déjà
- **Chapitre visé** (1 à 10) : la partie se gagne à la fin de ce chapitre. 10 = battre les Dark Emperors (D25).

## Options proposées

| Option | Ce que ça fait | Effort | Ce qu'il manque pour la faire | Mon avis |
|---|---|---|---|---|
| **DeathLink** (la mort d'un joueur se propage aux autres) | Toute défaite envoie une mort (pas la fuite, ni les défaites imposées par l'histoire). Reçue en match ou en Défi : 0-40. Reçue ailleurs : au choix (`death_link_penalty`), −20 % de Prestige et d'Amitié (défaut) ou retour à l'écran titre | Moyen | Les adresses sont connues (score, Défis, scène, écran titre, points : à confirmer). Il faut la liste des **défaites voulues par l'histoire** (issue #29) et voir un vrai match à deux mi-temps | **Fait** (D34, C52) |
| **Dons de l'histoire** en lieux (~4) | Recevoir Moonsault, Megaton Head, le Promise pendant… envoie un envoi | Petit | Essai en jeu de chaque don (D29) | **Fait** sans option (D36, C55) : 5 dons, Moonsault et Inazuma Drop exclus (en vente) |
| **Paliers de Défis gagnés** | Un envoi à 1, 3, 5, 10… Défis gagnés (les mini-matchs au hasard) | Petit | Le compteur est connu (`0x020CA284`). Savoir à partir de quel chapitre les Défis arrivent | **Fait** (D35, C53) |
| **Recrues du réseau** (44) | Chaque joueur recruté via le réseau de relations envoie un envoi | Moyen à grand | Où le jeu marque un joueur recruté ; le coût et les conditions de chaque recrue (logique) | Après la première partie à plusieurs |
| **Paliers de recrues** | Un envoi à 1, 3, 5, 10… joueurs recrutés | Petit à moyen | Où le jeu range l'équipe | Plus simple que les 44 recrues une par une |
| **Matchs amicaux** | Gagner contre une équipe en match libre envoie un envoi | Moyen | Comment IE2 propose ces matchs, où il note la victoire | **Fait** avec les notes (D42, C82) |
| **Techniques de l'histoire bloquées** | Une technique apprise par l'histoire reste inutilisable tant qu'elle n'est pas reçue | Grand | La liste des techniques de l'histoire et la fiche des joueurs en mémoire | Plus tard |
| **Après-jeu** (chapitre 11 et coffres « après la fin ») | Objectif au-delà des Dark Emperors | Moyen | Voir ce que l'après-jeu contient (11 coffres, matchs) | Plus tard |
| **Contenu propre à une version** | Recrues exclusives de Firestorm ou Blizzard | Grand | Un world sans option de version a été choisi (D11) : il faudrait la lire de la ROM | Non pour l'instant |
| **Autres équipes des matchs amicaux** (#76, 2026-12-09) | Les 11 autres équipes du parcours Extra deviennent des lieux (22 avec la note A, 33 avec S), aucun objet nécessaire dessus. Il faut d'abord battre chaque capitaine sur sa carte ([matchs_amicaux.md](matchs_amicaux.md)) | Petit à moyen | Essai en jeu d'une rencontre | **Choisi le 2026-12-09 (D44)** : option `friendly_match_extra_teams`, désactivée par défaut, avec les rangs (#80). Les 67 équipes Premium (après la fin) : avec l'objectif « finir la route Premium » seulement (#81) |

## Réponses de l'utilisateur (2026-12-06)
1. Options de la v1 : **DeathLink** (#41), **paliers de Défis gagnés**, **dons de l'histoire** (#14). D33.
2. Fuite d'un Défi juste après une mort reçue : **elle annule la mort, comme dans IE1** (c'est une partie entre amis).
   Idée gardée pour plus tard : faire payer les 20 % à la fuite. D32.
3. Avec 0 point, une mort ne coûte rien ; recharger la sauvegarde annule la perte : **accepté** (« si ça triche, tant
   pis »). D32.
