"""Écrit worlds/inazuma_eleven_2/location_data.py (données du world) à partir des ROM anglaises.

    research/.venv/bin/python research/scripts/build_world_data.py

Coffres (n°, carte, contenu dans chaque version) et noms officiels anglais des objets et des cartes. Le chapitre d'un
coffre est le plus tardif des deux estimations de research/decisions.md (graphe des cartes C25, mentions des scènes
C17), comme le demande D17 tant que rien n'est vérifié en jeu : un coffre n'est jamais dans la logique trop tôt.
"""
from __future__ import annotations

from collections import Counter

from extract_rom_data import ITEM_SIZE, POINT_NAMES, REPO, Rom, graph_chapters, load, read_chests
from minimap import chest_positions

OUT = REPO / "worlds" / "inazuma_eleven_2" / "location_data.py"
POINTS = {512: "Friendship Points", 513: "Prestige Points"}
"""Un coffre en donne un montant : l'objet du world porte le montant (« 150 Prestige Points »)."""
KINDS = {0x01: "heal", 0x02: "heal", 0x03: "heal", 0x0B: "document", 0x0C: "key", 0x0E: "formation", 0x0F: "manual",
         0x11: "formation", 0x15: "kit", 0x16: "boots", 0x17: "gloves", 0x18: "bracelet", 0x19: "pendant"}
KEY_ITEMS = (62, 63, 64, 65, 77, 78)
"""Cartes magnétiques et clés de porte : les objets de progression de la v1 (D16)."""
GIFT_ITEMS = (743, 265)
"""Megaton Head et Promise pendant, donnés par des scènes de l'histoire et repris par le client (D36)."""
CHEST_KEYS = {
    251: (77,), 252: (77,), 961: (78,), 962: (78,), 963: (78,), 964: (78,),
    **{n: (62,) for n in (801, 811, 821, 831, 861)},
    **{n: (62, 63) for n in (841, 851, 871)},
    **{n: (62, 63, 64) for n in (881, 891, 901, 911)},
}
"""Coffres derrière les 2 portes à clé (rom_names.md, « Portes fermées à clé ») et derrière les barrières de l'institut
(carte k = passages précédents compris ; hypothèse C22, issue #29)."""


SHOP_GOODS = 8
"""Articles retenus par boutique, les moins chers d'abord (option shop_checks, 0 à 8 ; C100)."""
SHOP_UNLOCK = 41
"""item.dat : octet 41 d'un objet, 0 = en vente dès le départ, sinon l'article arrive plus tard (C100)."""
SHOP_STREETS = {1: "Shopping Area", 2: "Shopping Arcade"}
"""Deux boutiques d'Inazuma portent le même nom (Kool Kit - Inazuma) : la rue les distingue."""


def raw_name(rom: Rom, item: int) -> bytes:
    """Nom d'un objet tel que le jeu le range dans item.dat (octets, jusqu'au premier zéro)."""
    return rom.get("data_iz/logic/{lang}/item.dat")[item * ITEM_SIZE:item * ITEM_SIZE + 32].split(b"\0")[0]


def shop_lines(fire: Rom, fr: Rom) -> list[str]:
    """Les boutiques à comptoir : (n° d'objet, prix, nom français, nom anglais) des articles en vente dès le départ."""
    data = fire.get("data_iz/logic/{lang}/item.dat")
    lines = []
    for number, (name, places, items) in fire.shops.items():
        if not places:
            continue  # sans comptoir dans les scripts de carte : ouverte autrement (rom_names.md)
        goods = sorted(((item, fire.price(item), raw_name(fr, item), raw_name(fire, item)) for item in items
                        if not data[item * ITEM_SIZE + SHOP_UNLOCK]), key=lambda good: good[1])[:SHOP_GOODS]
        title = f"{name} ({SHOP_STREETS[number]})" if number in SHOP_STREETS else name
        lines.append(f"    ShopData({number}, {places[0]!r}, {title!r}, {fire.chapters[places[0]]}, (")
        lines += [f"        {good!r}," for good in goods]
        lines.append("    )),")
    return lines


SEEN_IN_GAME = {"mr02b04": 1}
"""Chapitre d'accès d'une carte constaté en jeu : il remplace les estimations. `mr02b04` River Bank : traversée à
l'étape 10600 (états `fire_ch01_05_riviere`, coffre 122 ouvert)."""


def chest_chapter(maps: list[str], graph: dict[str, int], mentions: dict[str, int]) -> int | None:
    """Le plus tôt sur les cartes du coffre, chaque carte prenant sa plus tardive des deux estimations (D17)."""
    dates = [SEEN_IN_GAME[m] for m in maps if m in SEEN_IN_GAME]
    dates += [max(d) for m in maps if m not in SEEN_IN_GAME and (d := [x[m] for x in (graph, mentions) if m in x])]
    return min(dates) if dates else None


