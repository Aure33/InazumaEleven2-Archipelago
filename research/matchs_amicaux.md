# Les autres équipes des parcours de matchs amicaux (#76)

Lu dans la ROM anglaise le 2026-12-09 (C93, C94), **pas encore essayé en jeu**, sauf Occult (C93). Les 5 tables
`PracticeGame0..4` sont identiques sur Firestorm et Blizzard, sauf 2 équipes du parcours Premium 3.

## Parcours « Extra » : 23 équipes, dont 12 déjà dans le world
Les 11 autres, en 2 branches. Pour qu'une équipe apparaisse sur le parcours, on parle à son capitaine sur sa carte et
on le bat (script `250307xx`). Chaque capitaine n'est là qu'après la victoire sur le précédent de sa branche, à partir
de l'étape 20550 (ch. 2). Pour jouer l'équipe sur le parcours, il faut aussi avoir battu la précédente sur le parcours.

| Branche | Case | Équipe | Capitaine | Carte | Chapitre du lieu |
|---|---|---|---|---|---|
| A | 2 | Umbrella | Joe Ingram | Umbrella Junior High | 3 |
| A | 1 | Inazuma Kids FC | Millie Moonlight | River Bank Pitch | 3 |
| A | 6 | Street Sally's | Samantha Moonlight | Shopping Area Pitch | 3 |
| B | 4 | Wild | Hugo Tallgeese | Deer Park - Statue | 3 |
| B | 8 | Brainwashing | Thomas Feldt | Northern Ridge | 4 |
| B | 9 | Otaku | Sam Idol | Maid Café | 4 |
| B | 10 | Royal Academy | Peter Drent | Royal Academy Gate | 7 (refuse avant le ch. 6) |
| B | 11 | Shuriken | Sail Bluesea | Kyoto - Main Street | 7 |
| B | 17 | Farm | Albert Green | Old Park | 8 |
| B | 18 | Kirkwood | Tyler Murdock | Forest Entrance | 10 |
| B | 19 | Zeus | (mise par l'histoire au ch. 9) | — | 10 |

La branche B part d'Occult (case 5), que la recrue obligatoire du ch. 2 fait battre. « Chapitre du lieu » (D44) : le
chapitre qui suit celui de la carte (ou de l'équipe précédente, si plus tard), comme pour les équipes de l'histoire, et
au moins 3 (le parcours est proposé à partir du ch. 3).

Le parcours a aussi 4 cases de récompense (pas des matchs) : après Street Sally's, Mary Times (Inazuma bracelet),
Zeus (Old pin badge) et Genesis (Tsunami Boost).

## Parcours « Premium » : 4 parcours, 67 équipes, tous après la fin
| Parcours | Équipes | Proposé par | Condition lue |
|---|---|---|---|
| 1 | 16 | Alpine coach (Alpine - School) | `GameClear` ≥ 2 |
| 2 | 16 | Sue's mother (crêperie d'Osaka) | après le parcours 1 |
| 3 | 19 | Mary Times Coach (Mary Times) | `GameClear` ≥ 1 |
| 4 | 16 | Manny Artic (Secret Warehouse) | `GameClear` ≥ 1 |

`GameClear` (`0x020DB8C8`) passe à 1 à la fin de l'histoire (C71). Ces parcours viennent donc **après l'objectif** de
la partie : leurs victoires n'enverraient plus rien d'utile aux autres joueurs.

## Où le jeu range les parcours (C95)
Un bloc sauvegardé de 420 octets à `0x020CA76C` (`0CA76C` en offset Main RAM) = 5 parcours de **84 octets** (`0x54`) :
parcours *k* = `0CA76C + 84 × k`, 0 = Extra, 1–4 = Premium. Dans chaque parcours : u16 par case (victoires << 5 | note),
masque « équipes connues » à +`0x44`, masque « cases jouables » à +`0x4C`. Lu dans le code (la fonction de chargement
de la sauvegarde copie 26 × 16 + 4 octets ; les lecteurs de l'écran des parcours font `adresse + parcours × 0x54`).
**Pas encore essayé en jeu** : le n° de case des Premium (257 + *n* dans la table) donne-t-il l'indice *n* ?

## Ce que demande le parcours 3 (celui de la branche Chaos)
- L'hôte (Mary Times Coach, à Mary Times) n'apparaît qu'avec `GameClear` ≥ 1, donc après la fin de l'histoire.
- Sa 3e branche (Robot Guards → Prominence / Diamond Dust → **Chaos**) s'ouvre par les scènes du chapitre 11
  (`22501102` / `22511102` ouvre Prominence, `22110900` ouvre Chaos) : il faut avancer dans l'après-jeu.
- Chaos est la dernière équipe de cette branche, puis une case de récompense.

