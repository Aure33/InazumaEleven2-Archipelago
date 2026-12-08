# Noms et nombres tirés des ROM d'Inazuma Eleven 2

**Fichier produit par `research/scripts/extract_rom_data.py` : ne pas le modifier à la main.** Seuls des noms
et des nombres y sont recopiés, avec leur source ; aucun fichier du jeu.

ROM lues (SHA-1 vérifiés) : `fire_en` `e4fc850fb5e574d5cce7b33ea333a4851eaea061`, `bliz_en` `18f2efd017f9e17779dbbb2c6834fd5e46b7459c`, `fire_fr` `233487cc3526194a40cc0f83e6b69b771c48eb31`. Noms anglais = Firestorm anglais (`BEEP`) ; noms français = Tempête de Feu (`BEEF`).

## Formats

| Fichier | Format (IE2) |
|---|---|
| `data_iz/logic/<langue>/item.dat` | fiches de 48 octets, n° = identifiant de l'objet ; nom sur 32 octets, catégorie à l'octet 33 |
| `data_iz/script/treasurebox.dat` | u32 nombre de cases (1024) + 12 octets, puis cases de 16 octets : 4 × (u16 objet, u16 quantité). Le coffre n° n lit la case n − 1 ; paire 0 sur Firestorm, paire 1 sur Blizzard si elle n'est pas vide (`IZ_TYPE`, C16) |
| `data_iz/script/mrobj.pkh/.pkb` | paquet non compressé, un fichier par carte (n° = code de carte, C7) : u32 nombre + 12 octets, puis fiches de 56 octets ; octet 0 = n° dans la carte, octet 1 = type (3 = coffre), u32 n° de coffre à +0x28 |
| `data_iz/script/<langue>/mr_mbld.pkh/.pkb` | scripts SSD des cartes, paquet non compressé ; un coffre = boîte `0x4020` puis `0x4021 (4, n° dans la carte, 0, 1)` |
| `data_iz/script/<langue>/eve.pkh/.pkb`, `evet` | scripts des événements (LZ10) et leurs textes ; texte = u16 n° d'instruction, u16 sorte, u16 taille, u16 rang, texte |
| `data_iz/logic/<langue>/shop.dat` | 32 u16 par boutique (objets vendus, puis des zéros), dans l'ordre des lignes de `ShopName.dat` (cp932, ligne 0 = « ダミー ») |
| porte (`mr_mbld`) | `0x4021` à 24 arguments : carte d'arrivée = texte, argument n° 22 = clé exigée (0 = aucune) ; sortie = `0x4027`, carte d'arrivée = texte |
| `data_iz/logic/games.dat` | fiches de 48 octets ; u16 n° 0 = équipe adverse |
| `data_iz/logic/<langue>/team.pkh/.pkb` | `.pkh` : u32 n° d'équipe dès `0x30` ; `.pkb` : fiches de 320 octets, nom sur 32 octets |
| `data_iz/logic/<langue>/command.dat` / `.STR` | fiches de 28 octets, u16 à l'octet 20 = case du nom dans `command.STR` (cases de 32 octets) |
| `data_iz/logic/<langue>/JinmyakuData.dat` | réseau : cases (joueurs et jalons), liens et consignes (format dans `read_network`, C88) |
| scripts `2504xxxx` (arrivée sur une carte) | `0x4037 (1, « mrXXyYY_mn », nom du lieu, …)` : nom officiel affiché sur la mini-carte |
| `data_iz/logic/<langue>/gmapbase_01–10.dat` | 128 noms japonais (cp932) de 18 octets, n° = case ; `_01` = régions 1–9, `_02` … `_10` = zones de chaque région (n° 13 … 110) |
| `eve25010100` (carte générale) | un cas `0x600D (2, zone)` par zone, carte d'arrivée = texte de `0x4019`, choisie selon l'étape de l'histoire (variable 65541) |
| ouvertures (scripts `21CC0000`, `22CCxxxx`) | drapeau k posé par `0x4054 (1, k, k)`, directement ou par une fonction locale : k = 1–9 ouvre la région k, k = 13–110 ajoute la zone k ; sans les fonctions de débogage (« ■dbg_ ») |
| fonctions locales | `0x3001 (n, 0x20xx, paramètres…)` déclare la commande 0x20xx du script ; son n° change d'un script à l'autre : son rôle se lit dans son corps (C26) |

## Objets

Source : `item.dat`. 610 objets nommés : 273 manuel, 81 crampons, 79 maillot, 51 gants, 34 objet clé, 30 bracelet, 23 formation offensive, 13 pendentif, 10 formation défensive, 5 note, 4 boisson, 4 barre, 2 points, 1 nourriture.

| N° | Catégorie | Nom (EN) | Nom (FR) |
|---|---|---|---|
| 1 | boisson | Mineral water | Eau minérale |
| 2 | boisson | Sports drink | Boisson de sport |
| 3 | boisson | Super water | Cocktail vitaminé |
| 9 | boisson | Milk | Lait |
| 11 | barre | Cookie bar | Barre de céréales |
| 12 | barre | Stamina bar | Barre énergétique |
| 13 | barre | Hyper bar | Super tablette |
| 16 | barre | Rice ball | Boulette de riz |
| 21 | nourriture | Fine veggies | Brochette |
| 36 | note | Football magazine | Magazine de foot |
| 37 | note | Yosemite's notes | Note sur Yosemite |
| 38 | note | Gladstone's notes | Note sur Gladstone |
| 39 | note | Builder's notes | Note sur Builder |
| 41 | note | Stag beetle | Scarabée |
| 62 | objet clé | Level 1 card key | Carte magnétique n°1 |
| 63 | objet clé | Level 2 card key | Carte magnétique n°2 |
| 64 | objet clé | Level 3 card key | Carte magnétique n°3 |
| 65 | objet clé | Level 4 card key | Carte magnétique n°4 |
| 66 | objet clé | Mysterious key | Clé mystérieuse |
| 67 | objet clé | Computer room key | Clé de la salle info. |
| 68 | objet clé | Baseball club key | Clé du club de base-ball |
| 69 | objet clé | Tennis club key | Clé du club de tennis |
| 70 | objet clé | Athletics club key | Clé du club d'athlétisme |
| 71 | objet clé | Cycling club key | Clé du club de cyclisme |
| 72 | objet clé | Dojo key | Clé du dojo |
| 73 | objet clé | Swimming club key | Clé du club de natation |
| 74 | objet clé | Gym key | Clé du gymnase |
| 75 | objet clé | Tower hut key | Clé cabane de la tour |
| 76 | objet clé | Gym storeroom key | Clé remise du gymnase |
| 77 | objet clé | Secret warehouse key | Clé du hangar secret |
| 78 | objet clé | Lighthouse room key | Clé du phare |
| 81 | objet clé | Club notebook | Carnet tactique |
| 82 | objet clé | Racy comic | Magazine coquin |
| 83 | objet clé | Strange device | Etrange machine |
| 84 | objet clé | Scrap of manual | Page déchirée |
| 85 | objet clé | Hacking records | Archives de piratage |
| 86 | objet clé | Sonny's note | Note de Sonny |
| 87 | objet clé | Sonny's documents | Preuves de Sonny |
| 88 | objet clé | Deer crackers | Délices des daims |
| 89 | objet clé | Ambrosia | Nectar |
| 90 | objet clé | Big boots | Grandes chaussures |
| 91 | objet clé | Shadow lizard | Shadosaurus cimmerii |
| 92 | objet clé | Cloister Strip | Uniforme Cloître |
| 93 | objet clé | Memory boots | Crampons fétiches |
| 94 | objet clé | Secret Scrapbook | Cahier caché |
| 95 | objet clé | Mystery pendant | Pendentif mystérieux |
| 96 | objet clé | Old pin badge | Vieux badge |
| 97 | objet clé | Sunglasses | Lunettes de soleil |
| 101 | maillot | Raimon kit | Maillot Raimon |
| 102 | maillot | Royal Academy kit | Maillot Royal Aca. |
| 103 | maillot | Occult kit | Maillot Occulte |
| 104 | maillot | Wild kit | Maillot Wild |
| 105 | maillot | Brainwashing kit | Maillot Cybertech |
| 106 | maillot | Otaku kit | Maillot Otaku |
| 107 | maillot | Shuriken kit | Maillot Shuriken |
| 108 | maillot | Farm kit | Maillot Terria |
| 109 | maillot | Kirkwood kit | Maillot Kirkwood |
| 110 | maillot | Zeus kit | Maillot Zeus |
| 111 | maillot | Kids kit | Maillot Inazuma KFT |
| 112 | maillot | Umbrella kit | Maillot Umbrella |
| 113 | maillot | Street Sally's kit | Maillot S. Sally's |
| 114 | maillot | Classic kit | Maillot de vétéran |
| 115 | maillot | Chaos kit | Maillot Chaos |
| 116 | maillot | Rain kit | Maillot de la pluie |
| 117 | maillot | Battle kit | Maillot de combat |
| 118 | maillot | Tough kit | Maillot dur à cuire |
| 119 | maillot | Techno kit | Maillot disco |
| 120 | maillot | Intense kit | Maillot de fougue |
| 121 | maillot | Flurry kit | Maillot coup de vent |
| 122 | maillot | Abyss kit | Maillot des abîmes |
| 123 | maillot | Fortified kit | Maillot armure |
| 124 | maillot | Ocean kit | Maillot du large |
| 125 | maillot | Prestige kit | Maillot de passion |
| 126 | maillot | Clawed kit | Maillot bestial |
| 127 | maillot | Graft kit | Maillot de ténacité |
| 128 | maillot | Sunset kit | Maillot crépuscule |
| 129 | maillot | Majestic kit | Maillot de champion |
| 130 | maillot | Victory kit | Maillot de victoire |
| 131 | maillot | Youth kit | Maillot de jouvence |
| 132 | maillot | Gentleman's kit | Maillot de gentleman |
| 133 | maillot | Three star kit | Maillot 3 étoiles |
| 134 | maillot | Princely kit | Maillot top-modèle |
| 135 | maillot | V sign kit | Maillot en ”V” |
| 136 | maillot | Kung fu kit | Maillot de kung-fu |
| 137 | maillot | Inazuma kit | Maillot Inazuma |
| 138 | maillot | Quality kit | Maillot de choix |
| 139 | maillot | Refined kit | Maillot altier |
| 140 | maillot | Flame kit | Maillot de feu |
| 141 | maillot | Flash kit | Maillot Inabikari |
| 142 | maillot | Veteran's kit | Tenue des anciens |
| 143 | maillot | Meadow kit | Maillot champêtre |
| 151 | crampons | Raimon boots | Crampons Raimon |
| 152 | crampons | Royal boots | Cram. Royal Academy |
| 153 | crampons | Black magic boots | Crampons Occulte |
| 154 | crampons | Wild boots | Crampons Wild |
| 155 | crampons | Hypno boots | Crampons Cybertech |
| 156 | crampons | Otaku boots | Crampons Otaku |
| 157 | crampons | Ninja boots | Crampons Shuriken |
| 158 | crampons | Farm boots | Crampons Terria |
| 159 | crampons | Kirkwood boots | Crampons Kirkwood |
| 160 | crampons | Divine boots | Crampons Zeus |
| 161 | crampons | Kids boots | Crampons Inazuma KFT |
| 162 | crampons | Umbrella boots | Crampons Umbrella |
| 163 | crampons | Sally's boots | Crampons Street Sally's |
| 164 | crampons | Classic boots | Crampons de vétéran |
| 165 | crampons | Prestige boots | Crampons de passion |
| 166 | crampons | Victory boots | Crampons de victoire |
| 167 | crampons | Falcon shoes | Crampons de 7 lieues |
| 168 | crampons | Impact shoes | Crampons de choc |
| 169 | crampons | Inazuma boots | Crampons d'Inazuma |
| 170 | crampons | Blue sky boots | Crampons ciel bleu |
| 171 | crampons | Youth boots | Crampons de jouvence |
| 172 | crampons | Smart boots | Crampons tendance |
| 173 | crampons | Regular shoes | Crampons répandus |
| 174 | crampons | Master shoes | Crampons de spécialiste |
| 175 | crampons | Winged boots | Crampons ailés |
| 176 | crampons | Wonder boots | Crampons merveilleux |
| 177 | crampons | Graft boots | Crampons de ténacité |
| 178 | crampons | Spirit boots | Cram. de véhémence |
| 179 | crampons | Flame boots | Crampons de feu |
| 180 | crampons | Surge boots | Crampons de bravoure |
| 181 | crampons | Flash boots | Crampons Inabikari |
| 182 | crampons | Formal shoes | Chaussures noires |
| 183 | crampons | Layton's shoes | Chaussures Layton |
| 184 | crampons | F-Alius | Alius Academy |
| 201 | gants | Raimon gloves | Gants Raimon |
| 202 | gants | Royal gloves | Gants Royal Academy |
| 203 | gants | Black magic gloves | Gants Occulte |
| 204 | gants | Wild gloves | Gants Wild |
| 205 | gants | Hypno gloves | Gants Cybertech |
| 206 | gants | Otaku gloves | Gants Otaku |
| 207 | gants | Ninja gloves | Gants Shuriken |
| 208 | gants | Farm gloves | Gants Terria |
| 209 | gants | Kirkwood gloves | Gants Kirkwood |
| 210 | gants | Divine gloves | Gants Zeus |
| 211 | gants | Kids gloves | Gants Inazuma KFT |
| 212 | gants | Umbrella gloves | Gants Umbrella |
| 213 | gants | Sally's gloves | Gants Street Sally's |
| 214 | gants | Classic gloves | Gants de vétéran |
| 215 | gants | Youth gloves | Gants de jouvence |
| 216 | gants | Memento gloves | Gants du souvenir |
| 217 | gants | Flame gloves | Gants de feu |
| 218 | gants | Pretty gloves | Gants mignons |
| 219 | gants | Inazuma gloves | Gants d'Inazuma |
| 220 | gants | Victory gloves | Gants de victoire |
| 221 | gants | Prestige gloves | Gants de passion |
| 231 | gants | Flash gloves | Gants d'Inabikari |
| 241 | bracelet | Health bracelet | Bracelet solide |
| 242 | bracelet | Strength bracelet | Bracelet robuste |
| 243 | bracelet | Guard bracelet | Bracelet protecteur |
| 244 | bracelet | Muscle bracelet | Bracelet de force |
| 245 | bracelet | Courage bracelet | Bracelet de combattant |
| 246 | bracelet | Dirty bracelet | Bracelet sale |
| 247 | bracelet | Flame bracelet | Bracelet enflammé |
| 248 | bracelet | Safety bracelet | Bracelet bienfaiteur |
| 249 | bracelet | Sacred bracelet | Bracelet sacré |
| 250 | bracelet | Lucky bracelet | Bracelet du bonheur |
| 251 | bracelet | Youth bracelet | Bracelet de jouvence |
| 252 | bracelet | Shield bracelet | Bracelet bouclier |
| 253 | bracelet | Victory bracelet | Bracelet de victoire |
| 254 | bracelet | Inazuma bracelet | Bracelet d'Inazuma |
| 255 | bracelet | Life bracelet | Bracelet de vivacité |
| 256 | bracelet | Popular bracelet | Bracelet populaire |
| 257 | bracelet | Wish bracelet | Bracelet d'espoir |
| 258 | bracelet | Fervour bracelet | Bracelet costaud |
| 259 | bracelet | Plain bracelet | Bracelet sobre |
| 260 | bracelet | Flashy bracelet | Bracelet clinquant |
| 261 | bracelet | Gaudy bracelet | Bracelet voyant |
| 265 | pendentif | Promise pendant | Pendentif du serment |
| 266 | pendentif | Bronze FP pendant | Pendentif PE bronze |
| 267 | pendentif | Silver FP pendant | Pendentif PE argent |
| 268 | pendentif | Gold FP pendant | Pendentif PE or |
| 269 | pendentif | Bronze TP pendant | Pendentif PT bronze |
| 270 | pendentif | Silver TP pendant | Pendentif PT argent |
| 271 | pendentif | Gold TP pendant | Pendentif PT or |
| 291 | manuel | Dark Tornado | Tornade noire |
| 292 | manuel | Clone Faker | Détriplement |
| 293 | manuel | Flurry Dash | Dribble rafale |
| 294 | manuel | Whirlwind Twister | Tourbillon |
| 295 | manuel | Illusion Ball | Ballon illusoire |
| 296 | manuel | Dash Accelerator | Accélération |
| 297 | manuel | Rolling Hell | Roue combinée |
| 298 | manuel | Heat Tackle | Charge enflammée |
| 299 | manuel | Zigzag Spark | Electrocution |
| 300 | manuel | Rodeo Clown | Clown acrobate |
| 301 | manuel | Black Magic | Malédiction |
| 302 | manuel | Super Armadillo | Tatou géant |
| 303 | manuel | Poison Fog | Nuage de poison |
| 304 | manuel | Attack Scan | Scanner attaque |
| 305 | manuel | Bewildered | Confusion |
| 306 | manuel | Boost Glider | Tête chercheuse |
| 307 | manuel | Afterimage | Holo-dribble |
| 308 | manuel | Mole Fake | Feinte de la taupe |
| 309 | manuel | Whirlwind Cut | Esprit du vent |
| 310 | manuel | Monkey Turn | Pirouette du singe |
| 311 | manuel | Heaven's Time | Instant céleste |
| 312 | manuel | Breakthrough | Passage en force |
| 313 | manuel | Dash Storm | Attaque tempête |
| 314 | manuel | Moonsault | Salto lunaire |
| 315 | manuel | Magic | Disparition |
| 316 | manuel | システム予約 | システム予約 |
| 317 | manuel | システム予約 | システム予約 |
| 318 | manuel | システム予約 | システム予約 |
| 319 | manuel | システム予約 | システム予約 |
| 320 | manuel | システム予約 | システム予約 |
| 321 | manuel | The Wall | Le mur |
| 322 | manuel | Baby Dragon | Tir du dragon noir |
| 323 | manuel | Killer Slide | Tacle de la mort |
| 324 | manuel | Coil Turn | Spirale de défense |
| 325 | manuel | Earthquake | Séisme |
| 326 | manuel | Quick Draw | Subtilisation |
| 327 | manuel | Spider Web | Toile d'araignée |
| 328 | manuel | Cyclone | Cyclone |
| 329 | manuel | Fake Ball | Balle factice |
| 330 | manuel | Shadow Stitch | Ombre furtive |
| 331 | manuel | Sumo Stomp | Sumo-secousse |
| 332 | manuel | Horn Train | Taureau furieux |
| 333 | manuel | Hurricane Arrows | Flèche ouragan |
| 334 | manuel | Spinning Cut | Scie circulaire |
| 335 | manuel | Defence Scan | Scanner défense |
| 336 | manuel | Ghost Pull | Spectre vengeur |
| 337 | manuel | Doppelganger | Sosie |
| 338 | manuel | Bamboo Pattern | Danse du bambou |
| 339 | manuel | Harvest | Fauchage |
| 340 | manuel | Divine Stamp | Pied céleste |
| 341 | manuel | Mega Quake | Méga séisme |
| 342 | manuel | Blade Attack | Lame sismique |
| 343 | manuel | About Face | Contournement |
| 344 | manuel | Blazing Knuckle | Poing explosif |
| 345 | manuel | Majin The Hand | Main magique |
| 346 | manuel | Fire Rooster | Oiseau de feu |
| 347 | manuel | Inazuma Break | Eclair pulvérisant |
| 348 | manuel | The Galaxy | Tir galactique |
| 349 | manuel | Emperor Penguin No. 2 | Manchot empereur n°2 |
| 350 | manuel | The Phoenix | Phénix |
| 351 | manuel | Inazuma Drop | Trampoline du tonnerre |
| 352 | manuel | Dragon Crash | Choc du dragon |
| 353 | manuel | Twin Boost | Tir puissance 2 |
| 354 | manuel | Fire Tornado | Tornade de feu |
| 355 | manuel | Wrath Shot | Tir fatal |
| 356 | manuel | Inazuma-1 | Foudre |
| 357 | manuel | Grenade Shot | Tir grenade |
| 358 | manuel | Death Zone | Triangle de la mort |
| 359 | manuel | Phantom Shot | Tir fantôme |
| 360 | manuel | Hawk Shot | Tir du faucon |
| 361 | manuel | Meteor Attack | Tir météore |
| 362 | manuel | Snake Shot | Souffle du serpent |
| 363 | manuel | Spinning Shot | Tir hélicoptère |
| 364 | manuel | Comet Shot | Tir comète |
| 365 | manuel | Rolling Kick | Frappe rotative |
| 366 | manuel | Clone Shot | Tir puissance 3 |
| 367 | manuel | Dynamite Shot | Tir dynamite |
| 368 | manuel | Patriot Shot | Tir de barrage |
| 369 | manuel | Spiral Shot | Tir en spirale |
| 370 | manuel | Freeze Shot | Tir glacial |
| 371 | manuel | Cross Drive | Shoot en croix |
| 372 | manuel | Teleport Shot | Portique mystère |
| 373 | manuel | Psycho Shot | Tir psychique |
| 374 | manuel | Condor Dive | Attaque du condor |
| 375 | manuel | Run Ball Run | Super rotation |
| 376 | manuel | Triangle Z | Triangle Z |
| 377 | manuel | Utter Gutsiness Bat | Batte toute-puissante |
| 378 | manuel | Reflect Buster | Tir ricochets |
| 379 | manuel | Kung Fu Header | Tête kung-fu |
| 380 | manuel | Shine Drive | Tir aveuglant |
| 381 | manuel | Divine Arrows | Flèche céleste |
| 382 | manuel | Back Tornado | Tornade inversée |
| 383 | manuel | Tarzan Kick | Saut de Tarzan |
| 384 | manuel | God Knows | Savoir suprême |
| 385 | manuel | Dragon Tornado | Tornade du dragon |
| 386 | manuel | Dirt Ball | Balle de terre |
| 387 | manuel | Tsunami Wall | Muraille tsunami |
| 388 | manuel | Tornado Catch | Arrêt tourbillon |
| 389 | manuel | God Hand | Main céleste |
| 390 | manuel | Power Shield | Bouclier d'énergie |
| 391 | manuel | Fireball Knuckle | Poing ardent |
| 392 | manuel | Shot Pocket | Protecto-bulle |
| 393 | manuel | Warp Space | Distorsion |
| 394 | manuel | Counter Strike | Contre-attaque |
| 395 | manuel | Sliding Goal | Cible mouvante |
| 396 | manuel | Triple Defence | Triple défense |
| 397 | manuel | Pressure Punch | Sentinelle |
| 398 | manuel | Toughness Block | Blocage de force |
| 399 | manuel | Full Power Shield | Bouclier énerg. tot. |
| 400 | manuel | Wood Chopper | Hache du bûcheron |
| 401 | manuel | Whirlwind | Tornades |
| 402 | manuel | Rocket Kobushi | Blocage fusée |
| 403 | manuel | Wild Claw | Griffes bestiales |
| 404 | manuel | Gigant Wall | Muraille géante |
| 405 | manuel | Mistral | Bourrasque |
| 406 | manuel | Killer Blade | Lame gardienne |
| 407 | manuel | Infinite Wall | Muraille infinie |
| 408 | manuel | Inazuma Drop | Trampoline du tonnerre |
| 409 | manuel | Inazuma Break | Eclair pulvérisant |
| 450 | formation offensive | F-Basic | Basique |
| 451 | formation offensive | F-Death Zone | Triangle de la mort |
| 452 | formation offensive | F-Ghost Dance | Gigue fantôme |
| 453 | formation offensive | F-Wild Park | Parc animalier |
| 454 | formation offensive | F-442 Grid | Grille 4-4-2 |
| 455 | formation offensive | F-Super Star 5 | Superstar n°5 |
| 456 | formation offensive | F-Crane Wings | Ailes de grue |
| 457 | formation offensive | F-Infinite Wall | Muraille infinie |
| 458 | formation offensive | F-Free March | Marche Murdock |
| 459 | formation offensive | F-Heaven's Gate | Portes d'Eden |
| 460 | formation offensive | F-Phalanx | Phalange |
| 463 | formation offensive | F-Butterfly | Papillon |
| 464 | formation offensive | F-Dot Prison | Pointillé |
| 466 | formation offensive | F-Bow & Arrow | Arc et flèche |
| 468 | formation offensive | F-Midfield Block | Bloc central |
| 469 | formation offensive | F-Phoenix | Phénix |
| 474 | formation défensive | B-Basic | Basique |
| 475 | formation défensive | B-Flat Back | Fond plat |
| 476 | formation défensive | B-Attack | Attaque |
| 477 | formation défensive | B-Breakthrough | Percée |
| 478 | formation défensive | B-Pressure | Pressing |
| 479 | formation défensive | B-Slash | Diagonale |
| 480 | formation défensive | B-Right wing | Aile droite |
| 481 | formation défensive | B-Train | Train |
| 482 | formation défensive | B-Triangle | Triangle |
| 483 | formation défensive | B-Lance | Pointe |
| 490 | formation offensive | F-Gemini | Tempête des Gémeaux |
| 491 | formation offensive | F-Epsilon | Epsilon |
| 492 | formation offensive | F-Genesis | Genesis |
| 493 | formation offensive | F-Dark Emperors | Empereurs noirs |
| 494 | formation offensive | F-Basic 2 | Basique 2 |
| 495 | formation offensive | F-Aegis | Egide |
| 496 | formation offensive | F-Double Dog | Double gardiens |
| 511 | crampons | Test shoes | Chaussures prototypes |
| 512 | points | Friendship points | Points d'amitié |
| 513 | points | Prestige points | Points de motivation |
| 521 | maillot | Gemini kit | Maillot Tempête |
| 522 | maillot | Epsilon kit | Maillot Epsilon |
| 523 | maillot | Genesis kit | Maillot Genesis |
| 524 | maillot | Epsilon Plus kit | Maillot Epsilon + |
| 525 | maillot | Secret Service kit | M. Services secrets |
| 526 | maillot | Alpine kit | Maillot Alpin |
| 527 | maillot | Cloister kit | Maillot Cloître |
| 528 | maillot | Redux kit | M. Nouv. Roy. Ac. |
| 529 | maillot | Fauxshore kit | Maillot Fauxshore |
| 530 | maillot | Mary Times kit | Maillot Mary Times |
| 531 | maillot | Dark Emperors kit | Maillot Emp. noirs |
| 532 | maillot | Triple C kit | Maillot Triple C |
| 533 | maillot | Robot Guards kit | Combinaison robot |
| 534 | maillot | Retro kit | Maillot rétro |
| 535 | maillot | Skull kit | Maillot squelette |
| 536 | maillot | Frog kit | Maillot grenouille |
| 537 | maillot | First star kit | Maillot étoile |
| 538 | maillot | Sailor kit | Maillot marin |
| 539 | maillot | Devotion kit | Maillot jeune fille |
| 540 | maillot | Military kit | Maillot camouflage |
| 541 | maillot | Terror kit | Maillot mal absolu |
| 542 | maillot | Martial kit | Maillot de pugilat |
| 543 | maillot | Bikers kit | Maillot de motard |
| 544 | maillot | Space kit | Maillot spatial |
| 545 | maillot | Moonlight kit | Maillot clair de lune |
| 546 | maillot | Stripe kit | Maillot rayé |
| 547 | maillot | Primary kit | Maillot coloré |
| 548 | maillot | Slash kit | Maillot tranché |
| 549 | maillot | Thunder kit | Maillot éclair |
| 550 | maillot | Mettle kit | Maillot de battant |
| 551 | maillot | Soldier kit | Maillot de guerrier |
| 552 | maillot | Future kit | Maillot futuriste |
| 553 | maillot | Prominence kit | Maillot Prominence |
| 554 | maillot | Diamond Dust kit | Maillot Diamond Dust |
| 555 | maillot | Legendary kit | Maillot légendaire |
| 556 | maillot | Agent kit | Maillot des agents |
| 570 | crampons | Stardust boots | Chaussures stellaires |
| 571 | crampons | Stardust boots | Chaussures stellaires |
| 572 | crampons | Planet boots | Chaussures planétaires |
| 573 | crampons | Planet boots | Chaussures planétaires |
| 574 | crampons | Space boots | Chaussures spatiales |
| 575 | crampons | Space boots | Chaussures spatiales |
| 576 | crampons | Security boots | Chaussures de sécurité |
| 577 | crampons | Security boots | Chaussures de sécurité |
| 578 | crampons | Snow boots | Crampons de neige |
| 579 | crampons | Snow boots | Crampons de neige |
| 580 | crampons | Discipline boots | Crampons de méditation |
| 581 | crampons | Discipline boots | Crampons de méditation |
| 582 | crampons | Jet black boots | Crampons de jais |
| 583 | crampons | Jet black boots | Crampons de jais |
| 584 | crampons | Twilight boots | Chaussures du soir |
| 585 | crampons | Twilight boots | Chaussures du soir |
| 586 | crampons | Marine boots | Crampons marins |
| 587 | crampons | Marine boots | Crampons marins |
| 588 | crampons | Shadow boots | Chaussures obscures |
| 589 | crampons | Shadow boots | Crampons obscurs |
| 590 | crampons | Naniwa boots | Crampons de fille |
| 591 | crampons | Naniwa boots | Crampons de fille |
| 592 | crampons | Guard boots （PK） | Robot-grolles |
| 593 | crampons | Guard boots （GK） | Robot-grolles |
| 594 | crampons | Maize boots | Crampons du dédale |
| 595 | crampons | Maize boots | Crampons du dédale |
| 596 | crampons | Legendary boots | Crampons légendaires |
| 597 | crampons | Luxury boots | Chaussures bling-bling |
| 598 | crampons | Bikers boots | Chaussures de motard |
| 599 | crampons | Bikers boots | Chaussures de motard |
| 600 | crampons | Martial boots | Chaussures de pugilat |
| 601 | crampons | Martial boots | Chaussures de pugilat |
| 602 | crampons | White boots | Crampons immaculés |
| 603 | crampons | Vacuum boots | Crampons de vide |
| 604 | crampons | Wrath boots | Crampons déchaînés |
| 605 | crampons | Chequered boots | Chaussures à damier |
| 606 | crampons | Fresh boots | Crampons de fraîcheur |
| 607 | crampons | Thermo boots | Crampons thermoformés |
| 608 | crampons | Scorched boots | Crampons incendiaires |
| 609 | crampons | Scorched boots | Crampons incendiaires |
| 610 | crampons | Frozen boots | Crampons glaciaux |
| 611 | crampons | Frozen boots | Crampons glaciaux |
| 612 | crampons | New generation boots | Chaussures next gen. |
| 613 | crampons | Chaos boots | Crampons d'amalgame |
| 614 | crampons | Chaos boots | Crampons d'amalgame |
| 615 | crampons | New generation boots | Chaussures next gen. |
| 630 | gants | Micro gloves | Gants micro-force |
| 631 | gants | Macro gloves | Gants macro-force |
| 632 | gants | Big Bang gloves | Gants du Big Bang |
| 633 | gants | Macro gloves plus | Gants macro-force + |
| 634 | gants | Iron wall gloves | Gants de protection |
| 635 | gants | Northern gloves | Gants du Grand Nord |
| 636 | gants | Kung fu gloves | Gants de kung-fu |
| 637 | gants | Strong man gloves | Gants de puissance |
| 638 | gants | Sunset gloves | Gants du crépuscule |
| 639 | gants | Resort gloves | Gants de plage |
| 640 | gants | Betrayal gloves | Gants de traîtrise |
| 641 | gants | Maiden gloves | Gants de demoiselle |
| 642 | gants | Guard gloves | Gants de robot |
| 643 | gants | Forest gloves | Gants forestiers |
| 644 | gants | Legendary gloves | Gants légendaires |
| 645 | gants | Agent gloves | Gants des agents |
| 646 | gants | Corona gloves | Gants couronne solaire |
| 647 | gants | Aurora gloves | Gants de l'aube |
| 648 | gants | New generation gloves | Gants next gen. |
| 649 | gants | Practice gloves | Gants d'entraînement |
| 650 | gants | Air gloves | Gants aériens |
| 651 | gants | Nature gloves | Gants au naturel |
| 652 | gants | Steel gloves | Gants d'acier |
| 653 | gants | Passion gloves | Gants de fougue |
| 654 | gants | Pretty gloves 2 | Gants mignons 2 |
| 655 | gants | Surefire win gloves | Gants de triomphe |
| 656 | gants | Fresh gloves | Gants de fraîcheur |
| 657 | gants | Destruction gloves | Gants de destruction |
| 658 | gants | Space-time gloves | Gants spatio-temporels |
| 660 | bracelet | Titanium bracelet | Bracelet en titane |
| 661 | bracelet | Friendship bracelet | Bracelet de l'amitié |
| 662 | bracelet | Passion bracelet | Bracelet de fougue |
| 663 | bracelet | Land bracelet | Bracelet des plaines |
| 664 | bracelet | Peach bracelet | Bracelet rose |
| 665 | bracelet | Stylish bracelet | Bracelet stylé |
| 666 | bracelet | Strongest bracelet | Bracelet ultime |
| 667 | bracelet | Exotic bracelet | Bracelet exotique |
| 668 | bracelet | Cosmos bracelet | Bracelet cosmique |
| 680 | pendentif | Bronze power pendant | Pendentif End. bronze |
| 681 | pendentif | Silver power pendant | Pendentif End. argent |
| 682 | pendentif | Gold power pendant | Pendentif End. or |
| 683 | pendentif | Bronze shield pendant | Pendentif Puiss. bronze |
| 684 | pendentif | Silver shield pendant | Pendentif Puiss. argent |
| 685 | pendentif | Gold shield pendant | Pendentif Puiss. or |
| 700 | manuel | エターナルブリザード | エターナルブリザード |
| 701 | manuel | Fireball Storm | Tempête de feu |
| 702 | manuel | Tsunami Boost | Tir tsunami |
| 703 | manuel | Death Zone 2 | Triangle de la mort 2 |
| 704 | manuel | The Earth | La terre |
| 705 | manuel | Rainbow Arc | Tir arc-en-ciel |
| 706 | manuel | Astro Break | Tir astral |
| 707 | manuel | Acrobat Bomber | Artilleur acrobatique |
| 708 | manuel | Kung Fu Fighting | Attaque kung-fu |
| 709 | manuel | Double Grenade | Double grenade |
| 710 | manuel | Gyro Head | Tête giratoire |
| 711 | manuel | Revolution V | Révolution V |
| 712 | manuel | Heel Kick | Pied en marteau |
| 713 | manuel | Dragon Cannon | Canon du dragon |
| 714 | manuel | Dual Strike | Attaque en duo |
| 715 | manuel | Legendary Wolf | Loup légendaire |
| 716 | manuel | Emperor Penguin No. 1 | Manchot empereur n°1 |
| 717 | manuel | Bed Of Roses | Tir de la rose |
| 718 | manuel | Utter Gutsiness Club | Club tout-puissant |
| 719 | manuel | Double Wrath Shot | Double tir fatal |
| 720 | manuel | Land Dragon | Eveil du dragon |
| 721 | manuel | Tri-Pegasus | Tri-Pégase |
| 722 | manuel | Inazuma-1 Drop | Sup. tr. tonnerre |
| 723 | manuel | Ganymede Ray | Rayon Ganymède |
| 724 | manuel | Leaping Thunder | Eclair bondissant |
| 725 | manuel | Eagle Buster | Attaque de l'aigle |
| 726 | manuel | Butterfly Trance | Danse des papillons |
| 727 | manuel | Cosmic Blast | Frappe cosmique |
| 728 | manuel | Gaia Break | Frappe de Gaïa |
| 729 | manuel | Spectacle Crash | Brise-lunettes |
| 730 | manuel | Twin Boost F | Tornade puissance 2 |
| 731 | manuel | Double Tornado | Tornade double |
| 732 | manuel | Security Shot | Tir de sécurité |
| 733 | manuel | Supernova | Supernova |
| 734 | manuel | Space Penguin | Manchot spatial |
| 735 | manuel | Wyvern Crash | Choc de la vouivre |
| 736 | manuel | Wyvern Blizzard | Blizzard de la vouivre |
| 737 | manuel | Cross Fire | Feu glacé |
| 738 | manuel | Dark Phoenix | Phénix noir |
| 739 | manuel | Triple Boost | Triple tir |
| 740 | manuel | Neo Galaxy | Nouvelle galaxie |
| 741 | manuel | Assault Shot | Frappe d'assaut |
| 742 | manuel | God Break | Tir solaire |
| 743 | manuel | Megaton Head | Tête explosive |
| 744 | manuel | Steeple Shot | Tour de la comète |
| 745 | manuel | Meteor Blade | Météore géant |
| 746 | manuel | Gungnir | Gungnir |
| 747 | manuel | Atomic Flare | Eruption solaire |
| 748 | manuel | Northern Impact | Impact nordique |
| 749 | manuel | Fire Blizzard | Blizzard enflammé |
| 750 | manuel | Cross Fire | Feu glacé |
| 751 | manuel | Fire Blizzard | Blizzard enflammé |
| 760 | manuel | Deceptor Dribble | Dribble spectral |
| 761 | manuel | Invisible Fake | Camouflage |
| 762 | manuel | Gale Dash | Course tempête |
| 763 | manuel | Three-Legged Rush | Trépied turbo |
| 764 | manuel | Aurora Dribble | Dribble boréal |
| 765 | manuel | Double Touch | Une-deux solitaire |
| 766 | manuel | Dual Pass | Passe en duo |
| 767 | manuel | Bubble Gum | Chewing-gum |
| 768 | manuel | Prima Donna | Prima donna |
| 769 | manuel | Armadillo Circus | Tatou de cirque |
| 770 | manuel | Breakthrough 2 | Passage en force 2 |
| 771 | manuel | Triple Dash | Course triple |
| 772 | manuel | Lightning Sprint | Sprint éclair |
| 773 | manuel | Aikido | Danse charmante |
| 774 | manuel | Mole Shuffle | Taupe factice |
| 775 | manuel | Dark Whirlwind | Tourbillon de poison |
| 776 | manuel | Warp Drive | Tunnel alternatif |
| 777 | manuel | Meteor Shower | Pluie de météores |
| 778 | manuel | Southern Cross | Croix du Sud |
| 779 | manuel | Ribbon Shower | Danse du ruban |
| 780 | manuel | Big Fan | Coup d'éventail |
| 781 | manuel | Flame Veil | Voile de feu |
| 782 | manuel | Water Veil | Voile d'eau |
| 793 | manuel | Shooting Star | Etoile filante |
| 794 | manuel | Land Of Ice | Patinoire |
| 795 | manuel | Clone Defence | Tacle puissance 3 |
| 796 | manuel | Circus Block | Tacle périlleux |
| 797 | manuel | Heavy Mettle | Ballon de plomb |
| 798 | manuel | The Tower | La tour |
| 799 | manuel | Photon Crash | Flash photonique |
| 800 | manuel | Gravitation | Gravité |
| 801 | manuel | Dual Storm | Flammes en duo |
| 802 | manuel | Supreme Spin | Toupie géante |
| 803 | manuel | Fake Bomber | Feinte de la bombe |
| 804 | manuel | Volcano Cut | Volcan circulaire |
| 805 | manuel | Super Sumo Stomp | Sumo-écrasement |
| 806 | manuel | Planet Shield | Lancer de planète |
| 807 | manuel | Sigma Zone | Zone sigma |
| 808 | manuel | Double Cyclone | Double cyclone |
| 809 | manuel | No Escape | Sans issue |
| 810 | manuel | Flame Dance | Danse ardente |
| 811 | manuel | Asteroid Belt | Astéroïdes |
| 812 | manuel | Body Shield | File indienne |
| 813 | manuel | Perimeter Zone | Zone analytique |
| 814 | manuel | Mega Wall | Méga mur |
| 815 | manuel | Road Roller | Tacle compacteur |
| 816 | manuel | Sleeping Dust | Parfum enivrant |
| 817 | manuel | Ignite Steal | Tacle incendiaire |
| 818 | manuel | Whale Guard | Baleine furieuse |
| 819 | manuel | Whirlwind Force | Tourbillon vivant |
| 820 | manuel | Mad Express | Train fou |
| 821 | manuel | Frozen Steal | Tacle glacial |
| 822 | manuel | Stone Wall | Mur de roches |
| 823 | manuel | Perfect Tower | Tour parfaite |
| 832 | manuel | Mugen The Hand | Mains de l'infini |
| 833 | manuel | Utter Gutsiness Catch | Arrêt tout-puissant |
| 834 | manuel | Fireball Head | Tête ardente |
| 835 | manuel | Aurora Curtain | Rideau boréal |
| 836 | manuel | Table-Turner | Excavation |
| 837 | manuel | Flame Breath | Cracheur de feu |
| 838 | manuel | Beast Fang | Morsure sauvage |
| 839 | manuel | Drill Smasher | Perceuse |
| 840 | manuel | Clone Block | Arrêt puissance 3 |
| 842 | manuel | Claw Slash | Ongles acérés |
| 843 | manuel | Dual Smash | Double pression |
| 844 | manuel | Double Rocket | Double fusée |
| 845 | manuel | Flower Power | Trombe de pétales |
| 846 | manuel | Swan Dive | Saut de l'ange |
| 847 | manuel | Triple God Hand | Triple main céleste |
| 848 | manuel | Black Hole | Trou noir |
| 849 | manuel | Safety First | Arrêt de sécurité |
| 850 | manuel | Wormhole | Trou de ver |
| 851 | manuel | Temporal Wall | Mur temporel |
| 852 | manuel | Procyon Net | Filet stellaire |
| 853 | manuel | Fist Of Justice | Poing de la justice |
| 854 | manuel | Burnout | Carbonisation |
| 855 | manuel | Ice Block | Bloc de glace |
| 901 | manuel | Keeper Plus | Gardien + |
| 902 | manuel | Speed Plus | Vitesse + |
| 903 | manuel | Shoot Plus | Tir + |
| 904 | manuel | Defence Plus | Défense + |
| 905 | manuel | Offence Plus | Attaque + |
| 906 | manuel | Recovery | Rétablissement |
| 907 | manuel | Trickery! | Simulation |
| 908 | manuel | Charm Up! | Séductrice |
| 909 | manuel | Cool Up! | Séducteur |
| 910 | manuel | Economy! | Economies |
| 911 | manuel | Big Moves! | Super techniques |
| 912 | manuel | Power Element | Super éléments |
| 913 | manuel | Study | Travailleur |
| 914 | manuel | Slack Off | Fainéant |
| 915 | manuel | Critical! | Critique |
| 916 | manuel | No Element | Sans élément |
| 917 | manuel | Lucky! | Super chance |
| 918 | manuel | Jinx | Super poisse |
| 919 | manuel | Speed Force | Vitesse pour tous |
| 920 | manuel | Shot Force | Tir pour tous |
| 921 | manuel | Defence Force | Défense pour tous |
| 922 | manuel | Offence Force | Attaque pour tous |
| 923 | manuel | Never Give Up | Rage de vaincre |
| 924 | manuel | Move It! | En avant! |
| 925 | manuel | Everyone Move It! | Tous en avant! |