def item_names(rom: Rom, numbers: set[int]) -> dict[int, str]:
    """Nom du world de chaque objet : le nom officiel, suivi du n° quand deux objets le partagent."""
    shared = {name for name, count in Counter(rom.items[n].name for n in numbers).items() if count > 1}
    return {n: f"{rom.items[n].name} #{n}" if rom.items[n].name in shared else rom.items[n].name
            for n in sorted(numbers)}


def build() -> str:
    fire = load("fire_en")
    fr = load("fire_fr")
    chests = read_chests(fire)
    placed = [c for c in chests.values() if c.maps and c.fire]
    graph = graph_chapters(fire, fire.areas)
    numbers = {content[0] for c in placed for content in (c.fire, c.bliz) if content[0] not in POINTS}
    names = item_names(fire, numbers | set(KEY_ITEMS) | set(GIFT_ITEMS))
    points: dict[str, tuple[str, int]] = {}

    def entry(content: tuple[int, int]) -> tuple[str, int]:
        item, quantity = content
        if item in POINTS:
            name = f"{quantity} {POINTS[item]}"
            points[name] = (POINTS[item], quantity)
            return name, quantity
        return names[item], quantity

    chest_lines = []
    used: set[str] = set()
    for chest in placed:
        item_fire, quantity_fire = entry(chest.fire)
        item_bliz, quantity_bliz = entry(chest.bliz)
        place = fire.map_names.get(chest.maps[0], chest.maps[0])
        base_fire, base_bliz = fire.items[chest.fire[0]].name, fire.items[chest.bliz[0]].name
        if chest.fire[0] in POINTS:
            label = item_fire
        else:
            label = base_fire if base_fire == base_bliz else f"{base_fire} / {base_bliz}"
            if quantity_fire > 1:
                label += f" x{quantity_fire}"
        name = f"{place} - {label}"
        if name in used:
            name = f"{name} ({chest.number})"
        used.add(name)
        keys = tuple(names[k] for k in CHEST_KEYS.get(chest.number, ()))
        chapter = chest_chapter(chest.maps, graph, fire.map_chapters)
        chest_lines.append(
            f"    ChestData({name!r}, {chest.number}, {chest.maps[0]!r}, {chapter},\n"
            f"              ({item_fire!r}, {quantity_fire}), ({item_bliz!r}, {quantity_bliz}), {keys!r}),")

    positions = chest_positions(fire)

    def kind(number: int) -> str:
        return KINDS[fire.items[number].category]

    lines = [
        '"""Game data of the world, generated by research/scripts/build_world_data.py from the ROM: do not edit by hand.',
        "",
        "Item and place names are the official English names of the European release.",
        '"""',
        "from typing import NamedTuple",
        "",
        "",
        "class ShopData(NamedTuple):",
        "    number: int",
        '    """Number of the shop in shop.dat (the line of its name in ShopName.dat)."""',
        "    map: str",
        '    """The room of its counter."""',
        "    name: str",
        "    chapter: int",
        '    """Story chapter from which the room can be reached."""',
        "    goods: tuple[tuple[int, int, bytes, bytes], ...]",
        ('    """The goods on sale from the start, cheapest first: (item number, price, French name, English name), '
         'names as the game keeps them."""'),
        "",
        "",
        "class ChestData(NamedTuple):",
        "    name: str",
        "    number: int",
        '    """Chest number: its bit in the opened-chest table."""',
        "    map: str",
        "    chapter: int",
        '    """Story chapter from which the chest can be reached (from the game scripts, the later of two estimates)."""',
        "    fire: tuple[str, int]",
        '    """Original contents in Firestorm (item name, quantity), put in the item pool."""',
        "    blizzard: tuple[str, int]",
        '    """Original contents in Blizzard: the same, except for a few chests."""',
        "    keys: tuple[str, ...]",
        '    """Keys needed by the locked door on the way."""',
        "",
        "",
        "ITEMS: dict[str, tuple[int, str]] = {",
        "    # name: (item number, which is also its slot in the inventory, kind)",
        *[f"    {name!r}: ({number}, {kind(number)!r})," for number, name in names.items()],
        "}",
        "",
        "POINTS: dict[str, tuple[str, int]] = {",
        "    # name: (Friendship Points or Prestige Points, amount added)",
        *[f"    {name!r}: {value!r}," for name, value in sorted(points.items(), key=lambda kv: kv[1])],
        "}",
        "",
        "CHESTS: tuple[ChestData, ...] = (",
        *chest_lines,
        ")",
        "",
        "SHOPS: tuple[ShopData, ...] = (",
        *shop_lines(fire, fr),
        ")",
        "",
        "CHEST_POSITIONS: dict[int, dict[str, tuple[int, int]]] = {",
        "    # chest number: {map: (x, z)}, same frame as the player's position (research/decisions.md, C99)",
        *[f"    {c.number}: {dict(sorted(positions[c.number].items()))!r}," for c in placed if c.number in positions],
        "}",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    assert set(POINT_NAMES["en"]) == set(POINTS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"écrit {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