## Coffres

Sources : `treasurebox.dat`, `mrobj`, `mr_mbld`. **164 coffres posés sur une carte** (fiche `mrobj` reliée à un `0x4021` du script de la carte). Contenu : la paire 0 de la case sur Firestorm, la paire 1 sur Blizzard si elle n'est pas vide (C16) : **10 coffres diffèrent** (colonne Blizzard).

**Chapitre = hypothèse tirée des scripts** (C25) : le plus tôt des chapitres où ses cartes deviennent accessibles (section « Cartes »), à vérifier en jeu. Coffres par chapitre : 1 → 39, 2 → 13, 3 → 21, 4 → 10, 5 → 9, 6 → 11, 7 → 7, 8 → 12, 9 → 31, après la fin → 11.

| Coffre | Contenu | Blizzard | Cartes | Région | Chapitre |
|---|---|---|---|---|---|
| 1 | Mineral water |  | `mr07b01` Raimon Gate, `mr07b04` Raimon Gate | Inazuma Town | 1 |
| 2 | Cookie bar |  | `mr07b01` Raimon Gate, `mr07b04` Raimon Gate | Inazuma Town | 1 |
| 3 | Rice ball |  | `mr07b01` Raimon Gate, `mr07b04` Raimon Gate | Inazuma Town | 1 |
| 4 | Milk |  | `mr07b01` Raimon Gate, `mr07b04` Raimon Gate | Inazuma Town | 1 |
| 5 | Prestige points ×25 |  | `mr07b01` Raimon Gate, `mr07b04` Raimon Gate | Inazuma Town | 1 |
| 11 | Cookie bar |  | `mr07b02` Raimon Club Room, `mr07b05` Raimon Club Room | Inazuma Town | 1 |
| 12 | Milk |  | `mr07b02` Raimon Club Room, `mr07b05` Raimon Club Room | Inazuma Town | 1 |
| 13 | Fresh boots |  | `mr07b02` Raimon Club Room, `mr07b05` Raimon Club Room | Inazuma Town | 1 |
| 14 | Rice ball |  | `mr07b02` Raimon Club Room, `mr07b05` Raimon Club Room | Inazuma Town | 1 |
| 21 | Super water |  | `mr07b03` New Raimon | Inazuma Town | 9 |
| 22 | Hyper bar |  | `mr07b03` New Raimon | Inazuma Town | 9 |
| 23 | Fine veggies |  | `mr07b03` New Raimon | Inazuma Town | 9 |
| 24 | Fine veggies |  | `mr07b03` New Raimon | Inazuma Town | 9 |
| 31 | Milk |  | `mr01b07` Inazuma Hospital | Inazuma Town | 1 |
| 32 | Rice ball |  | `mr01b07` Inazuma Hospital | Inazuma Town | 1 |
| 33 | Prestige points ×15 |  | `mr01b07` Inazuma Hospital | Inazuma Town | 1 |
| 41 | Fresh boots |  | `mr07i01` Governor's Bunker | Inazuma Town | 1 |
| 61 | Rice ball |  | `mr07i03` Hospital 1F | Inazuma Town | 1 |
| 62 | Friendship points ×10 |  | `mr07i03` Hospital 1F | Inazuma Town | 1 |
| 91 | Dirty bracelet |  | `mr01i29` Hospital Reception | Inazuma Town | 1 |
| 101 | Thermo boots | Titanium bracelet | `mr02b02` Tower | Inazuma Town | 3 |
| 102 | Prestige points ×150 |  | `mr02b02` Tower | Inazuma Town | 3 |
| 103 | Cookie bar |  | `mr02b02` Tower | Inazuma Town | 3 |
| 111 | Rice ball |  | `mr02b03` River Bank Pitch | Inazuma Town | 1 |
| 112 | Milk |  | `mr02b03` River Bank Pitch | Inazuma Town | 1 |
| 113 | Cookie bar |  | `mr02b03` River Bank Pitch | Inazuma Town | 1 |
| 121 | Rice ball |  | `mr02b04` River Bank | Inazuma Town | 1 |
| 122 | Fresh boots |  | `mr02b04` River Bank | Inazuma Town | 1 |
| 123 | Mineral water |  | `mr02b04` River Bank | Inazuma Town | 1 |
| 131 | Milk |  | `mr02b05` Mark's Street | Inazuma Town | 1 |
| 132 | Rice ball |  | `mr02b05` Mark's Street | Inazuma Town | 1 |
| 141 | Sports drink |  | `mr02b07` Inazuma Station | Inazuma Town | 1 |
| 142 | Cookie bar |  | `mr02b07` Inazuma Station | Inazuma Town | 1 |
| 143 | Friendship points ×5 |  | `mr02b07` Inazuma Station | Inazuma Town | 1 |
| 151 | Stamina bar |  | `mr02b08` Shopping Area | Inazuma Town | 1 |
| 152 | Prestige points ×300 |  | `mr02b08` Shopping Area | Inazuma Town | 1 |
| 153 | White boots |  | `mr02b08` Shopping Area | Inazuma Town | 1 |
| 181 | Friendship points ×80 |  | `mr02b11` Entertainment Alley | Inazuma Town | 1 |
| 221 | Memento gloves |  | `mr02i05` Rai Rai Noodles | Inazuma Town | 1 |
| 241 | Defence Plus |  | `mr02i08` Maid Café | Inazuma Town | 1 |
| 251 | Legendary boots |  | `mr02i10` Secret Warehouse | Inazuma Town | 1 |
| 252 | Cross Fire | Cross Fire (objet n° 737 ; Firestorm n° 750) | `mr02i10` Secret Warehouse | Inazuma Town | 1 |
| 261 | B-Right wing |  | `mr02i11` Tower Hut | Inazuma Town | 3 |
| 262 | Prestige points ×50 |  | `mr02i11` Tower Hut | Inazuma Town | 3 |
| 271 | Dark Whirlwind | Double Touch | `mr03b01` Royal Academy | Inazuma Town | 5 |
| 291 | Mineral water |  | `mr08b01` Umbrella Junior High, `mr08b03` Umbrella Junior High | Inazuma Town | 1 |
| 292 | Prestige points ×30 |  | `mr08b01` Umbrella Junior High, `mr08b03` Umbrella Junior High | Inazuma Town | 1 |
| 293 | Cookie bar |  | `mr08b01` Umbrella Junior High, `mr08b03` Umbrella Junior High | Inazuma Town | 1 |
| 294 | Practice gloves |  | `mr08b01` Umbrella Junior High | Inazuma Town | 1 |
| 301 | Sports drink |  | `mr09b01` Deer Park | Nara | 2 |
| 302 | Cookie bar |  | `mr09b01` Deer Park | Nara | 2 |
| 303 | Prestige points ×120 |  | `mr09b01` Deer Park | Nara | 2 |
| 311 | Stamina bar |  | `mr09b02` Deer Park - Statue | Nara | 2 |
| 312 | Chequered boots |  | `mr09b02` Deer Park - Statue | Nara | 2 |
| 321 | Comet Shot |  | `mr09b03` Nara - East | Nara | 2 |
| 322 | Mineral water |  | `mr09b03` Nara - East | Nara | 2 |
| 331 | Friendship points ×25 |  | `mr09b04` Nara - West | Nara | 2 |
| 341 | Prestige points ×160 |  | `mr09b05` Deer TV Entrance | Nara | 2 |
| 342 | Sports drink |  | `mr09b05` Deer TV Entrance | Nara | 2 |
| 343 | Youth bracelet |  | `mr09b05` Deer TV Entrance | Nara | 2 |
| 351 | Friendship points ×15 |  | `mr09i04` Deer TV Roof | Nara | 2 |
| 361 | Cookie bar |  | `mr09i05` Deer TV Lobby | Nara | 2 |
| 371 | Fresh gloves |  | `mr10b01` Alpine - School | Hokkaido | 3 |
| 372 | Stamina bar |  | `mr10b01` Alpine - School | Hokkaido | 3 |
| 373 | Sports drink |  | `mr10b01` Alpine - School | Hokkaido | 3 |
| 381 | Youth boots |  | `mr10b02` Alpine - Pitch | Hokkaido | 3 |
| 382 | Sports drink |  | `mr10b02` Alpine - Pitch | Hokkaido | 3 |
| 391 | Sports drink |  | `mr10b03` Snowy Street - East | Hokkaido | 3 |
| 392 | Stamina bar |  | `mr10b03` Snowy Street - East | Hokkaido | 3 |
| 393 | Prestige points ×380 |  | `mr10b03` Snowy Street - East | Hokkaido | 3 |
| 394 | B-Breakthrough |  | `mr10b03` Snowy Street - East | Hokkaido | 3 |
| 401 | Sports drink |  | `mr10b05` Northern Ridge | Hokkaido | 3 |
| 402 | Friendship points ×40 |  | `mr10b05` Northern Ridge | Hokkaido | 3 |
| 403 | Cookie bar |  | `mr10b05` Northern Ridge | Hokkaido | 3 |
| 411 | Stamina bar |  | `mr11b01` Cloister Entrance | Kyoto | 4 |
| 421 | Sports drink |  | `mr11b02` Cloister | Kyoto | 4 |
| 422 | Gyro Head |  | `mr11b02` Cloister | Kyoto | 4 |
| 423 | Stamina bar |  | `mr11b02` Cloister | Kyoto | 4 |
| 424 | Prestige points ×415 |  | `mr11b02` Cloister | Kyoto | 4 |
| 431 | Sports drink |  | `mr11b03` Kyoto - Main Street | Kyoto | 4 |
| 432 | Graft boots |  | `mr11b03` Kyoto - Main Street | Kyoto | 4 |
| 441 | Stamina bar |  | `mr11b04` Kyoto - East Street | Kyoto | 4 |
| 442 | Friendship points ×60 |  | `mr11b04` Kyoto - East Street | Kyoto | 4 |
| 451 | Afterimage |  | `mr11b05` Kyoto - West Street | Kyoto | 4 |
| 461 | Stylish bracelet |  | `mr12b02` Docks, `mr12b06` Docks | Ehime | 5 |
| 462 | Stamina bar |  | `mr12b02` Docks, `mr12b06` Docks | Ehime | 5 |
| 463 | B-Slash |  | `mr12b02` Docks, `mr12b06` Docks | Ehime | 5 |
| 471 | Prestige points ×555 |  | `mr12b03` Ehime - West Street | Ehime | 5 |
| 472 | Martial boots |  | `mr12b03` Ehime - West Street | Ehime | 5 |
| 481 | Pretty gloves 2 |  | `mr12b04` Ehime - East Street | Ehime | 5 |
| 482 | Friendship points ×35 |  | `mr12b04` Ehime - East Street | Ehime | 5 |
| 491 | Hyper bar |  | `mr12b05` Royal Academy Rdx. | Ehime | 5 |
| 501 | Super water |  | `mr13b01` Entrance | Osaka | 6 |
| 511 | Prestige points ×700 |  | `mr13b02` Naniwa Land Plaza | Osaka | 6 |
| 512 | Peach bracelet |  | `mr13b02` Naniwa Land Plaza | Osaka | 6 |
| 521 | Hyper bar |  | `mr13b03` Naniwa Land Ride | Osaka | 6 |
| 522 | Spinning Cut | Earthquake | `mr13b03` Naniwa Land Ride | Osaka | 6 |
| 523 | Smart boots |  | `mr13b03` Naniwa Land Ride | Osaka | 6 |
| 531 | Friendship points ×100 |  | `mr13b04` Osaka | Osaka | 6 |
| 532 | Offence Plus |  | `mr13b04` Osaka | Osaka | 6 |
| 541 | Fake Ball |  | `mr13b05` Shopping Area | Osaka | 6 |
| 542 | Hyper bar |  | `mr13b05` Shopping Area | Osaka | 6 |
| 551 | Smart boots |  | `mr13i05` Haunted House Rear | Osaka | 6 |
| 561 | Winged boots |  | `mr14b01` Fauxshore | Fukuoka | 7 |
| 562 | Surefire win gloves |  | `mr14b01` Fauxshore | Fukuoka | 7 |
| 571 | Prestige points ×780 |  | `mr14b02` Downtown Fukuoka | Fukuoka | 7 |
| 572 | Super water |  | `mr14b02` Downtown Fukuoka | Fukuoka | 7 |
| 581 | Flower Power |  | `mr14b03` Old Park | Fukuoka | 7 |
| 582 | Hyper bar |  | `mr14b03` Old Park | Fukuoka | 7 |
| 583 | Fine veggies |  | `mr14b03` Old Park | Fukuoka | 7 |
| 591 | Fine veggies |  | `mr15b01` Mary Times | Okinawa | 8 |
| 592 | Defence Plus |  | `mr15b01` Mary Times | Okinawa | 8 |
| 593 | Dragon Cannon |  | `mr15b01` Mary Times | Okinawa | 8 |
| 601 | Hyper bar |  | `mr15b03` Okinawa | Okinawa | 8 |
| 602 | Prestige points ×970 |  | `mr15b03` Okinawa | Okinawa | 8 |
| 603 | Super water |  | `mr15b03` Okinawa | Okinawa | 8 |
| 604 | Flame Breath | Tsunami Wall | `mr15b03` Okinawa | Okinawa | 8 |
| 611 | Destruction gloves |  | `mr15b04` Lighthouse Top | Okinawa | 8 |
| 621 | Hyper bar |  | `mr16b01` Forest Entrance | Fuji Forest | 9 |
| 622 | Super water |  | `mr16b01` Forest Entrance | Fuji Forest | 9 |
| 631 | Military kit |  | `mr16b05` Road To Lab | Fuji Forest | 9 |
| 641 | Fine veggies |  | `mr16b07` Road To Lab | Fuji Forest | 9 |
| 651 | Prestige points ×1020 |  | `mr16b10` Road To Lab | Fuji Forest | 9 |
| 661 | Dash Storm |  | `mr16b13` Road To Lab | Fuji Forest | 9 |
| 671 | Wrath boots |  | `mr16b17` Road To Lab | Fuji Forest | 9 |
| 672 | Friendship points ×150 |  | `mr16b17` Road To Lab | Fuji Forest | 9 |
| 681 | Lucky! |  | `mr16b22` Forest Maze | Fuji Forest | après la fin |
| 691 | Triple Dash |  | `mr16b24` Forest Maze | Fuji Forest | après la fin |
| 692 | Fine veggies ×3 |  | `mr16b24` Forest Maze | Fuji Forest | après la fin |
| 701 | Prestige points ×2800 |  | `mr16b28` Forest Maze | Fuji Forest | après la fin |
| 711 | Flashy bracelet |  | `mr16b30` Forest Maze | Fuji Forest | après la fin |
| 721 | Friendship points ×500 |  | `mr16b32` Forest Maze | Fuji Forest | après la fin |
| 722 | Gold power pendant |  | `mr16b32` Forest Maze | Fuji Forest | après la fin |
| 731 | Hurricane Arrows | Bamboo Pattern | `mr16b36` Forest Maze | Fuji Forest | après la fin |
| 741 | Dark Phoenix |  | `mr16b40` Deep Forest Cave | Fuji Forest | après la fin |
| 742 | Gold shield pendant |  | `mr16b40` Deep Forest Cave | Fuji Forest | après la fin |
| 743 | Plain bracelet |  | `mr16b40` Deep Forest Cave | Fuji Forest | après la fin |
| 751 | Silver shield pendant |  | `mr16i05` Alius Crystal Room | Fuji Forest | 9 |
| 761 | Super water |  | `mr16i07` Laboratory Car Park | Fuji Forest | 9 |
| 762 | Hyper bar |  | `mr16i07` Laboratory Car Park | Fuji Forest | 9 |
| 771 | Silver power pendant |  | `mr16i09` Alius Crystal Room | Fuji Forest | 9 |
| 772 | B-Triangle |  | `mr16i09` Alius Crystal Room | Fuji Forest | 9 |
| 781 | Fervour bracelet |  | `mr16i10` Laboratory GF | Fuji Forest | 9 |
| 791 | Level 1 card key |  | `mr16i12` Laboratory GF | Fuji Forest | 9 |
| 801 | Prestige points ×750 |  | `mr16i13` Laboratory 1F | Fuji Forest | 9 |
| 811 | Bronze shield pendant |  | `mr16i17` Laboratory 1F | Fuji Forest | 9 |
| 821 | B-Lance |  | `mr16i18` Laboratory 1F | Fuji Forest | 9 |
| 831 | Level 2 card key |  | `mr16i19` Laboratory 1F | Fuji Forest | 9 |
| 841 | Wrath boots |  | `mr16i20` Laboratory 2F | Fuji Forest | 9 |
| 851 | Dual Smash | Clone Block | `mr16i27` Laboratory 2F | Fuji Forest | 9 |
| 861 | Double Cyclone |  | `mr16i28` Laboratory 2F | Fuji Forest | 9 |
| 871 | Super water |  | `mr16i29` Laboratory 2F | Fuji Forest | 9 |
| 881 | Hyper bar |  | `mr16i30` Laboratory 3F | Fuji Forest | 9 |
| 891 | Exotic bracelet |  | `mr16i38` Laboratory 3F | Fuji Forest | 9 |
| 901 | Level 4 card key |  | `mr16i39` Laboratory 3F | Fuji Forest | 9 |
| 911 | Keeper Plus |  | `mr16i40` Laboratory 3F | Fuji Forest | 9 |
| 961 | Mad Express | Sigma Zone | `mr15i06` Lighthouse Hut | Okinawa | 8 |
| 962 | Legendary gloves |  | `mr15i06` Lighthouse Hut | Okinawa | 8 |
| 963 | Legendary boots |  | `mr15i06` Lighthouse Hut | Okinawa | 8 |
| 964 | Strongest bracelet |  | `mr15i06` Lighthouse Hut | Okinawa | 8 |
| 971 | Sports drink |  | `mr10b04` Snowy Street - West | Hokkaido | 3 |
| 972 | Magic | Super Armadillo | `mr10b04` Snowy Street - West | Hokkaido | 3 |
| 981 | Wood Chopper | Tornado Catch | `mr10b07` Northern Ridge | Hokkaido | 3 |
| 982 | Prestige points ×300 |  | `mr10b07` Northern Ridge | Hokkaido | 3 |

### Coffres non posés (20)

18 cases non vides ne sont posées par aucune carte : aucune fiche `mrobj`, aucun script (C18). Les cartes sans script (`mr01i01`, `mr01i28`, `mr06b01`, `mr08b02`) sont des restes : elles reprennent des coffres posés ailleurs ou vides.

| Coffre | Contenu (Firestorm) | Fiches sans script |
|---|---|---|
| 71 | (vide) | `mr01i01` |
| 72 | (vide) | `mr01i01` |
| 921 | Mineral water | aucune |
| 922 | Prestige points ×30 | aucune |
| 923 | Cookie bar | aucune |
| 931 | Mineral water | aucune |
| 932 | Prestige points ×30 | aucune |
| 933 | Cookie bar | aucune |
| 941 | Mineral water | aucune |
| 942 | Cookie bar | aucune |
| 943 | Rice ball | aucune |
| 944 | Milk | aucune |
| 945 | Prestige points | aucune |
| 951 | Cookie bar | aucune |
| 952 | Milk | aucune |
| 953 | Practice gloves | aucune |
| 954 | Rice ball | aucune |
| 991 | Stylish bracelet | aucune |
| 992 | Stamina bar | aucune |
| 993 | B-Slash | aucune |

## Objets clés et portes

Sources : catégorie `0x0C` d'`item.dat`, coffres, commandes d'inventaire des scripts `eve` (C9), boutiques (`shop.dat`), portes des scripts de carte. Prix = u16 à l'octet 36 d'`item.dat` (**hypothèse**). Aucun objet clé n'est retiré à l'ouverture d'une porte.

### Objets clés utilisés (13)

| N° | Nom | Obtenu | Vérifié par | Retiré par |
|---|---|---|---|---|
| 62 | Level 1 card key | coffre 791 (`mr16i12`) | `22092000` |  |
| 63 | Level 2 card key | coffre 831 (`mr16i19`) | `22092100` |  |
| 64 | Level 3 card key | **rien trouvé** | `22092200` |  |
| 65 | Level 4 card key | coffre 901 (`mr16i39`) | `22092250` |  |
| 77 | Secret warehouse key | boutique G-Mart - Station (`mr02i13`), 6000 | `25021700`<br>`25041720`<br>porte `mr02b10` → `mr02i10` |  |
| 78 | Lighthouse room key | boutique G-Mart - Station (`mr02i13`), 6000 | porte `mr15i05` → `mr15i06` |  |
| 88 | Deer crackers | `22020300` |  |  |
| 91 | Shadow lizard | `25140013` | `25041730`<br>`25042140` |  |
| 92 | Cloister Strip | `22041000` |  |  |
| 93 | Memory boots | `22050400` |  | `22050500` |
| 94 | Secret Scrapbook | `22070500` |  |  |
| 95 | Mystery pendant | `22050500` |  | `22051200` |
| 96 | Old pin badge | **rien trouvé** | `25130476` |  |

Sans source trouvée dans la ROM : 64 Level 3 card key, 96 Old pin badge (C21).

### Objets clés jamais utilisés (21)

Ni donnés, ni vérifiés, ni vendus : restes d'IE1. **Ne pas en faire des objets du world.** 66 Mysterious key, 67 Computer room key, 68 Baseball club key, 69 Tennis club key, 70 Athletics club key, 71 Cycling club key, 72 Dojo key, 73 Swimming club key, 74 Gym key, 75 Tower hut key, 76 Gym storeroom key, 81 Club notebook, 82 Racy comic, 83 Strange device, 84 Scrap of manual, 85 Hacking records, 86 Sonny's note, 87 Sonny's documents, 89 Ambrosia, 90 Big boots, 97 Sunglasses.

### Portes fermées à clé (2)

`0x4021` à 24 arguments dont le n° 22 est un objet ; carte d'arrivée = texte de l'instruction. Derrière = coffres des cartes atteintes après la porte sans revenir en arrière.

| Carte | Vers | Clé | Derrière |
|---|---|---|---|
| `mr02b10` Warehouse | `mr02i10` Secret Warehouse | 77 Secret warehouse key | 251 Legendary boots, 252 Cross Fire |
| `mr15i05` Lighthouse GF | `mr15i06` Lighthouse Hut | 78 Lighthouse room key | 961 Mad Express, 962 Legendary gloves, 963 Legendary boots, 964 Strongest bracelet |

### Portes de sécurité de l'institut (4)

Une scène compte la carte ; sans elle : « It's not responding. » ; avec : « Security has been deactivated. » et le bit `256 << (carte − 1)` de la variable `65591`. Carte = celle où le script du chapitre lance la scène. **Derrière = hypothèse** (passages de `CARD_BARRIERS`, C22).

| Carte magnétique | Scène | Carte | Ouvre (hypothèse) | Derrière (hypothèse) |
|---|---|---|---|---|
| 1 Level 1 card key | `22092000` | `mr16i10` Laboratory GF | `mr16i10` → `mr16i13` | 801 Prestige points ×750, 811 Bronze shield pendant, 821 B-Lance, 831 Level 2 card key, 861 Double Cyclone |
| 2 Level 2 card key | `22092100` | `mr16i13` Laboratory 1F | `mr16i13` → `mr16i20` | 841 Wrath boots, 851 Dual Smash, 871 Super water |
| 3 Level 3 card key | `22092200` | `mr16i20` Laboratory 2F | `mr16i20` → `mr16i30` | 881 Hyper bar, 891 Exotic bracelet, 901 Level 4 card key, 911 Keeper Plus |
| 4 Level 4 card key | `22092250` | `mr16i33` Laboratory 3F | `mr16i33` → `mr16i06` | aucun |

### Boutiques (35)

`shop.dat` : 32 u16 par boutique, dans l'ordre des lignes de `ShopName.dat` ; comptoir = `0x4021 (8, 400 + n°, 0, 1)` d'un script de carte (le nom de la boutique correspond à celui de la carte). Sans comptoir dans les scripts de carte : ouverte autrement, pas encore cherché.

| N° | Nom | Comptoir | Objets | Objets clés |
|---|---|---|---|---|
| 1 | Kool Kit - Inazuma | `mr02i02` | 13 |  |
| 2 | Kool Kit - Inazuma | `mr02i07` | 13 |  |
| 3 | G-Mart - Inazuma | `mr02i01` | 6 |  |
| 4 | G-Mart - Station | `mr02i13` | 16 | Secret warehouse key, Lighthouse room key |
| 5 | Magic Moves - Nara | `mr09i01` | 21 |  |
| 6 | G-Mart - Nara | `mr09i02` | 4 |  |
| 7 | Kool Kit - Nara | `mr09i03` | 7 |  |
| 8 | Magic Moves - Hokkaido | `mr10i01` | 21 |  |
| 9 | G-Mart - Hokkaido | `mr10i02` | 6 |  |
| 10 | Kool Kit - Hokkaido | `mr10i03` | 13 |  |
| 11 | Magic Moves - Kyoto | `mr11i01` | 19 |  |
| 12 | G-Mart - Kyoto | `mr11i02` | 6 |  |
| 13 | Kool Kit - Kyoto | `mr11i03` | 17 |  |
| 14 | Magic Moves - Ehime | `mr12i01` | 15 |  |
| 15 | G-Mart - Ehime | `mr12i02` | 8 |  |
| 16 | Kool Kit - Ehime | `mr12i03` | 16 |  |
| 17 | Magic Moves - Osaka | `mr13i01` | 16 |  |
| 18 | G-Mart - Osaka | `mr13i02` | 8 |  |
| 19 | Kool Kit - Osaka | `mr13i03` | 13 |  |
| 20 | Magic Moves - Fukuoka | `mr14i01` | 17 |  |
| 21 | G-Mart - Fukuoka | `mr14i02` | 9 |  |
| 22 | Kool Kit - Fukuoka | `mr14i03` | 14 |  |
| 23 | Magic Moves - Okinawa | `mr15i01` | 16 |  |
| 24 | G-Mart - Okinawa | `mr15i02` | 9 |  |
| 25 | Kool Kit - Okinawa | `mr15i03` | 15 |  |
| 26 | Magic Moves - Fuji |  | 17 |  |
| 27 | G-Mart - Fuji |  | 9 |  |
| 28 | Kool Kit - Fuji |  | 13 |  |
| 29 | Super Shop |  | 18 |  |
| 30 | Kool Kit - Inazuma |  | 13 |  |
| 31 | Magic Moves - Osaka |  | 16 |  |
| 32 | G-Mart - Shopping Area |  | 6 |  |
| 33 | Magic Moves - Station |  | 17 |  |
| 34 | Magic Moves - Station |  | 17 |  |
| 35 | G-Mart - Laboratory |  | 9 |  |

## Cartes

Sources : `logic/<langue>/gmapbase_01–10.dat` (noms japonais des régions et des zones), script de la carte générale `eve25010100` (carte d'arrivée de chaque zone), scripts `21CC0000` / `22CCxxxx` (ouvertures, C24–C26), scripts de carte `mr_mbld` (liens). La ROM n'a **pas de nom anglais** pour les régions et les zones (images) : nom de région = traduction de Claude (`REGIONS`) ; pour une zone, on donne le nom officiel de sa 1re carte d'arrivée.

### Régions (carte du Japon)

Ouverte par le drapeau k (`0x4054 (1, k, k)`, C26). Tokyo est ouverte dès le début (`eve21010000`).

| N° | Nom (JP) | Région | Ouverte par | Chapitre |
|---|---|---|---|---|
| 1 | 東京 | Inazuma Town | `21010000`, `22020100` | 1 |
| 2 | 奈良 | Nara | `22020130` | 2 |
| 3 | 北海道 | Hokkaido | `22030150`, `22030170` | 3 |
| 4 | 京都 | Kyoto | `22040150`, `22040170` | 4 |
| 5 | 愛媛 | Ehime | `22050110` | 5 |
| 6 | 大阪 | Osaka | `22060200` | 6 |
| 7 | 福岡 | Fukuoka | `22070150` | 7 |
| 8 | 沖縄 | Okinawa | `22080150` | 8 |
| 9 | 富士 | Fuji Forest | `22091100` | 9 |

### Zones de la carte générale

Une zone = un point de la carte de sa région. **Chapitre (hypothèse, C25)** : 1re scène qui pose son drapeau (C26), sinon celui de sa région (Tokyo : dès le début). La carte d'arrivée change avec l'étape de l'histoire (variable 65541).

| Zone | Région | Nom (JP) | 1re arrivée (EN) | Cartes d'arrivée | Ajoutée par | Chapitre | Cartes atteintes | Coffres |
|---|---|---|---|---|---|---|---|---|
| 13 | 1 | 雷門中学 | Raimon Gate | `mr07b01`, `mr07b04` (étape ≥ 11300), `mr07b03` (étape ≥ 90300) | `22010600` | 1 | 11 | 20 |
| 14 | 1 | 鉄塔 | Tower | `mr02b02` | `22031100` | 3 | 4 | 5 |
| 15 | 1 | 河川敷 | River Bank | `mr02b04` | `21010000` | 1 | 2 | 6 |
| 16 | 1 | 商店街 | Shopping Area | `mr02b08` | aucune | 1 | 18 | 9 |
| 17 | 1 | 住宅街 | Mark's Street | `mr02b05` | `21010000` | 1 | 3 | 2 |
| 18 | 1 | 駅前 | Inazuma Station | `mr02b07` | `22011300` | 1 | 5 | 3 |
| 19 | 1 | 帝国学園 | Royal Academy | `mr03b01` | `22050600` | 5 | 2 | 1 |
| 20 | 1 | 傘美野 | Umbrella Junior High | `mr08b01`, `mr08b03` (étape ≥ 11300) | `22010900` | 1 | 3 | 4 |
| 21 | 1 | ダミーＢ | Inazuma Hospital | `mr01b07` | `22011200` | 1 | 4 | 6 |
| 25 | 2 | シカ公園 | Deer Park | `mr09b01` | `22020400` | 2 | 7 | 8 |
| 26 | 2 | 奈良市街地 | Nara - East | `mr09b03` | `22020130` | 2 | 7 | 8 |
| 27 | 2 | ＴＶ局 | Deer TV Entrance | `mr09b05` | `22020550` | 2 | 3 | 5 |
| 37 | 3 | 白恋中 | Alpine - School | `mr10b01` | `22030700` | 3 | 6 | 10 |
| 38 | 3 | 大雪原 | Northern Ridge | `mr10b05` | `22030300` | 3 | 6 | 10 |
| 39 | 3 | 北海道市街地 | Snowy Street - East | `mr10b03` | `22030150`, `22030170` | 3 | 5 | 6 |
| 49 | 4 | 漫遊寺中 | Cloister Entrance | `mr11b01` | `22040200` | 4 | 2 | 5 |
| 50 | 4 | 京都市街地 | Kyoto - Main Street | `mr11b03` | `22040150`, `22040170` | 4 | 6 | 5 |
| 61 | 5 | 埠頭 | Docks | `mr12b02` (étape ≥ 51100), `mr12b06` (étape ≥ 60000) | `22050500` | 5 | 3 | 4 |
| 62 | 5 | 愛媛市街地 | Ehime - West Street | `mr12b03` | `22050110` | 5 | 5 | 4 |
| 73 | 6 | ナニワランド | Entrance | `mr13b01` | `22060350` | 6 | 4 | 7 |
| 74 | 6 | 大阪市街地 | Osaka | `mr13b04` | `22060200` | 6 | 6 | 4 |
| 85 | 7 | 陽花戸中 | Fauxshore | `mr14b01` | `22070310` | 7 | 1 | 2 |
| 86 | 7 | 福岡市街地 | Downtown Fukuoka | `mr14b02` | `22070150` | 7 | 5 | 5 |
| 97 | 8 | 大海原中 | Mary Times | `mr15b01` | `22080250` | 8 | 1 | 3 |
| 98 | 8 | 沖縄市街地 | Okinawa | `mr15b03` | `22080150` | 8 | 4 | 4 |
| 109 | 9 | 星の使徒研究施設 | Laboratory Car Park | `mr16i07` | `22091700` | 9 | 33 | 16 |
| 110 | 9 | 富士樹海 | Forest Entrance | `mr16b01`, `mr99i03` | `22091100` | 9 | 42 | 19 |

### Graphe des cartes

210 cartes ont un script. Noms officiels de la mini-carte (scripts d'arrivée `2504xxxx`, `0x4037`) : 178 cartes nommées. Liens = sorties `0x4027` et portes `0x4021` (🔑 = clé exigée). **Chapitre (graphe)** = la plus tôt des zones qui atteignent la carte sans clé, ou chapitre de la porte à clé ; « après la fin » pour les cartes « クリア後 » de `SCRIPTINFOMAP.TXT`. **Chapitre (C17)** = l'ancienne estimation par les mentions des scènes, gardée pour les cartes que le graphe n'atteint pas. Le chapitre des coffres prend le graphe, sinon C17.

| Carte | Région | Nom (EN) | Nom (FR) | Zones | Chapitre (graphe) | Chapitre (C17) | Coffres | Liens |
|---|---|---|---|---|---|---|---|---|
| `mr01b07` | Inazuma Town | Inazuma Hospital | Hôpital Inazuma | 13, 21 | 1 | 10 | 3 | `mr01i29` |
| `mr01b52` | Inazuma Town |  |  |  |  | 1 |  | `mr01i01`, `mr02b02`, `mr01b04`, `mr01i11`, `mr01b06`, `mr01i02`, `mr01b91`, `mr01i08`, `mr05d00` |
| `mr01i27` | Inazuma Town | Hospital 2F | Hôpital 2e étage | 13, 21 | 1 | 1 |  | `mr07i03` |
| `mr01i29` | Inazuma Town | Hospital Reception | Hall de l'hôpital | 13, 21 | 1 | 10 | 1 | `mr01b07`, `mr07i03` |
| `mr02b02` | Inazuma Town | Tower | Tour | 14 | 3 | 1 | 3 | `mr01i02`, `mr02b13`, `mr02i11` |
| `mr02b03` | Inazuma Town | River Bank Pitch | Terrain de la rivière | 15 | 1 | 1 | 3 | `mr02b04` |
| `mr02b04` | Inazuma Town | River Bank | Rivière | 15 | 1 | 10 | 3 | `mr02b03` |
| `mr02b05` | Inazuma Town | Mark's Street | Résidences | 17 | 1 | 1 | 2 | `mr02i12` |
| `mr02b07` | Inazuma Town | Inazuma Station | Place de la gare | 16, 18 | 1 | 1 | 3 | `mr06b01`, `mr02i14`, `mr04b01`, `mr02i13` |
| `mr02b08` | Inazuma Town | Shopping Area | Rue commerçante | 16 | 1 | 1 | 3 | `mr02b09`, `mr02b11`, `mr02i03`, `mr02i01`, `mr02i04`, `mr02i02`, `mr02i08` |
| `mr02b09` | Inazuma Town | Shopping Arcade | Arcades | 16 | 1 | 1 |  | `mr02b08`, `mr02b07`, `mr02b10`, `mr02i05`, `mr02i06`, `mr02i07` |
| `mr02b10` | Inazuma Town | Warehouse | Hangar | 16 | 1 | 1 |  | `mr02b09`, `mr02i10` 🔑77 |
| `mr02b11` | Inazuma Town | Entertainment Alley | Ruelle com. | 16 | 1 | 1 | 1 | `mr02b08`, `mr02b12` |
| `mr02b12` | Inazuma Town | Shopping Area Pitch | Terrain rue com. | 16 | 1 | 1 |  | `mr02b11` |
| `mr02b13` | Inazuma Town | Tower Top | Etage de la tour | 14 | 3 | 9 |  | `mr02b02` |
| `mr02b91` | Inazuma Town |  |  |  |  | 1 |  | `mr01i02`, `mr02b92`, `mr02i11` |
| `mr02b92` | Inazuma Town |  |  |  |  | 1 |  | `mr02b91` |
| `mr02i01` | Inazuma Town | G-Mart | Goal-Marché | 16 | 1 | 1 |  | `mr02b08` |
| `mr02i02` | Inazuma Town | Kool Kit | L'Etoffe des héros | 16 | 1 | 1 |  | `mr02b08` |
| `mr02i03` | Inazuma Town | Chemist | Pharmacie rue com. | 16 | 1 | 1 |  | `mr02b08` |
| `mr02i04` | Inazuma Town | Model Shop | Modélisme | 16 | 1 | 1 |  | `mr02b08` |
| `mr02i05` | Inazuma Town | Rai Rai Noodles | Nouilles Rai Rai | 16 | 1 | 1 | 1 | `mr02b09` |
| `mr02i06` | Inazuma Town | Game Shop | Magasin de jeux | 16 | 1 | 1 |  | `mr02b09` |
| `mr02i07` | Inazuma Town | Kool Kit | L'Etoffe des héros | 16 | 1 | 1 |  | `mr02b09` |
| `mr02i08` | Inazuma Town | Maid Café | RAI@CAFE | 16 | 1 | 1 | 1 | `mr02b08` |
| `mr02i10` | Inazuma Town | Secret Warehouse | Hangar secret |  | 1 | 1 | 2 | `mr02b10` |
| `mr02i11` | Inazuma Town | Tower Hut | Cabane de la tour | 14 | 3 | 1 | 2 | `mr02b02` |
| `mr02i12` | Inazuma Town | Mark's House | Maison de Mark | 17 | 1 | 1 |  | `mr02b05`, `mr07i02` |
| `mr02i13` | Inazuma Town | G-Mart | Goal-Marché | 16, 18 | 1 | 1 |  | `mr02b07` |
| `mr02i14` | Inazuma Town | Chemist | Pharmacie de la gare | 16, 18 | 1 | 1 |  | `mr02b07` |
| `mr03b01` | Inazuma Town | Royal Academy | Couloir Roy. Ac. | 19 | 5 | 1 | 1 | `mr03i01` |
| `mr03i01` | Inazuma Town | Royal Academy Gate | Royal Academy | 19 | 5 | 5 |  | `mr03b01` |
| `mr07b01` | Inazuma Town | Raimon Gate | Cour du collège | 13 | 1 | 1 | 5 | `mr07b02` |
| `mr07b02` | Inazuma Town | Raimon Club Room | Club de foot | 13 | 1 | 1 | 4 | `mr07b01`, `mr07i06`, `mr01b07` |
| `mr07b03` | Inazuma Town | New Raimon | Cour du collège | 13 | 9 | 9 | 4 |  |
| `mr07b04` | Inazuma Town | Raimon Gate | Cour du collège | 13 | 1 | 1 | 5 | `mr07b05` |
| `mr07b05` | Inazuma Town | Raimon Club Room | Club de foot | 13 | 1 | 1 | 4 | `mr07b04`, `mr07i06` |
| `mr07i01` | Inazuma Town | Governor's Bunker | Abri du directeur | 13 | 1 | 1 | 1 | `mr07i06` |
| `mr07i02` | Inazuma Town | Mark's Room | Chambre de Mark | 17 | 1 | 1 |  | `mr02i12` |
| `mr07i03` | Inazuma Town | Hospital 1F | Hôpital 1er étage | 13, 21 | 1 | 1 | 2 | `mr01i29`, `mr01i27` |
| `mr07i06` | Inazuma Town | Outside Bunker | Entrée abri | 13 | 1 | 1 |  | `mr07i01` |
| `mr08b01` | Inazuma Town | Umbrella Junior High | Collège Umbrella | 20 | 1 | 1 | 4 | `mr00b01` |
| `mr08b03` | Inazuma Town | Umbrella Junior High | Collège Umbrella | 20 | 1 | 1 | 3 |  |
| `mr09b01` | Nara | Deer Park | Parc Deerfield | 25, 26 | 2 | 2 | 3 | `mr09b02`, `mr09b04` |
| `mr09b02` | Nara | Deer Park - Statue | Statue du daim | 25, 26 | 2 | 2 | 2 | `mr09b01` |
| `mr09b03` | Nara | Nara - East | Nara - Est | 25, 26 | 2 | 2 | 2 | `mr09b04`, `mr09i01`, `mr09i03` |
| `mr09b04` | Nara | Nara - West | Nara - Ouest | 25, 26 | 2 | 2 | 1 | `mr09b03`, `mr09b01`, `mr09i02` |
| `mr09b05` | Nara | Deer TV Entrance | Entrée Deer TV | 27 | 2 | 2 | 3 | `mr09i05` |
| `mr09b06` | Nara |  |  |  |  | 2 |  |  |
| `mr09i01` | Nara | Magic Moves | Footech | 25, 26 | 2 | 2 |  | `mr09b03` |
| `mr09i02` | Nara | G-Mart | Goal-Marché | 25, 26 | 2 | 2 |  | `mr09b04` |
| `mr09i03` | Nara | Kool Kit | L'Etoffe des héros | 25, 26 | 2 | 2 |  | `mr09b03` |
| `mr09i04` | Nara | Deer TV Roof | Toit de Deer TV | 27 | 2 | 2 | 1 | `mr09i05` |
| `mr09i05` | Nara | Deer TV Lobby | Hall de Deer TV | 27 | 2 | 2 | 1 | `mr09b05`, `mr09i04` |
| `mr10b01` | Hokkaido | Alpine - School | Collège Alpin | 37, 38 | 3 | 3 | 3 | `mr10b02` |
| `mr10b02` | Hokkaido | Alpine - Pitch | Terrain Alpin | 37, 38 | 3 | 3 | 2 | `mr10b01`, `mr10b08` |
| `mr10b03` | Hokkaido | Snowy Street - East | Hokkaïdo - Est | 39 | 3 | 3 | 4 | `mr10b04`, `mr10i01`, `mr10i02`, `mr10i03` |
| `mr10b04` | Hokkaido | Snowy Street - West | Hokkaïdo - Ouest | 39 | 3 | 3 | 2 | `mr10b03` |
| `mr10b05` | Hokkaido | Northern Ridge | Pic du Nord | 37, 38 | 3 | 3 | 3 | `mr10b06` |
| `mr10b06` | Hokkaido | Northern Ridge | Pic du Nord | 37, 38 | 3 | 3 |  | `mr10b05`, `mr10b07` |
| `mr10b07` | Hokkaido | Northern Ridge | Pic du Nord | 37, 38 | 3 | 3 | 2 | `mr10b06`, `mr10b08` |
| `mr10b08` | Hokkaido | Northern Ridge | Pic du Nord | 37, 38 | 3 | 3 |  | `mr10b02`, `mr10b07` |
| `mr10i01` | Hokkaido | Magic Moves | Footech | 39 | 3 | 3 |  | `mr10b03` |
| `mr10i02` | Hokkaido | G-Mart | Goal-Marché | 39 | 3 | 3 |  | `mr10b03` |
| `mr10i03` | Hokkaido | Kool Kit | L'Etoffe des héros | 39 | 3 | 3 |  | `mr10b03` |
| `mr11b01` | Kyoto | Cloister Entrance | Entrée Cloître | 49 | 4 | 4 | 1 | `mr11b02` |
| `mr11b02` | Kyoto | Cloister | Collège Cloître | 49 | 4 | 4 | 4 | `mr11b01` |
| `mr11b03` | Kyoto | Kyoto - Main Street | Kyoto - Grand-rue | 50 | 4 | 4 | 2 | `mr11b04`, `mr11i03`, `mr11b05`, `mr11i02` |
| `mr11b04` | Kyoto | Kyoto - East Street | Kyoto - Rue est | 50 | 4 | 4 | 2 | `mr11b03`, `mr11i01` |
| `mr11b05` | Kyoto | Kyoto - West Street | Kyoto - Rue ouest | 50 | 4 | 4 | 1 | `mr11b03` |
| `mr11i01` | Kyoto | Magic Moves | Footech | 50 | 4 | 4 |  | `mr11b04` |
| `mr11i02` | Kyoto | G-Mart | Goal-Marché | 50 | 4 | 4 |  | `mr11b03` |
| `mr11i03` | Kyoto | Kool Kit | L'Etoffe des héros | 50 | 4 | 4 |  | `mr11b03` |
| `mr12b02` | Ehime | Docks | Quais | 61 | 5 | 5 | 3 | `mr12b05` |
| `mr12b03` | Ehime | Ehime - West Street | Ehime - Rue ouest | 62 | 5 | 5 | 2 | `mr12b04`, `mr12i01`, `mr12i02` |
| `mr12b04` | Ehime | Ehime - East Street | Ehime - Rue est | 62 | 5 | 5 | 2 | `mr12b03`, `mr12i03` |
| `mr12b05` | Ehime | Royal Academy Rdx. | Nouvelle Royal Ac. | 61 | 5 | 5 | 1 | `mr12b02` |
| `mr12b06` | Ehime | Docks | Quais | 61 | 6 | 5 | 3 |  |
| `mr12i01` | Ehime | Magic Moves | Footech | 62 | 5 | 5 |  | `mr12b03` |
| `mr12i02` | Ehime | G-Mart | Goal-Marché | 62 | 5 | 5 |  | `mr12b03` |
| `mr12i03` | Ehime | Kool Kit | L'Etoffe des héros | 62 | 5 | 5 |  | `mr12b04` |
| `mr13b01` | Osaka | Entrance | Entrée du parc | 73 | 6 | 6 | 1 | `mr13b02` |
| `mr13b02` | Osaka | Naniwa Land Plaza | Place d'Osaka Land | 73 | 6 | 6 | 2 | `mr13b01`, `mr13b03` |
| `mr13b03` | Osaka | Naniwa Land Ride | Attractions | 73 | 6 | 6 | 3 | `mr13b02`, `mr13i05` |
| `mr13b04` | Osaka | Osaka | Osaka | 74 | 6 | 6 | 2 | `mr13b05`, `mr13i02` |
| `mr13b05` | Osaka | Shopping Area | Rue commerçante | 74 | 6 | 6 | 2 | `mr13b04`, `mr13i01`, `mr13i03`, `mr13i04` |
| `mr13i01` | Osaka | Magic Moves | Footech | 74 | 6 | 6 |  | `mr13b05` |
| `mr13i02` | Osaka | G-Mart | Goal-Marché | 74 | 6 | 6 |  | `mr13b04` |
| `mr13i03` | Osaka | Kool Kit | L'Etoffe des héros | 74 | 6 | 6 |  | `mr13b05` |
| `mr13i04` | Osaka | Pancake Café | Crêperie Hartland | 74 | 6 | 6 |  | `mr13b05` |
| `mr13i05` | Osaka | Haunted House Rear | Maison hantée | 73 | 6 | 6 | 1 |  |
| `mr14b01` | Fukuoka | Fauxshore | Collège Fauxshore | 85 | 7 | 7 | 2 |  |
| `mr14b02` | Fukuoka | Downtown Fukuoka | Fukuoka - Centre | 86 | 7 | 7 | 2 | `mr14b03`, `mr14i01`, `mr14i03` |
| `mr14b03` | Fukuoka | Old Park | Vieux parc | 86 | 7 | 7 | 3 | `mr14b02`, `mr14i02` |
| `mr14i01` | Fukuoka | Magic Moves | Footech | 86 | 7 | 7 |  | `mr14b02` |
| `mr14i02` | Fukuoka | G-Mart | Goal-Marché | 86 | 7 | 7 |  | `mr14b03` |
| `mr14i03` | Fukuoka | Kool Kit | L'Etoffe des héros | 86 | 7 | 7 |  | `mr14b02` |
| `mr15b01` | Okinawa | Mary Times | Mary Times Memorial | 97 | 8 | 8 | 3 |  |
| `mr15b03` | Okinawa | Okinawa | Okinawa | 98 | 8 | 8 | 4 | `mr15i01`, `mr15i02`, `mr15i03` |
| `mr15b04` | Okinawa | Lighthouse Top | Etage du phare |  |  | 8 | 1 | `mr15i05` |
| `mr15i01` | Okinawa | Magic Moves | Footech | 98 | 8 | 8 |  | `mr15b03` |
| `mr15i02` | Okinawa | G-Mart | Goal-Marché | 98 | 8 | 8 |  | `mr15b03` |
| `mr15i03` | Okinawa | Kool Kit | L'Etoffe des héros | 98 | 8 | 8 |  | `mr15b03` |
| `mr15i05` | Okinawa | Lighthouse GF | Phare rdc |  |  | 8 |  | `mr15b03`, `mr15b04`, `mr15i06` 🔑78 |
| `mr15i06` | Okinawa | Lighthouse Hut | Cabane du phare |  |  | 8 | 4 | `mr15i05` |
| `mr16b01` | Fuji Forest | Forest Entrance | Entrée de la forêt | 110 | 9 | 9 | 2 | `mr16b02`, `mr16b19`, `mr16b20` |
| `mr16b02` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b01`, `mr16b03`, `mr16b04` |
| `mr16b03` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b02`, `mr16b04` |
| `mr16b04` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b02`, `mr16b03`, `mr16b05`, `mr16b07`, `mr16b12` |
| `mr16b05` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 | 1 | `mr16b04`, `mr16b06`, `mr16b08` |
| `mr16b06` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b05` |
| `mr16b07` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 | 1 | `mr16b04` |
| `mr16b08` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b05`, `mr16b09` |
| `mr16b09` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b08`, `mr16b10`, `mr16b11` |
| `mr16b10` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 | 1 | `mr16b09` |
| `mr16b11` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b09`, `mr16b12`, `mr16b14`, `mr16b15` |
| `mr16b12` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b04`, `mr16b11`, `mr16b13` |
| `mr16b13` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 | 1 | `mr16b12` |
| `mr16b14` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b11` |
| `mr16b15` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b11`, `mr16b16` |
| `mr16b16` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b15`, `mr16b17`, `mr16b18`, `mr16b19` |
| `mr16b17` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 | 2 | `mr16b16` |
| `mr16b18` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b16` |
| `mr16b19` | Fuji Forest | Road To Lab | Route du complexe | 110 | 9 | 9 |  | `mr16b01`, `mr16b16` |
| `mr16b20` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b01`, `mr16b21`, `mr16b23` |
| `mr16b21` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b20`, `mr16b22` |
| `mr16b22` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 1 | `mr16b21` |
| `mr16b23` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b20`, `mr16b23`, `mr16b25` |
| `mr16b24` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 2 | `mr16b25` |
| `mr16b25` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b23`, `mr16b24`, `mr16b26` |
| `mr16b26` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b25`, `mr16b26`, `mr16b27` |
| `mr16b27` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b26`, `mr16b29` |
| `mr16b28` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 1 | `mr16b29` |
| `mr16b29` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b27`, `mr16b28`, `mr16b30`, `mr16b31` |
| `mr16b30` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 1 | `mr16b29`, `mr16b30` |
| `mr16b31` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b29`, `mr16b32`, `mr16b33` |
| `mr16b32` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 2 | `mr16b31` |
| `mr16b33` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b31`, `mr16b33`, `mr16b34` |
| `mr16b34` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b33`, `mr16b35` |
| `mr16b35` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b34`, `mr16b35`, `mr16b36`, `mr16b37` |
| `mr16b36` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin | 1 | `mr16b35` |
| `mr16b37` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b35`, `mr16b37`, `mr16b38` |
| `mr16b38` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b37`, `mr16b38`, `mr16b39` |
| `mr16b39` | Fuji Forest | Forest Maze | Sentier perdu | 110 | après la fin | après la fin |  | `mr16b38`, `mr16b40` |
| `mr16b40` | Fuji Forest | Deep Forest Cave | Grotte de la forêt | 110 | après la fin | après la fin | 3 | `mr16b39` |
| `mr16i05` | Fuji Forest | Alius Crystal Room | Pièce de la pierre |  |  | 9 | 1 | `mr16i09`, `mr16i20` |
| `mr16i06` | Fuji Forest | Alius Academy Pitch | Terrain du complexe | 109 | 9 | 9 |  | `mr16i33` |
| `mr16i07` | Fuji Forest | Laboratory Car Park | Parking du complexe | 109 | 9 | 9 | 2 | `mr16i10` |
| `mr16i08` | Fuji Forest |  |  |  |  | 9 |  |  |
| `mr16i09` | Fuji Forest | Alius Crystal Room | Pièce de la pierre |  |  | 9 | 2 | `mr16i05` |
| `mr16i10` | Fuji Forest | Laboratory GF | Complexe rdc | 109 | 9 | 9 | 1 | `mr16i13`, `mr16i07`, `mr16i11`, `mr16i12` |
| `mr16i11` | Fuji Forest | Laboratory GF | Complexe rdc | 109 | 9 | 9 |  | `mr16i10` |
| `mr16i12` | Fuji Forest | Laboratory GF | Complexe rdc | 109 | 9 | 9 | 1 | `mr16i10` |
| `mr16i13` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 | 1 | `mr16i20`, `mr16i10`, `mr16i18`, `mr16i19`, `mr16i15`, `mr16i17`, `mr16i14` |
| `mr16i14` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 |  | `mr16i16`, `mr16i13` |
| `mr16i15` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 |  | `mr16i13` |
| `mr16i16` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 |  | `mr16i14`, `mr16i25` |
| `mr16i17` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 | 1 | `mr16i13` |
| `mr16i18` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 | 1 | `mr16i13` |
| `mr16i19` | Fuji Forest | Laboratory 1F | Complexe 1er étage | 109 | 9 | 9 | 1 | `mr16i13` |
| `mr16i20` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 | 1 | `mr16i30`, `mr16i13`, `mr16i29`, `mr16i21`, `mr16i26`, `mr16i22` |
| `mr16i21` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i20` |
| `mr16i22` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i27`, `mr16i20` |
| `mr16i23` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i31`, `mr16i33` |
| `mr16i24` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i32` |
| `mr16i25` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i16`, `mr16i28` |
| `mr16i26` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 |  | `mr16i20` |
| `mr16i27` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 | 1 | `mr16i22` |
| `mr16i28` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 | 1 | `mr16i25` |
| `mr16i29` | Fuji Forest | Laboratory 2F | Complexe 2e étage | 109 | 9 | 9 | 1 | `mr16i20` |
| `mr16i30` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 | 1 | `mr16i20`, `mr16i36`, `mr16i39`, `mr16i35`, `mr16i38`, `mr16i34`, `mr16i37` |
| `mr16i31` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i23`, `mr16i40`, `mr16i36` |
| `mr16i32` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i34`, `mr16i24` |
| `mr16i33` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i23`, `mr16i06` |
| `mr16i34` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i32`, `mr16i30` |
| `mr16i35` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i30` |
| `mr16i36` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i30`, `mr16i31` |
| `mr16i37` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 |  | `mr16i30` |
| `mr16i38` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 | 1 | `mr16i30` |
| `mr16i39` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 | 1 | `mr16i30` |
| `mr16i40` | Fuji Forest | Laboratory 3F | Complexe 3e étage | 109 | 9 | 9 | 1 | `mr16i31` |
| `mr17d00` | ? | Training Facility | Centre d'entr. Osaka |  |  | 6 |  | `mr17d01`, `mr17d02`, `mr17d03`, `mr17d04`, `mr17d05`, `mr17d06`, `mr13b03` |
| `mr17d01` | ? |  |  |  |  | 6 |  | `mr17d01`, `mr17d07` |
| `mr17d02` | ? |  |  |  |  | 6 |  | `mr17d02`, `mr17d08` |
| `mr17d03` | ? |  |  |  |  | 6 |  | `mr17d03`, `mr17d09` |
| `mr17d04` | ? |  |  |  |  | 6 |  | `mr17d04`, `mr17d10` |
| `mr17d05` | ? |  |  |  |  | 6 |  | `mr17d05`, `mr17d11` |
| `mr17d06` | ? |  |  |  |  | 6 |  | `mr17d06`, `mr17d12` |
| `mr17d07` | ? |  |  |  |  | 6 |  |  |
| `mr17d08` | ? |  |  |  |  | 6 |  |  |
| `mr17d09` | ? |  |  |  |  | 6 |  |  |
| `mr17d10` | ? |  |  |  |  | 6 |  |  |
| `mr17d11` | ? |  |  |  |  | 6 |  |  |
| `mr17d12` | ? |  |  |  |  | 6 |  |  |
| `mr17d13` | ? |  |  |  |  | 6 |  |  |
| `mr18b00` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b01` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b02` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b03` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b04` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b05` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b06` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b07` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b08` | Caravan |  |  |  |  | 1 |  |  |
| `mr18b09` | Caravan |  |  |  |  | 1 |  |  |
| `mr99b01` | Tokyo (Diet) |  |  |  |  | 9 |  |  |
| `mr99b03` | Tokyo (Diet) |  |  |  |  | 9 |  |  |
| `mr99i01` | Tokyo (Diet) |  |  |  |  | 9 |  |  |
| `mr99i02` | Tokyo (Diet) |  |  |  |  | 9 |  |  |
| `mr99i03` | Tokyo (Diet) | Inazuma Bus | Caravane Inazuma | 110 | 9 | 9 |  | `mr00b01` |

**Cartes non atteintes par le graphe (38)** : `mr01b52`, `mr02b91`, `mr02b92`, `mr09b06`, `mr15b04`, `mr15i05`, `mr15i06`, `mr16i05`, `mr16i08`, `mr16i09`, `mr17d00`, `mr17d01`, `mr17d02`, `mr17d03`, `mr17d04`, `mr17d05`, `mr17d06`, `mr17d07`, `mr17d08`, `mr17d09`, `mr17d10`, `mr17d11`, `mr17d12`, `mr17d13`, `mr18b00`, `mr18b01`, `mr18b02`, `mr18b03`, `mr18b04`, `mr18b05`, `mr18b06`, `mr18b07`, `mr18b08`, `mr18b09`, `mr99b01`, `mr99b03`, `mr99i01`, `mr99i02`. On y entre par l'histoire, par un mécanisme pas encore trouvé (le phare d'Okinawa, le centre d'entraînement), ou ce sont des restes.

**Liens vers des cartes sans script (11)** : `mr00b01`, `mr01b04`, `mr01b06`, `mr01b91`, `mr01i01`, `mr01i02`, `mr01i08`, `mr01i11`, `mr04b01`, `mr05d00`, `mr06b01` (restes d'IE1, ou sortie vers la carte générale pour `mr00b01`).

## Matchs

Source : `games.dat`, noms dans `team.pkb`. 374 fiches : 15 histoire, match principal, 29 histoire, match secondaire, 38 revanche, 182 rencontre, 26 NNW (?), 84 équipe spéciale. Groupes d'après l'ordre des fiches (C10).

| Fiche | Équipe | Nom (EN) | Nom (FR) | Groupe |
|---|---|---|---|---|
| 1 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match principal |
| 2 | 32 | Epsilon | Epsilon | histoire, match principal |
| 3 | 33 | Genesis | Genesis | histoire, match principal |
| 4 | 34 | Advanced Epsilon | Epsilon + | histoire, match principal |
| 5 | 35 | Secret Service | Services secrets | histoire, match principal |
| 6 | 36 | Alpine | Alpin | histoire, match principal |
| 7 | 37 | Cloister | Cloître sacré | histoire, match principal |
| 8 | 38 | Royal Academy Rdx. | Nouvelle Royal Ac. | histoire, match principal |
| 9 | 39 | Fauxshore | Fauxshore | histoire, match principal |
| 10 | 40 | Mary Times | Mary Times | histoire, match principal |
| 11 | 41 | Dark Emperors | Empereurs noirs | histoire, match principal |
| 12 | 42 | Triple C | Triple C | histoire, match principal |
| 13 | 43 | Robot Guards | Robots de garde | histoire, match principal |
| 14 | 44 | Forest Team | Sous-bois FC | histoire, match principal |
| 15 | 45 | Young Inazuma | Jeunes Inazuma | histoire, match principal |
| 16 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match secondaire |
| 17 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match secondaire |
| 18 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match secondaire |
| 19 | 32 | Epsilon | Epsilon | histoire, match secondaire |
| 20 | 47 | Prominence | Prominence | histoire, match secondaire |
| 21 | 48 | Diamond Dust | Diamond Dust | histoire, match secondaire |
| 22 | 32 | Epsilon | Epsilon | histoire, match secondaire |
| 23 | 33 | Genesis | Genesis | histoire, match secondaire |
| 24 | 40 | Mary Times | Mary Times | histoire, match secondaire |
| 25 | 34 | Advanced Epsilon | Epsilon + | histoire, match secondaire |
| 26 | 34 | Advanced Epsilon | Epsilon + | histoire, match secondaire |
| 27 | 51 | ??? | ??? | histoire, match secondaire |
| 28 | 41 | Dark Emperors | Empereurs noirs | histoire, match secondaire |
| 29 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match secondaire |
| 30 | 35 | Secret Service | Services secrets | histoire, match secondaire |
| 31 | 31 | Gemini Storm | Temp. des Gémeaux | histoire, match secondaire |
| 32 | 38 | Royal Academy Rdx. | Nouvelle Royal Ac. | histoire, match secondaire |
| 33 | 10 | Zeus | Zeus | histoire, match secondaire |
| 34 | 41 | Dark Emperors | Empereurs noirs | histoire, match secondaire |
| 35 | 70 | ??? | ??? | histoire, match secondaire |
| 36 | 71 | Enemies | Adversaires | histoire, match secondaire |
| 37 | 72 | Agents | Agents | histoire, match secondaire |
| 38 | 73 | Delinquents | Repris de justesse | histoire, match secondaire |
| 39 | 74 | Agents | Agents | histoire, match secondaire |
| 40 | 75 | Agents | Agents | histoire, match secondaire |
| 41 | 76 | Dora & Friends | Dora et sa troupe | histoire, match secondaire |
| 42 | 77 | Agents | Agents | histoire, match secondaire |
| 43 | 49 | Chaos | Chaos | histoire, match secondaire |
| 44 | 81 | The Nakata Allstars | Légendes de Nakata | histoire, match secondaire |
| 51 | 2 | Royal Academy | Royal Academy | revanche |
| 52 | 3 | Occult | Occulte | revanche |
| 53 | 4 | Wild | Wild | revanche |
| 54 | 5 | Brainwashing | Cybertech | revanche |
| 55 | 6 | Otaku | Otaku | revanche |
| 56 | 7 | Shuriken | Shuriken | revanche |
| 57 | 8 | Farm | Terria | revanche |
| 58 | 9 | Kirkwood | Kirkwood | revanche |
| 59 | 10 | Zeus | Zeus | revanche |
| 60 | 11 | Inazuma Kids FC | Inazuma KFT | revanche |
| 61 | 12 | Umbrella | Umbrella | revanche |
| 62 | 13 | Street Sally's | Street Sally's | revanche |
| 63 | 35 | Secret Service | Services secrets | revanche |
| 64 | 80 | Alpine | Alpin | revanche |
| 65 | 37 | Cloister | Cloître sacré | revanche |
| 66 | 39 | Fauxshore | Fauxshore | revanche |
| 67 | 40 | Mary Times | Mary Times | revanche |
| 68 | 42 | Triple C | Triple C | revanche |
| 69 | 31 | Gemini Storm | Temp. des Gémeaux | revanche |
| 70 | 32 | Epsilon | Epsilon | revanche |
| 71 | 34 | Advanced Epsilon | Epsilon + | revanche |
| 72 | 33 | Genesis | Genesis | revanche |
| 73 | 47 | Prominence | Prominence | revanche |
| 74 | 48 | Diamond Dust | Diamond Dust | revanche |
| 75 | 38 | Royal Academy Rdx. | Nouvelle Royal Ac. | revanche |
| 76 | 43 | Robot Guards | Robots de garde | revanche |
| 77 | 2 | Royal Academy | Royal Academy | revanche |
| 78 | 3 | Occult | Occulte | revanche |
| 79 | 4 | Wild | Wild | revanche |
| 80 | 5 | Brainwashing | Cybertech | revanche |
| 81 | 6 | Otaku | Otaku | revanche |
| 82 | 7 | Shuriken | Shuriken | revanche |
| 83 | 8 | Farm | Terria | revanche |
| 84 | 9 | Kirkwood | Kirkwood | revanche |
| 85 | 11 | Inazuma Kids FC | Inazuma KFT | revanche |
| 86 | 12 | Umbrella | Umbrella | revanche |
| 87 | 13 | Street Sally's | Street Sally's | revanche |
| 88 | 49 | Chaos | Chaos | revanche |
| 101 | 101 | The Sharp Shooters | Tiguidou caribou | rencontre |
| 102 | 102 | The Goal Poachers | Ti ponts | rencontre |
| 103 | 103 | The Minnows | Roillés pas rouillés | rencontre |
| 104 | 104 | The Minnows | Roillés pas rouillés | rencontre |
| 105 | 105 | The Minnows | Roillés pas rouillés | rencontre |
| 106 | 106 | The Toe-Pokes | Fous guéris aguerris | rencontre |
| 107 | 107 | The Midfield Generals | Pinzuti pointus | rencontre |
| 108 | 108 | The Playmakers | Gros schtarffs | rencontre |
| 109 | 109 | The Scrappers | Une-deux reuleuleu | rencontre |
| 110 | 110 | The Sweepers | Ailiers cannés | rencontre |
| 111 | 111 | The Offside Traps | Rawette d'athlète | rencontre |
| 112 | 112 | The Goal Hangers | Arapèdes rapides | rencontre |
| 113 | 113 | The Equalisers | Boulets boucanés | rencontre |
| 114 | 114 | The Underdogs | Barda de combat | rencontre |
| 115 | 115 | The Hospital Balls | Merlans plan-plan  | rencontre |
| 116 | 116 | The One-Twos | Mouligas pugnaces | rencontre |
| 117 | 117 | The Slick Stepovers | Helvètes à la raclette | rencontre |
| 118 | 118 | The Cheeky Tricks | Panosses féroces | rencontre |
| 119 | 119 | The Net Busters | Crampons blinquants | rencontre |
| 120 | 120 | The Six Yard Boxes | Insolents de l'isula | rencontre |
| 121 | 121 | The Hat-Tricks | Talents lambineux | rencontre |
| 122 | 122 | The Comeback Kids | Kenavo les rigolos | rencontre |
| 123 | 123 | The Onion Bags | Tchots poteaux | rencontre |
| 124 | 124 | The Antlers | Daims domptés | rencontre |
| 125 | 125 | The Stag Knights | Dessert & dédain | rencontre |
| 126 | 126 | The 4-4-2s | Quinquins requinqués | rencontre |
| 127 | 127 | The Tough Tacklers | Kickers éclairs | rencontre |
| 128 | 128 | The Keepsie-Uppies | Ndamba rythmé | rencontre |
| 129 | 129 | The Route Ones | Les polis gones | rencontre |
| 130 | 130 | The Does and Don'ts | Hères sans but | rencontre |
| 131 | 131 | The Hart Breakers | Cerfs à rien | rencontre |
| 132 | 132 | The Corner Flags | Ch'tis ballonnés | rencontre |
| 133 | 133 | The Local Derbies | Onze des chèvres | rencontre |
| 134 | 134 | The Chocolate Mooses | Wapitis sans pitié | rencontre |
| 135 | 135 | The Rain Dears | Rennes du beau jeu | rencontre |
| 136 | 136 | The Red Noses | Cerfs-volants | rencontre |
| 137 | 137 | Go On My Venisons | Longs cornus | rencontre |
| 138 | 138 | The No Eye Deers | Caribous à bout | rencontre |
| 139 | 139 | Buck 'n' Broncos | Pieds de biche | rencontre |
| 140 | 140 | The Hind Legs | A la daim glinglin | rencontre |
| 141 | 141 | The Fawn Boxes | Forbans bizutés | rencontre |
| 142 | 142 | The Feint Harted | Faons fanfarons | rencontre |
| 143 | 143 | The Sleighers | Elans de sympathie | rencontre |
| 144 | 144 | The Hoofers | Yeux de biche | rencontre |
| 145 | 145 | The Hoofers | Yeux de biche | rencontre |
| 146 | 146 | The Goalden Hinds | Daguets au taquet | rencontre |
| 147 | 147 | The Hart and Souls | Brocards sans tares | rencontre |
| 148 | 148 | The Raindoes | Arcs-en-cerf | rencontre |
| 149 | 149 | The Snow Jokes | Butors givrés | rencontre |
| 150 | 150 | The Northern Souls | Frêles frimeurs frileux | rencontre |
| 151 | 151 | The Ice Caps | Gelée royale | rencontre |
| 152 | 152 | The Ice Caps | Gelée royale | rencontre |
| 153 | 153 | The Arctic Foxes | Fourrure sans foulure | rencontre |
| 154 | 154 | The Ski Masks | Skieurs masqués | rencontre |
| 155 | 155 | The All Whites | Blancs comme neige | rencontre |
| 156 | 156 | The Frost Biters | Passe-montagnes | rencontre |
| 157 | 157 | The Cold Shoulders | Banquise bancale | rencontre |
| 158 | 158 | The Icy Clearlys | Sales mômes de neige | rencontre |
| 159 | 159 | The Sleet and Greets | Battus en neige | rencontre |
| 160 | 160 | The Winter Wonders | Glaçons polissons | rencontre |
| 161 | 161 | The Polar Scorers | Virtuoses polaires | rencontre |
| 162 | 162 | The North Goals | Buteurs du Nord | rencontre |
| 163 | 163 | The Icy Wasters | Pointes de l'iceberg | rencontre |
| 164 | 164 | Team Tundra | Tiki-taka de la taïga | rencontre |
| 165 | 165 | The Monk Keys | Moines au carré | rencontre |
| 166 | 166 | The Fine Shrines | Prophètes en fête | rencontre |
| 167 | 167 | The Praymakers | Divine confrérie | rencontre |
| 168 | 168 | The Praymakers | Divine confrérie | rencontre |
| 169 | 169 | The Kyoto Pokes | Boute-en-train zen | rencontre |
| 170 | 170 | The Friar Ballers | Zeste de plénitude  | rencontre |
| 171 | 171 | Divinal Whistles | Force tranquille | rencontre |
| 172 | 172 | The Temple Tantrums | Pureté étincelante | rencontre |
| 173 | 173 | The Bad Habits | Prêcheurs pêchus | rencontre |
| 174 | 174 | The Red Cardinals | Sages intrépides | rencontre |
| 175 | 175 | The Pastor Bests | Guides clairvoyants | rencontre |
| 176 | 176 | The Wrap Chores | Champions cloîtrés | rencontre |
| 177 | 177 | The Holy Rollers | Reclus téméraires | rencontre |
| 178 | 178 | The Par Sons | Fossé aux moines | rencontre |
| 179 | 179 | The Show Gunners | Anachorètes poètes | rencontre |
| 180 | 180 | The Non-Prophets | Illuminés illettrés | rencontre |
| 181 | 181 | The Zenzitive Zouls | Pieux menteurs | rencontre |
| 182 | 182 | The Sandal Vandals | Rude solitude | rencontre |
| 183 | 183 | The Holey Robes | Sacrés sages | rencontre |
| 184 | 184 | Ehime Zing | Tonnerres de Brest | rencontre |
| 185 | 185 | The Ship Shapers | Marins d'eau douce | rencontre |
| 186 | 186 | The Dirty Divers | Plongeurs sans pleurs | rencontre |
| 187 | 187 | The Dirty Divers | Plongeurs sans pleurs | rencontre |
| 188 | 188 | The Sailor Souls | Pêcheurs menteurs | rencontre |
| 189 | 189 | The Quay Players | Prédateurs des mers | rencontre |
| 190 | 190 | The Mermaids | Sirènes souveraines | rencontre |
| 191 | 191 | The Back of the Nets | Poissons pas nés | rencontre |
| 192 | 192 | The Captains | Capitaines mollasses | rencontre |
| 193 | 193 | The Salty Sea Dogs | Langueur océane | rencontre |
| 194 | 194 | The Cruisers | Flibustiers chevronnés | rencontre |
| 195 | 195 | The Jolly Dodgers | Crevettes vedettes | rencontre |
| 196 | 196 | The Boaters | Frégate scélérate | rencontre |
| 197 | 197 | The Rusty Stanchions | Plancton planqué | rencontre |
| 198 | 198 | The Tankers | Rameurs sans peur | rencontre |
| 199 | 199 | The Sub Maroons | Sombreros de la mer | rencontre |
| 200 | 200 | The Overboards | Matelots zigotos | rencontre |
| 201 | 201 | The Goal Lubbers | Cabillauds rigolos | rencontre |
| 202 | 202 | The Ehime Buoys | Harengs marrants | rencontre |
| 203 | 203 | The Deep Sea Divers | Gambettes d'attaque | rencontre |
| 204 | 204 | The Apples & Pears | Francs tireurs | rencontre |
| 205 | 205 | The Dog & Bones | Libéros réglos | rencontre |
| 206 | 206 | The China Plates | Frappes à la trappe | rencontre |
| 207 | 207 | The Half Inches | Catenaccio avec brio | rencontre |
| 208 | 208 | The Lemon Squeezies | Dribbleurs trompeurs | rencontre |
| 209 | 209 | The Porkie Pies | Remontée effrontée | rencontre |
| 210 | 210 | The Rosie Lees | Buteurs embusqués | rencontre |
| 211 | 211 | The Skyrockets | Triplés appliqués | rencontre |
| 212 | 212 | The Bread Knives | Choix corneriens | rencontre |
| 213 | 213 | The Butcher's Hooks | Toque olé | rencontre |
| 214 | 214 | The Cream Crackers | Terreurs du terrain | rencontre |
| 215 | 215 | The Tea Leaves | Secret de la lucarne | rencontre |
| 216 | 216 | The April Fools | Prolongations à fond | rencontre |
| 217 | 217 | The Toby Jugs | Canonniers musclés | rencontre |
| 218 | 218 | The Babbling Brooks | Coup de pied pelé | rencontre |
| 219 | 219 | The Bacon and Eggs | Droit au but | rencontre |
| 220 | 220 | The Turtle Doves | Pourfendeurs du filet | rencontre |
| 221 | 221 | The Hit & Misses | Passeurs passables | rencontre |
| 222 | 222 | The Tin Tacks | Lumières du foot | rencontre |
| 223 | 223 | The Currant Buns | Foot à lier | rencontre |
| 224 | 224 | The Jam Jars | Pieds gauches | rencontre |
| 225 | 225 | The Brown Breads | Tirs obus | rencontre |
| 226 | 226 | The Off Ciders | Les moissons du cåur | rencontre |
| 227 | 227 | The Hay Makers | Poulailler bigarré | rencontre |
| 228 | 228 | The Raging Balls | Rois de la carotte | rencontre |
| 229 | 229 | The Tractor Beams | Petits pois primeur | rencontre |
| 230 | 230 | The Heavy Reins | Taupes modèles | rencontre |
| 231 | 231 | The Heavy Reins | Taupes modèles | rencontre |
| 232 | 232 | The Cattle Nine Tails | Tracteurs poussifs | rencontre |
| 233 | 233 | The Donkey Hays | Champs de vision | rencontre |
| 234 | 234 | The Rooster Rulers | Taureaux retors | rencontre |
| 235 | 235 | The Shear Skills | Semeurs partis | rencontre |
| 236 | 236 | The Bumble B Team | Vendange sportive | rencontre |
| 237 | 237 | The Penalty Foxes | Canards entraînés | rencontre |
| 238 | 238 | The Hoolig Hens | Phase de poules | rencontre |
| 239 | 239 | The Free-Range Kicks | Graines de champion | rencontre |
| 240 | 240 | The Bakers Eleven | Ravageurs rageurs | rencontre |
| 241 | 241 | The Stone Walls | Coureurs des champs | rencontre |
| 242 | 242 | The Surfer Dudes | Surfeurs survitaminés | rencontre |
| 243 | 243 | The Beach Bombers | Héros de la planche | rencontre |
| 244 | 244 | The Beach Bombers | Héros de la planche | rencontre |
| 245 | 245 | The Goal-Hang Tens | Danse avec la vague | rencontre |
| 246 | 246 | The Rip Curlers | Vétérans des plages | rencontre |
| 247 | 247 | The Mexican Waves | Creux de la vague | rencontre |
| 248 | 248 | The Whirlpools | Riders du ballon rond | rencontre |
| 249 | 249 | The Sure Lines | Déferlante du rythme | rencontre |
| 250 | 250 | Shack Tactics | Des gars houleux | rencontre |
| 251 | 251 | Beach Volley Ballers | Sables mouvants | rencontre |
| 252 | 252 | The Sandballers | Surfeurs frimeurs | rencontre |
| 253 | 253 | The Sunburns | Passeurs de barre | rencontre |
| 254 | 254 | The Easy Coasters | Beaux rouleaux | rencontre |
| 255 | 255 | The Sunset Shooters | Flow motion | rencontre |
| 256 | 256 | The Goal Crabbers | Rebelles relax | rencontre |
| 257 | 257 | The Shin Barkers | Pouces verts | rencontre |
| 258 | 258 | The Lichen Its | Vers verts | rencontre |
| 259 | 259 | The Bootanists | Libéros écolos | rencontre |
| 260 | 260 | The Firs Eleven | Bouffées d'oxygène | rencontre |
| 261 | 261 | The Tree Surgeons | Mauvaises herbes | rencontre |
| 262 | 262 | The Square Roots | Footosynthèse | rencontre |
| 263 | 263 | The Evergreens | Talents en fleur | rencontre |
| 264 | 264 | The Hatchet Men | Chlorophylle en péril | rencontre |
| 265 | 265 | The Vinal Whistles | Onze champêtre | rencontre |
| 266 | 266 | The Pinecones | Mirifique botanique | rencontre |
| 267 | 267 | The Pinalists | Mondial végétal | rencontre |
| 268 | 268 | The Football Nuts | Panique organique | rencontre |
| 269 | 269 | The Going Fir Goals | Tri au but | rencontre |
| 270 | 264 | The Hatchet Men | Chlorophylle en péril | rencontre |
| 271 | 265 | The Vinal Whistles | Onze champêtre | rencontre |
| 272 | 266 | The Pinecones | Mirifique botanique | rencontre |
| 273 | 267 | The Pinalists | Mondial végétal | rencontre |
| 274 | 268 | The Football Nuts | Panique organique | rencontre |
| 275 | 103 | The Minnows | Roillés pas rouillés | rencontre |
| 276 | 106 | The Toe-Pokes | Fous guéris aguerris | rencontre |
| 277 | 111 | The Offside Traps | Rawette d'athlète | rencontre |
| 278 | 112 | The Goal Hangers | Arapèdes rapides | rencontre |
| 279 | 126 | The 4-4-2s | Quinquins requinqués | rencontre |
| 280 | 127 | The Tough Tacklers | Kickers éclairs | rencontre |
| 281 | 128 | The Keepsie-Uppies | Ndamba rythmé | rencontre |
| 282 | 270 | The Goal Sharks | Bonnes vibrations | rencontre |
| 300 | 600 | NNW-B01 | OSK-B01 | NNW (?) |
| 301 | 601 | NNW-B02 | OSK-B02 | NNW (?) |
| 302 | 602 | NNW-B03 | OSK-B03 | NNW (?) |
| 303 | 603 | NNW-B04 | OSK-B04 | NNW (?) |
| 304 | 604 | NNW-B05 | OSK-B05 | NNW (?) |
| 305 | 605 | NNW-B06 | OSK-B06 | NNW (?) |
| 306 | 606 | NNW-B07 | OSK-B07 | NNW (?) |
| 307 | 607 | NNW-B08 | OSK-B08 | NNW (?) |
| 308 | 620 | NNW-Z01 | OSK-Z01 | NNW (?) |
| 309 | 621 | NNW-Z02 | OSK-Z02 | NNW (?) |
| 310 | 622 | NNW-Z03 | OSK-Z03 | NNW (?) |
| 311 | 623 | NNW-Z04 | OSK-Z04 | NNW (?) |
| 312 | 624 | NNW-Z05 | OSK-Z05 | NNW (?) |
| 313 | 625 | NNW-Z06 | OSK-Z06 | NNW (?) |
| 314 | 626 | NNW-Z07 | OSK-Z07 | NNW (?) |
| 315 | 627 | NNW-Z08 | OSK-Z08 | NNW (?) |
| 316 | 628 | NNW-Z09 | OSK-Z09 | NNW (?) |
| 317 | 629 | NNW-Z10 | OSK-Z10 | NNW (?) |
| 318 | 630 | NNW-Z11 | OSK-Z11 | NNW (?) |
| 319 | 631 | NNW-Z12 | OSK-Z12 | NNW (?) |
| 320 | 632 | NNW-Z13 | OSK-Z13 | NNW (?) |
| 321 | 633 | NNW-Z14 | OSK-Z14 | NNW (?) |
| 322 | 634 | NNW-Z15 | OSK-Z15 | NNW (?) |
| 323 | 635 | NNW-Z16 | OSK-Z16 | NNW (?) |
| 324 | 636 | NNW-Z17 | OSK-Z17 | NNW (?) |
| 325 | 637 | NNW-Z18 | OSK-Z18 | NNW (?) |
| 350 | 500 | Neo Royal | Royal Ac. unifiée | équipe spéciale |
| 351 | 501 | Team Canon | Equipe Canon | équipe spéciale |
| 352 | 502 | Alius A | Alius A | équipe spéciale |
| 353 | 503 | Grown-Ups | Adultes | équipe spéciale |
| 354 | 504 | National Team A | Meilleurs A | équipe spéciale |
| 355 | 505 | Inazuma 08 | Best of Inazuma 1 | équipe spéciale |
| 356 | 45 | Young Inazuma | Jeunes Inazuma | équipe spéciale |
| 357 | 507 | Front & Back Kings A | Cloître Academy A | équipe spéciale |
| 358 | 508 | Little Team | Lilliputiens | équipe spéciale |
| 359 | 509 | Old Kirkwood | Bon vieux Kirkwood | équipe spéciale |
| 360 | 510 | FF Regional Pick A | Qualif. FF A | équipe spéciale |
| 361 | 511 | FF National Pick A | Tournoi FF A | équipe spéciale |
| 362 | 512 | Gods And Aliens | Ciel et Univers | équipe spéciale |
| 363 | 513 | Dark's All Stars | Favoris de Dark | équipe spéciale |
| 364 | 514 | Team Blaze | Equipe S. Blaze | équipe spéciale |
| 365 | 515 | Alius B | Alius B | équipe spéciale |
| 366 | 516 | Cutesy A | Mignonnes A | équipe spéciale |
| 367 | 517 | National Team B | Meilleurs du pays B | équipe spéciale |
| 368 | 518 | Inazuma 09 | Best of Inazuma 2 | équipe spéciale |
| 369 | 519 | National Youth A | Jeunes du pays A | équipe spéciale |
| 370 | 520 | Front & Back Kings B | Cloître Academy B | équipe spéciale |
| 371 | 521 | Glasses A | Lunettes A | équipe spéciale |
| 372 | 522 | Foreign Students | Expatriés | équipe spéciale |
| 373 | 523 | FF Regional Pick B | Qualif. FF B | équipe spéciale |
| 374 | 524 | FF National Pick B | Tournoi FF B | équipe spéciale |
| 375 | 525 | ? |  | équipe spéciale |
| 376 | 526 | Team Inazuma A | Inazuma A | équipe spéciale |
| 377 | 527 | Raimon Subs A | Ultra Raimon A | équipe spéciale |
| 378 | 528 | The Card | Cartes | équipe spéciale |
| 379 | 529 | Super Otaku | Super Otaku | équipe spéciale |
| 380 | 530 | Advanced Occult | Occulte + | équipe spéciale |
| 381 | 531 | Super Triple C | Super Triple C | équipe spéciale |
| 382 | 532 | Advanced Kids | Inazuma KFT + | équipe spéciale |
| 383 | 533 | Benchers 1 | Chauffeurs de banc 1 | équipe spéciale |
| 384 | 534 | Benchers 2 | Chauffeurs de banc 2 | équipe spéciale |
| 385 | 535 | Benchers 3 | Chauffeurs de banc 3 | équipe spéciale |
| 386 | 536 | Benchers 4 | Chauffeurs de banc 4 | équipe spéciale |
| 387 | 537 | Benchers 5 | Chauffeurs de banc 5 | équipe spéciale |
| 388 | 538 | Benchers 6 | Chauffeurs de banc 6 | équipe spéciale |
| 389 | 539 | Masked Men A | Masques A | équipe spéciale |
| 390 | 540 | Masked Men B | Masques B | équipe spéciale |
| 391 | 541 | Strange Guys A | Types suspects A | équipe spéciale |
| 392 | 542 | Strange Guys B | Types suspects B | équipe spéciale |
| 393 | 543 | Raimon Subs B | Ultra Raimon B | équipe spéciale |
| 394 | 544 | National Youth B | Jeunes du pays B | équipe spéciale |
| 395 | 545 | Glasses B | Lunettes B | équipe spéciale |
| 396 | 546 | Cutesy B | Mignonnes B | équipe spéciale |
| 397 | 548 | Team Inazuma B | Inazuma B | équipe spéciale |
| 398 | 549 | Adv. Secret Service | Serv. secrets + | équipe spéciale |
| 399 | 550 | New Alpine | Néo Alpin | équipe spéciale |
| 400 | 551 | New Cloister | Néo Cloître | équipe spéciale |
| 401 | 552 | New Fauxshore | Néo Fauxshore | équipe spéciale |
| 402 | 553 | New Mary Times | Néo Mary Times | équipe spéciale |
| 403 | 554 | New Royal Redux | Néo Nouv. Roy. Ac. | équipe spéciale |
| 404 | 555 | New Gemini | Néo Tempête | équipe spéciale |
| 405 | 556 | New Epsilon | Néo Epsilon | équipe spéciale |
| 406 | 557 | New Genesis | Néo Genesis | équipe spéciale |
| 407 | 558 | New Wild | Néo Wild | équipe spéciale |
| 408 | 559 | New Brainwashing | Néo Cybertech | équipe spéciale |
| 409 | 560 | New Otaku | Néo Otaku | équipe spéciale |
| 410 | 561 | New Royal Academy | Néo Royal Academy | équipe spéciale |
| 411 | 562 | New Shuriken | Néo Shuriken | équipe spéciale |
| 412 | 563 | New Farm | Néo Terria | équipe spéciale |
| 413 | 564 | New Kirkwood | Néo Kirkwood | équipe spéciale |
| 414 | 565 | New Zeus | Néo Zeus | équipe spéciale |
| 415 | 14 | Inazuma Veterans | Ancien Inazuma | équipe spéciale |
| 494 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 495 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 496 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 497 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 498 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 499 | 101 | The Sharp Shooters | Tiguidou caribou | équipe spéciale |
| 500 | 1 | Raimon | Raimon | équipe spéciale |
| 501 | 3 | Occult | Occulte | équipe spéciale |
| 502 | 80 | Alpine | Alpin | équipe spéciale |
| 503 | 4 | Wild | Wild | équipe spéciale |
| 504 | 31 | Gemini Storm | Temp. des Gémeaux | équipe spéciale |
| 505 | 505 | Inazuma 08 | Best of Inazuma 1 | équipe spéciale |
| 506 | 505 | Inazuma 08 | Best of Inazuma 1 | équipe spéciale |
| 507 | 25 | ? |  | équipe spéciale |
| 508 | 36 | Alpine | Alpin | équipe spéciale |
| 509 | 36 | Alpine | Alpin | équipe spéciale |
| 510 | 102 | The Goal Poachers | Ti ponts | équipe spéciale |
| 511 | 4 | Wild | Wild | équipe spéciale |

## Réseau (`JinmyakuData.dat`)

203 cases, 213 liens ; jalons : 44 recrues et 9 fins de chapitre ; 62 consignes.

| Sorte | N° | Titre (EN) | Titre (FR) |
|---|---|---|---|
| recrue | 301 | Jimmy Mach joined your team! | Jimmy Mach a rejoint votre équipe! |
| fin de chapitre | 120 | Chapter 2 completed! | Chapitre 2 terminé! |
| recrue | 209 | Hans Randall joined your team! | Hans Randall a rejoint votre équipe! |
| recrue | 1009 | Ryan Ferry joined your team! | Ryan Ferry a rejoint votre équipe! |
| fin de chapitre | 130 | Chapter 3 completed! | Chapitre 3 terminé! |
| recrue | 51 | Burt Wolf joined your team! | Burt Wolf a rejoint votre équipe! |
| recrue | 2747 | August Dyers joined your team! | August Dyers a rejoint votre équipe! |
| recrue | 2151 | Xene joined your team! | Xene a rejoint votre équipe! |
| recrue | 2535 | Mark Smudge joined your team! | Mark Smudge a rejoint votre équipe! |
| recrue | 2642 | Elegance Stuckon joined your team! | Elegance Stuckon a rejoint votre équipe! |
| recrue | 530 | Penfold Pulper joined your team! | Penfold Pulper a rejoint votre équipe! |
| fin de chapitre | 140 | Chapter 4 completed! | Chapitre 4 terminé! |
| fin de chapitre | 150 | Chapter 5 completed! | Chapitre 5 terminé! |
| recrue | 2569 | Ralph Vance joined your team! | Ralph Vance a rejoint votre équipe! |
| recrue | 2892 | Tailor Wilden joined your team! | Tailor Wilden a rejoint votre équipe! |
| recrue | 148 | Orville Newman joined your team! | Orville Newman a rejoint votre équipe! |
| recrue | 2687 | Steve Squander joined your team! | Steve Squander a rejoint votre équipe! |
| recrue | 2559 | Chloe Glazier joined your team! | Chloe Glazier a rejoint votre équipe! |
| recrue | 2408 | Dora Delight joined your team! | Dora Delight a rejoint votre équipe! |
| recrue | 328 | Harry Caine joined your team! | Harry Caine a rejoint votre équipe! |
| recrue | 2538 | Chase Spoor joined your team! | Chase Spoor a rejoint votre équipe! |
| recrue | 2867 | Jasmin Trier joined your team! | Jasmin Trier a rejoint votre équipe! |
| recrue | 2757 | Dom Edarry joined your team! | Dom Edarry a rejoint votre équipe! |
| recrue | 930 | Jay Pan joined your team! | Jay Pan a rejoint votre équipe! |
| recrue | 126 | Phil Wingate joined your team! | Phil Wingate a rejoint votre équipe! |
| recrue | 387 | Vinny O'Gaines joined your team! | Vinny O'Gaines a rejoint votre équipe! |
| recrue | 2301 | Ken Ironwall joined your team! | Ken Ironwall a rejoint votre équipe! |
| recrue | 567 | Vince Bull joined your team! | Vince Bull a rejoint votre équipe! |
| recrue | 2110 | Janus joined your team! | Janus a rejoint votre équipe! |
| recrue | 2578 | Nancy Polearm joined your team! | Nancy Polearm a rejoint votre équipe! |
| recrue | 2368 | Sue Sparrow joined your team! | Sue Sparrow a rejoint votre équipe! |
| fin de chapitre | 160 | Chapter 6 completed! | Chapitre 6 terminé! |
| fin de chapitre | 190 | Chapter 9 completed! | Chapitre 9 terminé! |
| recrue | 2674 | Mac Robat joined your team! | Mac Robat a rejoint votre équipe! |
| recrue | 783 | Will Stonehead joined your team! | Will Stonehead a rejoint votre équipe! |
| recrue | 835 | Bill Dozer joined your team! | Bill Dozer a rejoint votre équipe! |
| recrue | 2443 | Hellen Hearth joined your team! | Hellen Hearth a rejoint votre équipe! |
| recrue | 2584 | Jesse Spiller joined your team! | Jesse Spiller a rejoint votre équipe! |
| recrue | 2304 | Shirley Stevens joined your team! | Shirley Stevens a rejoint votre équipe! |
| recrue | 2565 | Clef Bassett joined your team! | Clef Bassett a rejoint votre équipe! |
| recrue | 2725 | Curtis Rebell joined your team! | Curtis Rebell a rejoint votre équipe! |
| recrue | 2350 | Tyke Wando joined your team! | Tyke Wando a rejoint votre équipe! |
| recrue | 2382 | Drancis Fake joined your team! | Drancis Fake a rejoint votre équipe! |
| recrue | 802 | Jonny Strutt joined your team! | Jonny Strutt a rejoint votre équipe! |
| fin de chapitre | 200 | Chapter 10 completed! | Chapitre 10 terminé! |
| fin de chapitre | 170 | Chapter 7 completed! | Chapitre 7 terminé! |
| fin de chapitre | 180 | Chapter 8 completed! | Chapitre 8 terminé! |
| recrue | 2550 | Rod Sweeper joined your team! | Rod Sweeper a rejoint votre équipe! |
| recrue | 310 | Mark Sudor joined your team! | Mark Sudor a rejoint votre équipe! |
| recrue | 2441 | Daisy Fields joined your team! | Daisy Fields a rejoint votre équipe! |
| recrue | 61 | Charlie Boardfield joined your team! | Charlie Boardfield a rejoint votre équipe! |
| recrue | 190 | Byron Love joined your team! | Byron Love a rejoint votre équipe! |
| recrue | 169 | Marvin Murdock joined your team! | Marvin Murdock a rejoint votre équipe! |

Consignes :

| N° | Consigne (EN) | Consigne (FR) |
|---|---|---|
| 1 | You need more Friendship points. | Il faut %s points d'amitié. |
| 2 | Raise your team level. | L'équipe doit être niveau %s. |
| 3 | Get more Fire players. | Il faut %s joueurs de type feu. |
| 4 | You need more Prestige points. | Il faut %s points de motivation. |
| 5 | Get more Air players. | Il faut %s joueurs de type air. |
| 6 | Get more Wood players. | Il faut %s joueurs de type bois. |
| 7 | Get more Earth players. | Il faut %s joueurs de type terre. |
| 8 | Get scouting! | C'est parti pour le recrutement! |
| 9 | Play a Connect match XXX times. | Jouer %s matchs en multijoueur. |
| 50 | Scout Jimmy Mach at Alpine Jr High. | Recruter Jimmy Mach au collège Alpin. |
| 51 | Scout Bill Dozer at the Riverbank. | Recruter Bill Dozer à la rivière. |
| 52 | Scout Ryan Ferry at the Riverbank. | Recruter Ryan Ferry à la rivière. |
| 53 | Scout Jonny Strutt at the Riverbank. | Recruter Jonny Strutt à la rivière. |
| 54 | Scout August Dyers in Deer Park. | Recruter August Dyers au parc Deerfield. |
| 55 | Scout Elegance Stuckon in Deer Park. | Recruter Elegance Stuckon au parc Deerfield. |
| 56 | Scout Penfold Pulper in Kyoto. | Recruter Penfold Pulper à Kyoto. |
| 57 | Scout Harry Caine at Alpine Jr High. | Recruter Harry Caine au collège Alpin. |
| 58 | Scout Jasmin Trier at Cloister Academy. | Recruter Jasmin Trier au Cloître sacré. |
| 59 | Scout Chloe Glazier in Ehime. | Recruter Chloe Glazier à Ehime. |
| 60 | Scout Chase Spoor in Hokkaido. | Recruter Chase Spoor à Hokkaïdo. |
| 61 | Scout Mark Smudge at Alpine Jr High. | Recruter Mark Smudge au collège Alpin. |
| 62 | Scout Dom Edarry in Kyoto. | Recruter Dom Edarry à Kyoto. |
| 63 | Scout Nancy Polearm in Ehime docks. | Recruter Nancy Polearm sur les quais d'Ehime. |
| 64 | Scout Jay Pan in Naniwa Land. | Recruter Jay Pan à Osaka Land. |
| 65 | Scout Clef Bassett in Ehime docks. | Recruter Clef Bassett sur les quais d'Ehime. |
| 66 | Scout Ralph Vance in Fukuoka. | Recruter Ralph Vance à Fukuoka. |
| 67 | Scout Vinny O'Gaines in Fukuoka. | Recruter Vinny O'Gaines à Fukuoka. |
| 68 | Scout Tailor Wilden in Ehime docks. | Recruter Tailor Wilden sur les quais d'Ehime. |
| 70 | Recruit Sue Sparrow from Redux. | Transférer Sue Sparrow de la Nouv. Roy. Ac. |
| 71 | Scout Mac Robat in Ehime. | Recruter Mac Robat à Ehime. |
| 72 | Scout Rod Sweeper in Fuji Forest. | Recruter Rod Sweeper dans la forêt de Fuji. |
| 73 | Recruit Hellen Hearth from Triple C. | Transférer Hellen Hearth de la Triple C. |
| 74 | Scout Curtis Rebell in Fukuoka. | Recruter Curtis Rebell à Fukuoka. |
| 75 | Scout Will Stonehead in Fuji Forest. | Recruter Will Stonehead dans la forêt de Fuji. |
| 76 | Scout Steve Squander at Mary Times Jr High. | Recruter Steve Squander à Mary Times. |
| 77 | Recruit Phil Wingate from Shuriken Jr High. | Transférer Phil Wingate du collège Shuriken. |
| 78 | Scout Mark Sudor in Fuji Forest. | Recruter Mark Sudor dans la forêt de Fuji. |
| 79 | Scout Jesse Spiller at Mary Times Jr High. | Recruter Jesse Spiller à Mary Times. |
| 80 | Recruit Tyke Wando from Cloister Academy. | Transférer Tyke Wando du Cloître sacré. |
| 81 | Scout Vince Bull at Mary Times Jr High. | Recruter Vince Bull à Mary Times. |
| 82 | Recruit Ken Ironwall from Secret Service. | Transférer Ken Ironwall des Services secrets. |
| 83 | Recruit Drancis Fake from Fauxshore Jr High. | Transférer Drancis Fake du collège Fauxshore. |
| 84 | Recruit Shirley Stevens from Secret Service. | Transférer Shirley Stevens des Serv. secrets. |
| 85 | Recruit Dora Delight from Mary Times Jr High. | Transférer Dora Delight de Mary Times. |
| 86 | Recruit Hans Randall from Inazuma KFC. | Transférer Hans Randall de l'Inazuma KFT. |
| 87 | Recruit Burt Wolf from Occult Jr High. | Transférer Burt Wolf de l'institut Occulte. |
| 88 | Recruit Charlie Boardfield from Wild Jr High. | Transférer Charlie Boardfield du collège Wild. |
| 89 | Recruit Janus from Gemini. | Transférer Janus de la Tempête des Gémeaux. |
| 90 | Recruit Daisy Fields from Triple C. | Transférer Daisy Fields de la Triple C. |
| 91 | Recruit Orville Newman from Farm Jr High. | Transférer Orville Newman du collège Terria. |
| 92 | Recruit Byron Love from Zeus Jr High. | Transférer Byron Love du collège Zeus. |
| 93 | Recruit Marvin Murdock from Kirkwood. | Transférer Marvin Murdock de Kirkwood. |
| 94 | Recruit ??? from ???. | Transférer ??? de ???. |
| 120 | Complete chapter 2! | Terminez le chapitre 2! |
| 130 | Complete chapter 3! | Terminez le chapitre 3! |
| 140 | Complete chapter 4! | Terminez le chapitre 4! |
| 150 | Complete chapter 5! | Terminez le chapitre 5! |
| 160 | Complete chapter 6! | Terminez le chapitre 6! |
| 170 | Complete chapter 7! | Terminez le chapitre 7! |
| 180 | Complete chapter 8! | Terminez le chapitre 8! |
| 190 | Complete chapter 9! | Terminez le chapitre 9! |
| 200 | ??? | ??? |

### Recrues du réseau

« carte » : case à recruter par la carte du réseau (contre des points d'amitié) ; « recherche » : jalon « X joined », le joueur vient par la recherche du vidéophone (C91). Fiche = n° du bit « a rejoint » (`ram_map.md`). Chapitre = celui de la carte (C25), **hypothèse**.

| Case | Joueur | N° | Fiche | Voie | Coût | Condition | Carte | Lieu | Chapitre | Voisines |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Cory Andish | 714 | 647 | carte | 25 |  | `mr02b07` | Inazuma Station | 1 | 2, 7, 8 |
| 2 | Sean Lavender | 353 | 286 | carte | 35 |  | `mr02b05` | Mark's Street | 1 | 1, 3 |
| 3 | Leon Morcey | 2756 | 1889 | carte | 45 |  | `mr09b01` | Deer Park | 2 | 2, 4 |
| 4 | Moses Pumper | 633 | 566 | carte | 90 |  | `mr09b01` | Deer Park | 2 | 3 |
| 5 | Jim Reed | 503 | 436 | carte | 90 |  | `mr02b09` | Shopping Arcade | 1 | 6 |
| 6 | Jimmy Mach | 301 | 234 | recherche | 80 | avoir affronté : The Nakata Allstars / The Snow Jokes / NNW-Z05 | `mr10b01` | Alpine - School | 3 | 5, 10, 26 |
| 7 | Eugene Conwell | 2517 | 1650 | carte | 90 |  | `mr09b03` | Nara - East | 2 | 0, 1, 15 |
| 9 | Francis Paine | 398 | 331 | carte | 55 |  | `mr02b05` | Mark's Street | 1 | 8, 11, 14 |
| 10 | Hans Randall | 209 | 172 | recherche | 40 | niveau d'équipe ≥ 30 | `mr02b05` | Mark's Street | 1 | 6, 22, 30 |
| 11 | George Barros | 2539 | 1672 | carte | 55 |  | `mr09b03` | Nara - East | 2 | 9, 17 |
| 12 | Ollie Tuckney | 2543 | 1676 | carte | 35 |  | `mr09b03` | Nara - East | 2 | 13, 15 |
| 13 | Peter Malus | 440 | 373 | carte | 35 |  | `mr02b05` | Mark's Street | 1 | 8, 12, 19 |
| 14 | Beau Hammock | 2564 | 1697 | carte | 55 |  | `mr09b03` | Nara - East | 2 | 9, 16 |
| 15 | Farris Stickman | 2650 | 1783 | carte | 25 |  | `mr02b08` | Shopping Area | 1 | 7, 12, 18 |
| 16 | Ryan Ferry | 1009 | 942 | recherche | 40 | avoir affronté : The Scrappers | `mr02b04` | River Bank | 1 | 14, 20 |
| 18 | Burt Wolf | 51 | 46 | recherche | 48 | niveau d'équipe ≥ 40 | `mr09b04` | Nara - West | 2 | 15, 19, 68 |
| 19 | Dreama Bartle | 2827 | 1960 | carte | 55 | Get more Air players. (3) | `mr09b01` | Deer Park | 2 | 13, 18, 20, 72 |
| 20 | Georgio Plumber | 2502 | 1635 | carte | 65 |  | `mr09b03` | Nara - East | 2 | 16, 19, 21 |
| 21 | Horace Coop | 525 | 458 | carte | 65 |  | `mr10b04` | Snowy Street - West | 3 | 20, 70 |
| 22 | Rupert Spiers | 309 | 242 | carte | 90 |  | `mr10b05` | Northern Ridge | 3 | 10, 17, 42 |
| 23 | George Winters | 305 | 238 | carte | 390 | Raise your team level. (60) | `mr16b22` | Forest Maze | après la fin | 24 |
| 24 | Mary Antoine | 2912 | 2045 | carte | 300 | Get more Wood players. (10) | `mr11b05` | Kyoto - West Street | 4 | 23, 25, 27 |
| 25 | Dany Destiny | 2902 | 2035 | carte | 300 |  | `mr14b02` | Downtown Fukuoka | 7 | 24, 47 |
| 26 | August Dyers | 2747 | 1880 | recherche | 50 | avoir affronté : The Red Noses | `mr09b01` | Deer Park | 2 | 6, 31 |
| 27 | Xene | 2151 | 1406 | recherche | 70 | niveau d'équipe ≥ 60 | `mr14b01` | Fauxshore | 7 | 24, 28 |
| 28 | Stu Hoofer | 2581 | 1714 | carte | 170 |  | `mr11b05` | Kyoto - West Street | 4 | 27, 29 |
| 29 | Virgil Amber | 2873 | 2006 | carte | 160 |  | `mr09b01` | Deer Park | 2 | 28, 50 |
| 30 | Paul Rush | 1083 | 1016 | carte | 90 |  | `mr10b01` | Alpine - School | 3 | 10, 36 |
| 31 | Dotty Hickman | 2861 | 1994 | carte | 90 |  | `mr09b03` | Nara - East | 2 | 26, 32 |
| 32 | Mark Smudge | 2535 | 1668 | recherche | 80 | avoir affronté : The Northern Souls / NNW-Z05 | `mr10b01` | Alpine - School | 3 | 31, 33 |
| 33 | Lynne Mandel | 2754 | 1887 | carte | 120 | Get more Wood players. (4) | `mr09b01` | Deer Park | 2 | 32, 35, 54 |
| 34 | Max Hurt | 1053 | 986 | carte | 140 |  | `mr10b05` | Northern Ridge | 3 | 35, 37 |
| 35 | Todd Tempole | 1036 | 969 | carte | 100 |  | `mr10b05` | Northern Ridge | 3 | 33, 34 |
| 36 | Elegance Stuckon | 2642 | 1775 | recherche | 50 | avoir affronté : The Rain Dears | `mr09b01` | Deer Park | 2 | 30, 37, 40 |
| 37 | Penfold Pulper | 530 | 463 | recherche | 100 | avoir affronté : The Bad Habits / Advanced Occult / NNW-Z07 | `mr11b05` | Kyoto - West Street | 4 | 34, 36, 38 |
| 38 | Flora Summars | 2615 | 1748 | carte | 170 | Get more Fire players. (4) | `mr09b03` | Nara - East | 2 | 37, 62 |
| 39 | Percy Stent | 348 | 281 | carte | 110 |  | `mr02b07` | Inazuma Station | 1 | 40 |
| 40 | Innes Caving | 548 | 481 | carte | 90 |  | `mr02b04` | River Bank | 1 | 36, 39 |
| 41 | Ace Server | 354 | 287 | carte | 160 |  | `mr11b02` | Cloister | 4 | 44, 45 |
| 43 | Beau Fort | 601 | 534 | carte | 130 |  | `mr11b05` | Kyoto - West Street | 4 | 42, 44, 94 |
| 44 | Guy Kogan | 2718 | 1851 | carte | 130 |  | `mr09b03` | Nara - East | 2 | 41, 43 |
| 46 | Alfie Fine | 330 | 263 | carte | 210 |  | `mr12b04` | Ehime - East Street | 5 | 45 |
| 47 | Teal Redsky | 2869 | 2002 | carte | 310 |  | `mr09b01` | Deer Park | 2 | 25, 48 |
| 48 | Edward Baron | 2913 | 2046 | carte | 320 | Raise your team level. (45) | `mr11b05` | Kyoto - West Street | 4 | 47, 49 |
| 49 | Jon Izumo | 2836 | 1969 | carte | 340 | Raise your team level. (47) | `mr09b01` | Deer Park | 2 | 48 |
| 50 | Fern Mycota | 2604 | 1737 | carte | 150 |  | `mr10b04` | Snowy Street - West | 3 | 29, 51, 54 |
| 51 | Ralph Vance | 2569 | 1702 | recherche | 160 | avoir affronté : The Hoolig Hens | `mr14b02` | Downtown Fukuoka | 7 | 50, 52, 58 |
| 52 | Esther Egerer | 2574 | 1707 | carte | 230 |  | `mr12b04` | Ehime - East Street | 5 | 51, 56 |
| 53 | Irving Gusher | 2778 | 1911 | carte | 270 | Get more Wood players. (7) | `mr11b02` | Cloister | 4 | 61 |
| 54 | Tailor Wilden | 2892 | 2025 | recherche | 120 | avoir affronté : The Sailor Souls | `mr12b04` | Ehime - East Street | 5 | 33, 50 |
| 55 | Den Hidden | 306 | 239 | carte | 250 |  | `mr02b11` | Entertainment Alley | 1 | 56 |
| 56 | Jay Asher | 2758 | 1891 | carte | 240 |  | `mr11b05` | Kyoto - West Street | 4 | 52, 55, 60 |
| 57 | Braden Bakewell | 1017 | 950 | carte | 170 |  | `mr02b04` | River Bank | 1 | 62 |
| 58 | Orville Newman | 148 | 123 | recherche | 48 | niveau d'équipe ≥ 40 | `mr14b03` | Old Park | 7 | 51, 59, 63 |
| 59 | Skip Docker | 2572 | 1705 | carte | 250 |  | `mr02b04` | River Bank | 1 | 58, 60 |
| 60 | Steve Squander | 2687 | 1820 | recherche | 180 | avoir affronté : The Rip Curlers / The Goal Sharks | `mr15b01` | Mary Times | 8 | 56, 59, 61 |
| 61 | Archy Seago | 2752 | 1885 | carte | 250 |  | `mr10b04` | Snowy Street - West | 3 | 53, 60 |
| 62 | Chloe Glazier | 2559 | 1692 | recherche | 120 | avoir affronté : The Mermaids / Cutesy B | `mr12b04` | Ehime - East Street | 5 | 38, 57, 119 |
| 63 | Pat Lubow | 2812 | 1945 | carte | 220 |  | `mr15b03` | Okinawa | 8 | 58, 64, 122 |
| 64 | Conrad Jacket | 2782 | 1915 | carte | 250 |  | `mr10b05` | Northern Ridge | 3 | 63 |
| 65 | Justin Cush | 2797 | 1930 | carte | 290 | Get more Fire players. (6) | `mr11b05` | Kyoto - West Street | 4 | 67 |
| 66 | Ben Danna | 2750 | 1883 | carte | 250 |  | `mr14b02` | Downtown Fukuoka | 7 | 67, 115 |
| 67 | Dora Delight | 2408 | 1571 | recherche | 40 | niveau d'équipe ≥ 30 | `mr15i02` | G-Mart | 8 | 65, 66, 129 |
| 68 | Ryder Wheeling | 809 | 742 | carte | 45 |  | `mr10b04` | Snowy Street - West | 3 | 18, 73 |
| 69 | Max Bright | 700 | 633 | carte | 150 |  | `mr10b04` | Snowy Street - West | 3 | 70 |
| 70 | Harry Caine | 328 | 261 | recherche | 80 | avoir affronté : The Snow Jokes / NNW-Z05 | `mr10b01` | Alpine - School | 3 | 21, 69, 71 |
| 71 | Bill Mumm | 680 | 613 | carte | 130 |  | `mr11b05` | Kyoto - West Street | 4 | 70, 88 |
| 72 | Chase Spoor | 2538 | 1671 | recherche | 80 | avoir affronté : The Ski Masks / Masked Men A | `mr10b04` | Snowy Street - West | 3 | 19, 74, 77 |
| 73 | Jasmin Trier | 2867 | 2000 | recherche | 100 | avoir affronté : The Kyoto Pokes / Cutesy B | `mr11b02` | Cloister | 4 | 68, 76 |
| 74 | Jess Winkles | 2739 | 1872 | carte | 65 |  | `mr09b03` | Nara - East | 2 | 72, 75 |
| 75 | Ness Lockley | 526 | 459 | carte | 100 |  | `mr02b05` | Mark's Street | 1 | 74 |
| 76 | Farrah Fairway | 2738 | 1871 | carte | 100 |  | `mr11b05` | Kyoto - West Street | 4 | 73, 77 |
| 77 | Dom Edarry | 2757 | 1890 | recherche | 100 | avoir affronté : The Friar Ballers | `mr11b05` | Kyoto - West Street | 4 | 72, 76, 78, 81 |
| 78 | Jay Pan | 930 | 863 | recherche | 140 | avoir affronté : The Deep Sea Divers / Team Inazuma A | `mr13b03` | Naniwa Land Ride | 6 | 77, 79, 82 |
| 79 | Marc O'Lepsy | 946 | 879 | carte | 180 |  | `mr12b04` | Ehime - East Street | 5 | 78, 83 |
| 80 | Sandy Beecher | 797 | 730 | carte | 120 |  | `mr02b04` | River Bank | 1 | 81, 84 |
| 81 | James Hearson | 2683 | 1816 | carte | 110 |  | `mr10b04` | Snowy Street - West | 3 | 77, 80 |
| 82 | Nick Turine | 945 | 878 | carte | 190 |  | `mr02b05` | Mark's Street | 1 | 78 |
| 83 | Elinor Maven | 2844 | 1977 | carte | 220 | Get more Earth players. (5) | `mr09b03` | Nara - East | 2 | 79, 87 |
| 84 | Phil Wingate | 126 | 105 | recherche | 48 | niveau d'équipe ≥ 40 | `mr11b04` | Kyoto - East Street | 4 | 80, 85 |
| 85 | Gabriel Shekinah | 894 | 827 | carte | 170 |  | `mr12b04` | Ehime - East Street | 5 | 84, 86 |
| 86 | Heath Cover | 722 | 655 | carte | 180 |  | `mr13b04` | Osaka | 6 | 85, 87 |
| 87 | Vinny O'Gaines | 387 | 320 | recherche | 160 | avoir affronté : The Penalty Foxes | `mr14b02` | Downtown Fukuoka | 7 | 83, 86, 93, 142 |
| 88 | Ashley Dale | 686 | 619 | carte | 140 |  | `mr11b05` | Kyoto - West Street | 4 | 71, 94 |
| 89 | Chris Country | 2634 | 1767 | carte | 340 |  | `mr12b04` | Ehime - East Street | 5 | 90, 91 |
| 90 | Ken Ironwall | 2301 | 1481 | recherche | 58 | niveau d'équipe ≥ 50 | `mr09b02` | Deer Park - Statue | 2 | 89, 149 |
| 91 | Ted Autumn | 2851 | 1984 | carte | 390 | Raise your team level. (60) | `mr16b28` | Forest Maze | après la fin | 89 |
| 92 | Vince Bull | 567 | 500 | recherche | 180 | avoir affronté : The Mexican Waves | `mr15b01` | Mary Times | 8 | 93, 98 |
| 93 | Janus | 2110 | 1382 | recherche | 70 | niveau d'équipe ≥ 60 | `mr10b01` | Alpine - School | 3 | 87, 92, 161 |
| 94 | Nancy Polearm | 2578 | 1711 | recherche | 120 | avoir affronté : Ehime Zing / Cutesy B / NNW-Z09 | `mr12b04` | Ehime - East Street | 5 | 43, 88, 95 |
| 95 | Percy Verence | 1090 | 1023 | carte | 190 |  | `mr11b02` | Cloister | 4 | 94, 97 |
| 96 | Paddy Prunus | 448 | 381 | carte | 170 |  | `mr12b04` | Ehime - East Street | 5 | 45, 105 |
| 97 | Clark Roach | 610 | 543 | carte | 150 |  | `mr12b04` | Ehime - East Street | 5 | 95 |
| 98 | Thomas Worth | 2588 | 1721 | carte | 240 |  | `mr13b03` | Naniwa Land Ride | 6 | 92, 99 |
| 99 | Vick Pointer | 2571 | 1704 | carte | 250 |  | `mr14b02` | Downtown Fukuoka | 7 | 98, 100 |
| 100 | Arvin Inkwell | 2825 | 1958 | carte | 270 | Raise your team level. (30) | `mr12b03` | Ehime - West Street | 5 | 99 |
| 101 | Sable Tatter | 2625 | 1758 | carte | 340 | Raise your team level. (37) | `mr10b04` | Snowy Street - West | 3 | 102 |
| 102 | Sue Sparrow | 2368 | 1539 | recherche | 48 | niveau d'équipe ≥ 40 | `mr12i02` | G-Mart | 5 | 101, 103 |
| 103 | Sol Crater | 344 | 277 | carte | 180 |  | `mr13b02` | Naniwa Land Plaza | 6 | 102, 104, 109 |
| 105 | Ollie Seeker | 1072 | 1005 | carte | 170 |  | `mr11b05` | Kyoto - West Street | 4 | 96, 104 |
| 107 | Mark Izushy | 2697 | 1830 | carte | 270 |  | `mr16b18` | Road To Lab | 9 | 106 |
| 108 | Chance Cerulean | 2871 | 2004 | carte | 230 | Raise your team level. (24) | `mr09b01` | Deer Park | 2 | 113, 136 |
| 109 | Rick Hatter | 460 | 393 | carte | 210 |  | `mr13b04` | Osaka | 6 | 103, 165 |
| 110 | Mac Robat | 2674 | 1807 | recherche | 120 | avoir affronté : The Quay Players | `mr12b04` | Ehime - East Street | 5 | 104, 114 |
| 111 | Lana Service | 2599 | 1732 | carte | 290 |  | `mr14b02` | Downtown Fukuoka | 7 | 164 |
| 112 | Scamp Shrimplin | 640 | 573 | carte | 260 |  | `mr15b03` | Okinawa | 8 | 106, 163 |
| 113 | Hank O'Buff | 697 | 630 | carte | 160 |  | `mr12b04` | Ehime - East Street | 5 | 108, 127 |
| 114 | Shylock Watson | 451 | 384 | carte | 210 |  | `mr12b04` | Ehime - East Street | 5 | 110, 167 |
| 115 | Coe Dachy | 2582 | 1715 | carte | 290 |  | `mr16b17` | Road To Lab | 9 | 66, 118 |
| 116 | Isabell Mish | 2887 | 2020 | carte | 290 |  | `mr13b03` | Naniwa Land Ride | 6 | 121 |
| 117 | Creed Wrighter | 870 | 803 | carte | 230 |  | `mr13b02` | Naniwa Land Plaza | 6 | 136, 139 |
| 118 | Bobbie Tomey | 2883 | 2016 | carte | 280 |  | `mr10b01` | Alpine - School | 3 | 115 |
| 119 | Reed Harpen | 2560 | 1693 | carte | 180 |  | `mr11b05` | Kyoto - West Street | 4 | 62, 123 |
| 120 | Christian Dear | 321 | 254 | carte | 300 |  | `mr14b02` | Downtown Fukuoka | 7 | 121 |
| 121 | Jasmine Veile | 2733 | 1866 | carte | 290 |  | `mr13b02` | Naniwa Land Plaza | 6 | 116, 120, 126 |
| 122 | Amy Peach | 2872 | 2005 | carte | 230 |  | `mr09b01` | Deer Park | 2 | 63, 124 |
| 123 | Pay Chance | 484 | 417 | carte | 190 |  | `mr02b09` | Shopping Arcade | 1 | 119, 127 |
| 124 | Terry Pinn | 2796 | 1929 | carte | 250 |  | `mr11b05` | Kyoto - West Street | 4 | 122, 125 |
| 125 | Will Stonehead | 783 | 716 | recherche | 200 | avoir affronté : The Hatchet Men | `mr16b07` | Road To Lab | 9 | 124, 126 |
| 126 | Hide King | 2855 | 1988 | carte | 280 |  | `mr14b02` | Downtown Fukuoka | 7 | 121, 125 |
| 127 | Bill Dozer | 835 | 768 | recherche | 40 | avoir affronté : The Playmakers | `mr02b04` | River Bank | 1 | 113, 123 |
| 128 | Hank Cranker | 2592 | 1725 | carte | 230 |  | `mr13b03` | Naniwa Land Ride | 6 | 129, 133 |
| 129 | Tigh Gerwhite | 2793 | 1926 | carte | 260 |  | `mr11b05` | Kyoto - West Street | 4 | 67, 128 |
| 130 | Hellen Hearth | 2443 | 1593 | recherche | 58 | niveau d'équipe ≥ 50 | `mr13b01` | Entrance | 6 | 131, 136 |
| 131 | Marilyn Henshaw | 2741 | 1874 | carte | 220 |  | `mr15b01` | Mary Times | 8 | 130, 133 |
| 132 | Cam Broadsheet | 734 | 667 | carte | 260 |  | `mr13b04` | Osaka | 6 | 138 |
| 133 | Dave Lung | 2868 | 2001 | carte | 230 |  | `mr12b04` | Ehime - East Street | 5 | 128, 131 |
| 134 | Becca Pilgreen | 2700 | 1833 | carte | 250 |  | `mr14b02` | Downtown Fukuoka | 7 | 137 |
| 135 | Verne Spring | 2897 | 2030 | carte | 390 | Raise your team level. (60) | `mr16b32` | Forest Maze | après la fin | 183 |
| 136 | Jesse Spiller | 2584 | 1717 | recherche | 180 | avoir affronté : The Rip Curlers / The Goal Sharks | `mr15b01` | Mary Times | 8 | 108, 117, 130, 137 |
| 137 | Sabrina Carow | 2925 | 2058 | carte | 240 |  | `mr09b01` | Deer Park | 2 | 134, 136, 138 |
| 138 | Serena Besse | 2847 | 1980 | carte | 240 |  | `mr15b03` | Okinawa | 8 | 132, 137 |
| 139 | Shirley Stevens | 2304 | 1484 | recherche | 48 | niveau d'équipe ≥ 40 | `mr09b01` | Deer Park | 2 | 117, 182 |
| 140 | Thomas Ediston | 1001 | 934 | carte | 250 |  | `mr13b05` | Shopping Area | 6 | 141 |
| 141 | Glenn Broth | 2730 | 1863 | carte | 240 |  | `mr12b04` | Ehime - East Street | 5 | 140, 157 |
| 142 | Fred Ferrell | 675 | 608 | carte | 230 |  | `mr13b02` | Naniwa Land Plaza | 6 | 87, 143 |
| 143 | Richard Trogg | 2799 | 1932 | carte | 240 | Get more Air players. (6) | `mr11b05` | Kyoto - West Street | 4 | 142, 149 |
| 144 | Clef Bassett | 2565 | 1698 | recherche | 120 | avoir affronté : Ehime Zing / NNW-Z09 | `mr12b04` | Ehime - East Street | 5 | 145, 146 |
| 145 | Sandra Mudd | 2631 | 1764 | carte | 250 |  | `mr14b02` | Downtown Fukuoka | 7 | 144, 148 |
| 146 | Rory Boomer | 315 | 248 | carte | 260 | Raise your team level. (33) | `mr14b02` | Downtown Fukuoka | 7 | 144, 156 |
| 147 | Cerise Crane | 2794 | 1927 | carte | 270 | Get more Earth players. (7) | `mr11b05` | Kyoto - West Street | 4 | 152 |
| 148 | Curtis Rebell | 2725 | 1858 | recherche | 160 | avoir affronté : The Hoolig Hens | `mr14b02` | Downtown Fukuoka | 7 | 145, 149 |
| 149 | Shaun Staid | 977 | 910 | carte | 240 |  | `mr12b03` | Ehime - West Street | 5 | 90, 143, 148 |
| 150 | Tyke Wando | 2350 | 1524 | recherche | 58 | niveau d'équipe ≥ 50 | `mr11b02` | Cloister | 4 | 151, 153 |
| 151 | Ant Hophila | 592 | 525 | carte | 230 |  | `mr12b04` | Ehime - East Street | 5 | 150, 155, 161 |
| 152 | Haden Safe | 2838 | 1971 | carte | 250 |  | `mr12b03` | Ehime - West Street | 5 | 147, 153 |
| 153 | Lisle Plotter | 2839 | 1972 | carte | 250 |  | `mr15b01` | Mary Times | 8 | 150, 152 |
| 154 | Skip Vinall | 2545 | 1678 | carte | 270 | Get more Air players. (8) | `mr13b03` | Naniwa Land Ride | 6 | 157, 158 |
| 155 | Drancis Fake | 2382 | 1549 | recherche | 48 | niveau d'équipe ≥ 40 | `mr14b03` | Old Park | 7 | 151, 162 |
| 156 | Billy Nomates | 327 | 260 | carte | 250 |  | `mr02b05` | Mark's Street | 1 | 146, 157 |
| 157 | Claire Hostess | 2815 | 1948 | carte | 250 |  | `mr15b03` | Okinawa | 8 | 141, 154, 156 |
| 158 | Jonny Strutt | 802 | 735 | recherche | 40 | avoir affronté : The Sweepers | `mr02b04` | River Bank | 1 | 154, 160 |
| 159 | Chops Denton | 1087 | 1020 | carte | 360 | Raise your team level. (45) | `mr13b03` | Naniwa Land Ride | 6 | 160 |
| 160 | Kurt Sermons | 2722 | 1855 | carte | 290 | Raise your team level. (35) | `mr14b02` | Downtown Fukuoka | 7 | 158, 159 |
| 161 | Sam O'Reilly | 589 | 522 | carte | 230 |  | `mr13b02` | Naniwa Land Plaza | 6 | 93, 151 |
| 162 | Charlie Krelborn | 983 | 916 | carte | 270 |  | `mr13b05` | Shopping Area | 6 | 155, 178 |
| 163 | Harpo Kendrick | 2890 | 2023 | carte | 250 |  | `mr14b01` | Fauxshore | 7 | 112, 164, 168 |
| 165 | Oscar Petty | 553 | 486 | carte | 190 |  | `mr13b02` | Naniwa Land Plaza | 6 | 109, 166 |
| 167 | Nick Swagg | 576 | 509 | carte | 270 | Raise your team level. (35) | `mr13b02` | Naniwa Land Plaza | 6 | 114, 171 |
| 169 | Tim Opener | 2854 | 1987 | carte | 250 |  | `mr14b02` | Downtown Fukuoka | 7 | 168, 170 |
| 170 | Fox Copier | 648 | 581 | carte | 270 |  | `mr15b03` | Okinawa | 8 | 169 |
| 171 | Rod Sweeper | 2550 | 1683 | recherche | 200 | avoir affronté : The Firs Eleven / NNW-Z18 | `mr16b17` | Road To Lab | 9 | 167, 177, 189 |
| 172 | Harry Keenan | 2672 | 1805 | carte | 220 |  | `mr14b01` | Fauxshore | 7 | 168, 173 |
| 173 | Vince Tinct | 2698 | 1831 | carte | 240 |  | `mr14b01` | Fauxshore | 7 | 172, 174 |
| 174 | Harriet Reaching | 2608 | 1741 | carte | 210 |  | `mr14b01` | Fauxshore | 7 | 173, 175 |
| 175 | Lyle O'Day | 820 | 753 | carte | 190 |  | `mr13b04` | Osaka | 6 | 166, 174 |
| 176 | Alan Sumner | 2765 | 1898 | carte | 390 | Raise your team level. (60) | `mr16b24` | Forest Maze | après la fin | 181 |
| 177 | Andy Sided | 841 | 774 | carte | 250 |  | `mr13b04` | Osaka | 6 | 171, 196 |
| 178 | Bob Beelzy | 2926 | 2059 | carte | 290 | Raise your team level. (30) | `mr09b01` | Deer Park | 2 | 162, 180 |
| 179 | Horace Shlock | 2744 | 1877 | carte | 270 |  | `mr10b04` | Snowy Street - West | 3 | 181, 199 |
| 180 | Sofia Brashier | 2771 | 1904 | carte | 290 | Get more Earth players. (9) | `mr12b04` | Ehime - East Street | 5 | 178, 181 |
| 181 | Mark Sudor | 310 | 243 | recherche | 200 | avoir affronté : The Hatchet Men | `mr16b06` | Road To Lab | 9 | 176, 179, 180 |
| 182 | Bruce Barkley | 2662 | 1795 | carte | 310 | Get more Fire players. (8) | `mr12b04` | Ehime - East Street | 5 | 139, 183 |
| 183 | Finn Geld | 2916 | 2049 | carte | 330 | Raise your team level. (40) | `mr12b04` | Ehime - East Street | 5 | 135, 182, 191 |
| 184 | Roman Blac | 2637 | 1770 | carte | 250 |  | `mr15b01` | Mary Times | 8 | 185, 187, 190 |
| 185 | Daisy Fields | 2441 | 1591 | recherche | 58 | niveau d'équipe ≥ 50 | `mr13b05` | Shopping Area | 6 | 184, 186, 188 |
| 186 | Wilma Morgan | 2813 | 1946 | carte | 260 |  | `mr15b01` | Mary Times | 8 | 185 |
| 187 | Carys Chaparon | 2814 | 1947 | carte | 270 |  | `mr15b03` | Okinawa | 8 | 184, 189 |
| 188 | Olivia Twist | 2676 | 1809 | carte | 290 |  | `mr16b18` | Road To Lab | 9 | 185 |
| 189 | Charlie Boardfield | 61 | 52 | recherche | 48 | niveau d'équipe ≥ 40 | `mr09b03` | Nara - East | 2 | 171, 187, 190, 192 |
| 190 | Odessa Ryder | 2646 | 1779 | carte | 250 |  | `mr15b01` | Mary Times | 8 | 184, 189, 194 |
| 191 | Trixy Wonder | 2766 | 1899 | carte | 320 |  | `mr10b01` | Alpine - School | 3 | 183, 195 |
| 192 | Byron Love | 190 | 157 | recherche | 70 | niveau d'équipe ≥ 60 | `mr02b02` | Tower | 3 | 189, 193, 196 |
| 193 | Ann Taisie | 2602 | 1735 | carte | 290 |  | `mr09b03` | Nara - East | 2 | 192 |
| 194 | Owen Greenfield | 982 | 915 | carte | 250 |  | `mr13b05` | Shopping Area | 6 | 190, 201 |
| 195 | Tom Skipper | 2929 | 2062 | carte | 350 | Raise your team level. (50) | `mr15b01` | Mary Times | 8 | 191 |
| 196 | Truman Verdy | 2870 | 2003 | carte | 250 | Raise your team level. (29) | `mr09b01` | Deer Park | 2 | 177, 192, 200 |
| 197 | Florian Fauna | 2547 | 1680 | carte | 270 |  | `mr14b01` | Fauxshore | 7 | 200 |
| 198 | Sim Cebus | 2893 | 2026 | carte | 350 | Raise your team level. (50) | `mr15b01` | Mary Times | 8 | 202 |
| 199 | Shona Shopbell | 2678 | 1811 | carte | 280 |  | `mr02b08` | Shopping Area | 1 | 179 |
| 200 | Betty Backer | 2587 | 1720 | carte | 260 |  | `mr14b01` | Fauxshore | 7 | 196, 197, 201 |
| 201 | Marvin Murdock | 169 | 140 | recherche | 58 | niveau d'équipe ≥ 50 | `mr09b01` | Deer Park | 2 | 194, 200, 202 |
| 202 | Verity Soliz | 2595 | 1728 | carte | 270 |  | `mr13b03` | Naniwa Land Ride | 6 | 198, 201 |

## Objets dans les scripts d'événements

Commandes `0x404B` (donne), `0x409D` (compte), `0x40A5` (retire), directement ou par une fonction locale (C9). Sans les maillots, gants et formations redonnés à chaque début de chapitre (`21CC0000`) et par les scripts de débogage (`2901xxxx`). Chapitre = celui d'une scène `22CCxxxx`.

| Script | Chapitre | Action | Objet | Nom |
|---|---|---|---|---|
| 22011380 | 1 | donne | 314 | Moonsault |
| 22011390 | 1 | donne | 314 | Moonsault |
| 22020300 | 2 | donne | 88 | Deer crackers |
| 22040400 | 4 | donne | 743 | Megaton Head |
| 22041000 | 4 | donne | 92 | Cloister Strip |
| 22050400 | 5 | donne | 93 | Memory boots |
| 22050500 | 5 | retire | 93 | Memory boots |
| 22050500 | 5 | donne | 95 | Mystery pendant |
| 22051200 | 5 | retire | 95 | Mystery pendant |
| 22070500 | 7 | donne | 94 | Secret Scrapbook |
| 22081300 | 8 | donne | 265 | Promise pendant |
| 22092000 | 9 | compte | 62 | Level 1 card key |
| 22092100 | 9 | compte | 63 | Level 2 card key |
| 22092200 | 9 | compte | 64 | Level 3 card key |
| 22092250 | 9 | compte | 65 | Level 4 card key |
| 25021700 |  | compte | 77 | Secret warehouse key |
| 25031101 |  | donne | 351 | Inazuma Drop |
| 25041720 |  | compte | 77 | Secret warehouse key |
| 25041730 |  | compte | 91 | Shadow lizard |
| 25042140 |  | compte | 91 | Shadow lizard |
| 25130476 |  | compte | 96 | Old pin badge |
| 25130476 |  | donne | 322 | Baby Dragon |
| 25130476 |  | donne | 913 | Study |
| 25130476 |  | donne | 914 | Slack Off |
| 25130476 |  | donne | 905 | Offence Plus |
| 25130476 |  | donne | 915 | Critical! |
| 25130476 |  | donne | 904 | Defence Plus |
| 25130476 |  | donne | 912 | Power Element |
| 25130476 |  | donne | 903 | Shoot Plus |
| 25130476 |  | donne | 910 | Economy! |
| 25130476 |  | donne | 917 | Lucky! |
| 25130476 |  | donne | 911 | Big Moves! |
| 25140013 |  | donne | 91 | Shadow lizard |
| 90000001 |  | donne | 450 | F-Basic |
| 90000001 |  | donne | 463 | F-Butterfly |
| 90000001 |  | donne | 468 | F-Midfield Block |

## Chapitres

Source : `DEBUG_SCRIPT_LIST.txt` (scènes) et `EVENTINFO.TXT` (début = `21CC0000`).

| Chapitre | Script de début | Scènes |
|---|---|---|
| 1 | eve21010000 | 33 |
| 2 | eve21020000 | 21 |
| 3 | eve21030000 | 20 |
| 4 | eve21040000 | 16 |
| 5 | eve21050000 | 17 |
| 6 | eve21060000 | 37 |
| 7 | eve21070000 | 13 |
| 8 | eve21080000 | 17 |
| 9 | eve21090000 | 24 |
| 10 | eve21100000 | 19 |
| 11 | eve21110000 | 31 |

## Techniques

Source : `command.dat` / `command.STR`. 331 noms.

| N° | Nom (EN) | Nom (FR) |
|---|---|---|
| 1 | Feint | Feinte |
| 2 | Charge | Dribble |
| 3 | Dodge | Esquive |
| 10 | Tackle | Contact |
| 11 | Sliding tackle | Tacle |
| 12 | Block | Blocage |
| 20 | Shoot | Tir |
| 21 | Chip shot | Lob |
| 22 | Volley | Volée |
| 23 | Header | Tête |
| 30 | Catch | Arrêt |
| 31 | Punch | Coup de poing |
| 51 | Keeper Plus | Gardien + |
| 52 | Speed Plus | Vitesse + |
| 53 | Shoot Plus | Tir + |
| 54 | Defence Plus | Défense + |
| 55 | Offence Plus | Attaque + |
| 56 | Recovery | Rétablissement |
| 57 | Trickery! | Simulation |
| 58 | Charm Up! | Séductrice |
| 59 | Cool Up! | Séducteur |
| 60 | Economy! | Economies |
| 61 | Big Moves! | Super techniques |
| 62 | Power Element | Super éléments |
| 63 | Study | Travailleur |
| 64 | Slack Off | Fainéant |
| 65 | Critical! | Critique |
| 66 | No Element | Sans élément |
| 67 | Lucky! | Super chance |
| 68 | Jinx | Super poisse |
| 69 | Speed Force | Vitesse pour tous |
| 70 | Shot Force | Tir pour tous |
| 71 | Defence Force | Défense pour tous |
| 72 | Offence Force | Attaque pour tous |
| 73 | Never Give Up | Rage de vaincre |
| 74 | Move It! | En avant! |
| 75 | Everyone Move It! | Tous en avant! |
| 101 | Clone Faker | Détriplement |
| 102 | Flurry Dash | Dribble rafale |
| 103 | Whirlwind Twister | Tourbillon |
| 104 | Illusion Ball | Ballon illusoire |
| 105 | Dash Accelerator | Accélération |
| 106 | Rolling Hell | Roue combinée |
| 107 | Heat Tackle | Charge enflammée |
| 108 | Zigzag Spark | Electrocution |
| 109 | Rodeo Clown | Clown acrobate |
| 110 | Black Magic | Malédiction |
| 111 | Super Armadillo | Tatou géant |
| 112 | Poison Fog | Nuage de poison |
| 113 | Attack Scan | Scanner attaque |
| 114 | Bewildered | Confusion |
| 115 | Boost Glider | Tête chercheuse |
| 116 | Afterimage | Holo-dribble |
| 117 | Mole Fake | Feinte de la taupe |
| 118 | Whirlwind Cut | Esprit du vent |
| 119 | Monkey Turn | Pirouette du singe |
| 120 | The Wall | Le mur |
| 122 | Killer Slide | Tacle de la mort |
| 123 | Coil Turn | Spirale de défense |
| 124 | Earthquake | Séisme |
| 125 | Quick Draw | Subtilisation |
| 126 | Spider Web | Toile d'araignée |
| 127 | Cyclone | Cyclone |
| 128 | Fake Ball | Balle factice |
| 129 | Shadow Stitch | Ombre furtive |
| 130 | Sumo Stomp | Sumo-secousse |
| 131 | Horn Train | Taureau furieux |
| 132 | Hurricane Arrows | Flèche ouragan |
| 133 | Spinning Cut | Scie circulaire |
| 134 | Defence Scan | Scanner défense |
| 135 | Ghost Pull | Spectre vengeur |
| 136 | Doppelganger | Sosie |
| 137 | Bamboo Pattern | Danse du bambou |
| 138 | Harvest | Fauchage |
| 139 | Divine Stamp | Pied céleste |
| 140 | Inazuma Drop | Tramp. du tonnerre |
| 141 | Dragon Crash | Choc du dragon |
| 142 | Twin Boost | Tir puissance 2 |
| 143 | Fire Tornado | Tornade de feu |
| 144 | Wrath Shot | Tir fatal |
| 145 | Inazuma-1 | Foudre |
| 146 | Grenade Shot | Tir grenade |
| 147 | Death Zone | Triangle de la mort |
| 148 | Phantom Shot | Tir fantôme |
| 149 | Hawk Shot | Tir du faucon |
| 150 | Meteor Attack | Tir météore |
| 151 | Snake Shot | Souffle du serpent |
| 152 | Spinning Shot | Tir hélicoptère |
| 153 | Comet Shot | Tir comète |
| 154 | Rolling Kick | Frappe rotative |
| 155 | Clone Shot | Tir puissance 3 |
| 156 | Dynamite Shot | Tir dynamite |
| 157 | Patriot Shot | Tir de barrage |
| 158 | Spiral Shot | Tir en spirale |
| 159 | Freeze Shot | Tir glacial |
| 161 | Tornado Catch | Arrêt tourbillon |
| 162 | God Hand | Main céleste |
| 163 | Power Shield | Bouclier d'énergie |
| 164 | Fireball Knuckle | Poing ardent |
| 165 | Shot Pocket | Protecto-bulle |
| 166 | Warp Space | Distorsion |
| 167 | Counter Strike | Contre-attaque |
| 168 | Sliding Goal | Cible mouvante |
| 169 | Triple Defence | Triple défense |
| 170 | Pressure Punch | Sentinelle |
| 171 | Toughness Block | Blocage de force |
| 172 | Full Power Shield | Bouclier énerg. tot. |
| 173 | Wood Chopper | Hache du bûcheron |
| 174 | Whirlwind | Tornades |
| 175 | Rocket Kobushi | Blocage fusée |
| 176 | Wild Claw | Griffes bestiales |
| 177 | Gigant Wall | Muraille géante |
| 178 | Mistral | Bourrasque |
| 179 | Killer Blade | Lame gardienne |
| 180 | Tsunami Wall | Muraille tsunami |
| 181 | Blazing Knuckle | Poing explosif |
| 182 | Majin The Hand | Main magique |
| 183 | Infinite Wall | Muraille infinie |
| 186 | マジン・ザ・ハンド | マジン・ザ・ハンド |
| 187 | ゴッドハンド | ゴッドハンド |
| 190 | Cross Drive | Shoot en croix |
| 191 | Teleport Shot | Portique mystère |
| 192 | Psycho Shot | Tir psychique |
| 193 | Condor Dive | Attaque du condor |
| 194 | Run Ball Run | Super rotation |
| 195 | Triangle Z | Triangle Z |
| 196 | Utter Gutsiness Bat | Batte toute-puiss. |
| 197 | Reflect Buster | Tir ricochets |
| 198 | Kung Fu Header | Tête kung-fu |
| 199 | Shine Drive | Tir aveuglant |
| 200 | Divine Arrows | Flèche céleste |
| 201 | Back Tornado | Tornade inversée |
| 202 | Tarzan Kick | Saut de Tarzan |
| 203 | God Knows | Savoir suprême |
| 204 | Dragon Tornado | Tornade du dragon |
| 205 | Dirt Ball | Balle de terre |
| 206 | Fire Rooster | Oiseau de feu |
| 207 | Inazuma Break | Eclair pulvérisant |
| 208 | The Galaxy | Tir galactique |
| 209 | Emperor Penguin No. 2 | Manchot emp. n°2 |
| 210 | Heaven's Time | Instant céleste |
| 211 | Breakthrough | Passage en force |
| 212 | Dash Storm | Attaque tempête |
| 213 | Moonsault | Salto lunaire |
| 214 | Magic | Disparition |
| 215 | The Phoenix | Phénix |
| 216 | Baby Dragon | Tir du dragon noir |
| 217 | Dark Tornado | Tornade noire |
| 218 | Inazuma Drop | Tramp. tonnerre |
| 219 | Inazuma Break | Eclair pulvérisant |
| 230 | Mega Quake | Méga séisme |
| 231 | Blade Attack | Lame sismique |
| 232 | About Face | Contournement |
| 242 | Clear | Dégagement |
| 245 | Open goal shot | Tir dans but vide |
| 246 | Penalty shot | Tir penalty |
| 249 | Penalty catch | Arrêt penalty |
| 250 | Penalty punch | Poing penalty |
| 261 | Eternal Blizzard | Blizzard éternel |
| 262 | Fireball Storm | Tempête de feu |
| 263 | Tsunami Boost | Tir tsunami |
| 264 | Death Zone 2 | Triangle de la mort 2 |
| 265 | The Earth | La terre |
| 266 | Rainbow Arc | Tir arc-en-ciel |
| 267 | Astro Break | Tir astral |
| 268 | Acrobat Bomber | Artilleur acrobatique |
| 269 | Kung Fu Fighting | Attaque kung-fu |
| 270 | Double Grenade | Double grenade |
| 271 | Gyro Head | Tête giratoire |
| 272 | Revolution V | Révolution V |
| 273 | Heel Kick | Pied en marteau |
| 274 | Dragon Cannon | Canon du dragon |
| 275 | Dual Strike | Attaque en duo |
| 276 | Legendary Wolf | Loup légendaire |
| 277 | Emperor Penguin No.1 | Manchot emp. n°1 |
| 278 | Bed Of Roses | Tir de la rose |
| 279 | Utter Gutsiness Club | Club tout-puissant |
| 280 | Double Wrath Shot | Double tir fatal |
| 281 | Land Dragon | Eveil du dragon |
| 282 | Tri-Pegasus | Tri-Pégase |
| 283 | Inazuma-1 Drop | Sup. tr. tonnerre |
| 284 | Ganymede Ray | Rayon Ganymède |
| 285 | Leaping Thunder | Eclair bondissant |
| 286 | Eagle Buster | Attaque de l'aigle |
| 287 | Butterfly Trance | Danse des papillons |
| 288 | Cosmic Blast | Frappe cosmique |
| 289 | Gaia Break | Frappe de Gaïa |
| 290 | Spectacle Crash | Brise-lunettes |
| 291 | Twin Boost F | Tornade puissance 2 |
| 292 | Double Tornado | Tornade double |
| 293 | Security Shot | Tir de sécurité |
| 294 | Supernova | Supernova |
| 295 | Space Penguin | Manchot spatial |
| 296 | Wyvern Crash | Choc de la vouivre |
| 297 | Wyvern Blizzard | Blizzard de la vouivre |
| 298 | Cross Fire | Feu glacé |
| 299 | Dark Phoenix | Phénix noir |
| 300 | Triple Boost | Triple tir |
| 301 | Neo Galaxy | Nouvelle galaxie |
| 302 | Assault Shot | Frappe d'assaut |
| 303 | God Break | Tir solaire |
| 304 | Megaton Head | Tête explosive |
| 305 | Steeple Shot | Tour de la comète |
| 306 | Meteor Blade | Météore géant |
| 307 | Gungnir | Gungnir |
| 308 | Atomic Flare | Eruption solaire |
| 309 | Northern Impact | Impact nordique |
| 310 | Fire Blizzard | Blizzard enflammé |
| 311 | Cross Fire | Feu glacé |
| 312 | Fire Blizzard | Blizzard enflammé |
| 313 | Meteor Blade | Météore géant |
| 321 | Deceptor Dribble | Dribble spectral |
| 322 | Invisible Fake | Camouflage |
| 323 | Gale Dash | Course tempête |
| 324 | Three-Legged Rush | Trépied turbo |
| 325 | Aurora Dribble | Dribble boréal |
| 326 | Double Touch | Une-deux solitaire |
| 327 | Dual Pass | Passe en duo |
| 328 | Bubble Gum | Chewing-gum |
| 329 | Prima Donna | Prima donna |
| 330 | Armadillo Circus | Tatou de cirque |
| 331 | Breakthrough 2 | Passage en force 2 |
| 332 | Triple Dash | Course triple |
| 333 | Lightning Sprint | Sprint éclair |
| 334 | Aikido | Danse charmante |
| 335 | Mole Shuffle | Taupe factice |
| 336 | Dark Whirlwind | Tourbillon de poison |
| 337 | Warp Drive | Tunnel alternatif |
| 338 | Meteor Shower | Pluie de météores |
| 339 | Southern Cross | Croix du Sud |
| 340 | Ribbon Shower | Danse du ruban |
| 341 | Big Fan | Coup d'éventail |
| 342 | Flame Veil | Voile de feu |
| 343 | Water Veil | Voile d'eau |
| 361 | Shooting Star | Etoile filante |
| 362 | Land Of Ice | Patinoire |
| 363 | Clone Defence | Tacle puissance 3 |
| 364 | Circus Block | Tacle périlleux |
| 365 | Heavy Mettle | Ballon de plomb |
| 366 | The Tower | La tour |
| 367 | Photon Crash | Flash photonique |
| 368 | Gravitation | Gravité |
| 369 | Dual Storm | Flammes en duo |
| 370 | Supreme Spin | Toupie géante |
| 371 | Fake Bomber | Feinte de la bombe |
| 372 | Volcano Cut | Volcan circulaire |
| 373 | Super Sumo Stomp | Sumo-écrasement |
| 374 | Planet Shield | Lancer de planète |
| 375 | Sigma Zone | Zone sigma |
| 376 | Double Cyclone | Double cyclone |
| 377 | No Escape | Sans issue |
| 378 | Flame Dance | Danse ardente |
| 379 | Asteroid Belt | Astéroïdes |
| 380 | Body Shield | File indienne |
| 381 | Perimeter Zone | Zone analytique |
| 382 | Mega Wall | Méga mur |
| 383 | Road Roller | Tacle compacteur |
| 384 | Sleeping Dust | Parfum enivrant |
| 385 | Ignite Steal | Tacle incendiaire |
| 386 | Whale Guard | Baleine furieuse |
| 387 | Whirlwind Force | Tourbillon vivant |
| 388 | Mad Express | Train fou |
| 389 | Frozen Steal | Tacle glacial |
| 390 | Stone Wall | Mur de roches |
| 391 | Perfect Tower | Tour parfaite |
| 401 | Mugen The Hand | Mains de l'infini |
| 402 | Utter Gutsiness Catch | Arrêt tout-puissant |
| 403 | Fireball Head | Tête ardente |
| 404 | Aurora Curtain | Rideau boréal |
| 405 | Table-Turner | Excavation |
| 406 | Flame Breath | Cracheur de feu |
| 407 | Beast Fang | Morsure sauvage |
| 408 | Drill Smasher | Perceuse |
| 409 | Clone Block | Arrêt puissance 3 |
| 411 | Claw Slash | Ongles acérés |
| 412 | Dual Smash | Double pression |
| 413 | Double Rocket | Double fusée |
| 414 | Flower Power | Trombe de pétales |
| 415 | Swan Dive | Saut de l'ange |
| 416 | Triple God Hand | Triple main céleste |
| 417 | Black Hole | Trou noir |
| 418 | Safety First | Arrêt de sécurité |
| 419 | Wormhole | Trou de ver |
| 420 | Temporal Wall | Mur temporel |
| 421 | Procyon Net | Filet stellaire |
| 422 | Fist of Justice | Poing de la justice |
| 423 | Burnout | Carbonisation |
| 424 | Ice Block | Bloc de glace |
| 450 | The Wall | Le mur |
| 451 | Horn Train | Taureau furieux |
| 452 | Spinning Cut | Scie circulaire |
| 453 | Fire Tornado | Tornade de feu |
| 454 | Utter Gutsiness Bat | Batte toute-puiss. |
| 455 | Shooting Star | Etoile filante |
| 456 | Divine Stamp | Pied céleste |
| 457 | Heavy Mettle | Ballon de plomb |
| 458 | The Tower | La tour |
| 459 | Gravitation | Gravité |
| 460 | Supreme Spin | Toupie géante |
| 461 | Volcano Cut | Volcan circulaire |
| 462 | Super Sumo Stomp | Sumo-écrasement |
| 463 | Asteroid Belt | Astéroïdes |
| 465 | Mega Wall | Méga mur |
| 466 | Road Roller | Tacle compacteur |
| 467 | Whirlwind Force | Tourbillon vivant |
| 468 | Stone Wall | Mur de roches |
| 469 | Inazuma Drop | Tramp. du tonnerre |
| 470 | Wrath Shot | Tir fatal |
| 471 | Inazuma-1 | Foudre |
| 472 | Hawk Shot | Tir du faucon |
| 473 | Rolling Kick | Frappe rotative |
| 474 | Condor Dive | Attaque du condor |
| 475 | Back Tornado | Tornade inversée |
| 476 | Tarzan Kick | Saut de Tarzan |
| 477 | Dark Tornado | Tornade noire |
| 478 | Meteor Blade | Météore géant |
| 479 | Kung Fu Fighting | Attaque kung-fu |
| 480 | Double Grenade | Double grenade |
| 481 | Gyro Head | Tête giratoire |
| 482 | Dragon Cannon | Canon du dragon |
| 483 | Double Wrath Shot | Double tir fatal |
| 484 | Butterfly Trance | Danse des papillons |
| 485 | Double Tornado | Tornade double |
| 486 | Atomic Flare | Eruption solaire |
| 487 | Megaton Head | Tête explosive |
| 488 | Meteor Blade | Météore géant |
| 498 | クリア | クリア |
| 501 | 無人ゴールシュート | 無人ゴールシュート |
| 502 | ＰＫシュート | ＰＫシュート |
| 505 | ＰＫキャッチ | ＰＫキャッチ |
| 506 | ＰＫパンチング | ＰＫパンチング |

## Différences entre Firestorm et Blizzard

Comparaison de Firestorm anglais et Blizzard anglais (C2, C11). 1309 / 1309 fichiers ; 43 diffèrent :

- `data_iz/INAZUMA.INI`
- `data_iz/ROM_TIME.TXT`
- `data_iz/movie/en/aNyN.mods` (3 fichiers)
- `data_iz/movie/en/opN.mods`
- `data_iz/picNd/ending/en/eddN.pac_` (36 fichiers)
- `data_iz/picNd/ending/en/eduN.pac_`

Fichiers propres à chaque version (présents dans les deux ROM, choisis par `IZ_TYPE`) :

| Données | F / B | Détail (Firestorm / Blizzard) |
|---|---|---|
| BinderData | 11 octets diffèrent | textes : Prominence (F) / Diamond Dust (B) |
| PracticeData | 2 octets diffèrent | u16 (position : F / B) : 0x492 : 351 / 364, 0x5c4 : 73 / 74 |
| rpgencount | 29 octets diffèrent | 28 équipes de rencontre changent : The Minnows / The Minnows; The Onion Bags / The Comeback Kids; The Local Derbies / The Corner Flags; The Does and Don'ts / The Hart Breakers; The Does and Don'ts / The Hart Breakers; The Frost Biters / The Arctic Foxes; The All Whites / The Winter Wonders; The Holey Robes / The Sandal Vandals; The Cruisers / The Jolly Dodgers; The China Plates / The Half Inches; The Rosie Lees / The Skyrockets; The Heavy Reins / The Heavy Reins; The Beach Bombers / The Beach Bombers; Shack Tactics / The Sure Lines; The Whirlpools / The Sandballers; The Sunset Shooters / The Goal Crabbers; The Shin Barkers / The Lichen Its; The Square Roots / The Evergreens; The Feint Harted / The Fawn Boxes; The Brown Breads / The Bakers Eleven; The Hoofers / The Hoofers; The Pinalists / The Football Nuts; The Feint Harted / The Fawn Boxes; The Goalden Hinds / The Hart and Souls; The Brown Breads / The Bakers Eleven; The Non-Prophets / The Zenzitive Zouls; The Hoofers / The Hoofers; The Pinalists / The Football Nuts |
| PracticeGame0 | identiques |  |
| PracticeGame1 | identiques |  |
| PracticeGame2 | identiques |  |
| PracticeGame3 | 33 octets diffèrent | u16 (position : F / B) : 0xe2 : 501 / 514, 0xec : 19075 / 32131, 0xee : 28035 / 21635, 0xf0 : 37763 / 26499, 0x114 : 351 / 364, 0x3b0 : 7 / 8, 0x3b2 : 2470 / 2471, 0x3b4 : 32393 / 35725, 0x3b6 : 45203 / 35465, 0x3b8 : 16513 / 39822, 0x3ba : 19075 / 16513, 0x3bc : 28035 / 24208, 0x3be : 37763 / 27792, 0x5aa : 47 / 48, 0x5ac : 30339 / 24451, 0x5ae : 36227 / 17283, 0x5b0 : 32387 / 33923, 0x5b2 : 27779 / 33411, 0x5b6 : 22659 / 26755, 0x5b8 : 0 / 24451, 0x5ba : 0 / 22659, 0x5bc : 0 / 26499, 0x5dc : 73 / 74 |
| PracticeGame4 | identiques |  |

Code : les 2 premiers Ko de l'ARM9 (zone sécurisée de la cartouche, chiffrée avec le code du jeu) diffèrent forcément ; après elle, ARM9 décompressé : 10 plages différentes (`0x020055a8` 1 o., `0x02005658` 2 o., `0x020065b4` 1 o., `0x02008440` 1 o., `0x0200f428` 1 o., `0x0201241c` 1 o., `0x02015320` 1 o., `0x0201550c` 1 o., `0x02015570` 1 o., `0x02015860` 1 o.).
Overlay 14 (`0x020fc820`) : 4 plages (`0x0210fb68` 2 o., `0x0210fc1c` 1 o., `0x0210fca8` 1 o., `0x0210fd58` 1 o.).

