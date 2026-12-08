"""Lit dans les ROM d'Inazuma Eleven 2 les données utiles au world et écrit leurs noms dans research/rom_names.md.

    research/.venv/bin/python research/scripts/extract_rom_data.py [--out FICHIER] [--no-fr]

Lit Firestorm anglais (la référence), Blizzard anglais (différences entre les versions) et, sauf --no-fr, Tempête de
Feu (noms français). Refuse une ROM dont le SHA-1 n'est pas celui attendu (research/etude_rom.md).
Seuls des noms et des nombres vont dans rom_names.md (versionné), jamais de fichier du jeu.
Formats : section « Formats » de rom_names.md ; constats C6–C12 de research/decisions.md.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import re
import struct
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import ndspy.code
import ndspy.rom
from paths import ROMS
from rom_text import decode
from ssd import Instruction, map_code, parse, read_pack, read_raw_pack, records

REPO = Path(__file__).resolve().parents[2]
EXPECTED_SHA1 = {
    "fire_en": "e4fc850fb5e574d5cce7b33ea333a4851eaea061",  # Firestorm, BEEP rév. 0
    "bliz_en": "18f2efd017f9e17779dbbb2c6834fd5e46b7459c",  # Blizzard, BEBP rév. 0
    "fire_fr": "233487cc3526194a40cc0f83e6b69b771c48eb31",  # Tempête de Feu, BEEF rév. 0
    "bliz_fr": "837e47ef6cffe38578a16c413e75d4cf88c9366f",  # Tempête de Glace, BEBF rév. 0
}

ITEM_SIZE = 48  # item.dat : nom sur 32 octets, catégorie à l'octet 33, technique d'un manuel (u16) à l'octet 34
TREASURE_HEADER = 16
TREASURE_SIZE = 16  # 4 × (u16 objet, u16 quantité) ; le coffre n° n lit la case n − 1 (IE1 C6)
TREASURE_PAIRS = 4
VERSION_PAIR = {"fire": 0, "bliz": 1}
"""Paire lue à l'ouverture d'un coffre (ARM9 0x02053F5C) : n° = IZ_TYPE d'INAZUMA.INI (0 Firestorm, 1 Blizzard) ;
si la paire de Blizzard est vide, le jeu prend la paire 0 (C16)."""
MAP_OBJECT_HEADER = 16
MAP_OBJECT_SIZE = 56
MAP_OBJECT_CHEST = 3  # octet 1 d'une fiche de mrobj ; octet 0 = n° dans la carte ; u32 n° de coffre à +0x28
TEAM_SIZE = 320
GAME_SIZE = 48
COMMAND_SIZE = 28  # command.dat : u16 à l'octet 20 = case du nom dans command.STR
COMMAND_TEXT_SLOT = 32
UNIT_SIZE = 0x60
SECURE_AREA = 0x800  # début de l'ARM9 : zone sécurisée chiffrée (motif FFDE FFE7), propre au code du jeu

OP_GIVE = (0x404B, 0x404C)
OP_COUNT = 0x409D
OP_REMOVE = 0x40A5
OP_FUNCTION = 0x3001  # déclare une fonction locale : args[1] = son opcode (0x20xx), args[2:] = ses paramètres
OP_BOX = 0x4020
OP_LINK = 0x4021  # après la boîte d'un coffre : (4, n° dans la carte, 0, 1) — le 4e argument vaut toujours 1 (C8)
CHEST_LINK = 4
MAP_CODE = re.compile(r"mr\d\d[a-z]\d\d")
OP_MINIMAP = 0x4037  # forme longue : (1, texte fichier « mrXXyYY_mn », texte nom du lieu, …)
MINIMAP_ARGS = 8
OP_EXIT = 0x4027  # sortie de carte : carte d'arrivée = texte de l'instruction
DOOR_ARGS = 24  # 0x4021 d'une porte : carte d'arrivée = texte de l'instruction, args[22] = clé exigée (0 = aucune)
DOOR_KEY = 22
OP_SCENE = 0x200C  # script de chapitre : lance la scène eveXXXXXXXX
OP_ON_MAP = 0x7011  # compare la carte courante au texte de l'instruction
SHOP_LINK = 8  # 0x4021 (8, 400 + n° de boutique, 0, 1) : comptoir d'une boutique
SHOP_LINK_BASE = 400
SHOP_LIST = 32  # shop.dat : 32 u16 par boutique (n° = ligne de ShopName.dat) ; 16 objets au plus, puis des zéros
ITEM_PRICE = 36  # item.dat : u16 à l'octet 36 = prix (hypothèse : Milk 10, clés 6 000, manuels 20 000–30 000)
KEY_ITEM = 0x0C
CARD_KEYS = range(62, 66)
SECURITY_FLAGS = 65591  # variable de drapeaux : bit 256 << (carte − 1) = porte de sécurité ouverte (2209xxxx)
CARD_BARRIERS = {1: ("mr16i10", "mr16i13"), 2: ("mr16i13", "mr16i20"), 3: ("mr16i20", "mr16i30"),
                 4: ("mr16i33", "mr16i06")}
"""Passage fermé par chaque porte de sécurité de l'institut (**hypothèse**, C22) : tant que son bit n'est pas mis, le
script d'arrivée (`25042666`, `25042669`, `25043150`, `25043280`) pose une barrière près de ce passage."""
INSTITUTE_ENTRY = "mr16i07"
AREA_RECORD = 18  # gmapbase_NN.dat : 128 noms japonais (cp932) de 18 octets, n° = case ; 0, 10 et 11 = système
AREA_FILES = 10  # gmapbase_01 = régions (1 Tokyo … 9 Fuji) ; gmapbase_02 … _10 = zones des régions 1 … 9
WORLD_MAP_SCRIPT = 25010100  # carte générale : un cas (0x600D) par zone, 0x4019 = carte d'arrivée (texte)
OP_CASE = 0x600D
OP_WARP = 0x4019
OP_FLAGS = 0x4054  # (valeur, premier, dernier) : met des drapeaux ; (1, k, k) ouvre la région k (1–9) ou la zone k
AREA_LIMIT = 200  # drapeaux des zones : 13 … 110
OP_SCENE_PLAY = 0x4047  # (2, n) : joue la scène eve n
OP_MATCH = 0x4046  # (n) : match, fiche n de games.dat
OP_DEBUG_TEXT = 0x3070  # texte de débogage ; « ■dbg_ » marque une fonction de débogage (dbg_地図開示…)
DEBUG_MARK = "dbg_"
ROLES = {  # commande qui reçoit une valeur → rôle : (opcode, arguments fixes avant la valeur) (C26)
    "step": (0x7001, (65541,)),  # étape de l'histoire ← valeur
    "flag": (OP_FLAGS, (1,)),  # (1, k, k)
    "match": (OP_MATCH, ()),
    "scene": (OP_SCENE_PLAY, (2,)),
}
STORY_STEP = 65541  # variable : étape de l'histoire (chapitre × 10 000 + étape), choisit la carte d'arrivée
OP_LESS = 0x7005  # (a, b) : a < b
OP_NOT_LESS = 0x7006  # (a, b) : a ≤ b

CATEGORIES = {
    0x00: "points", 0x01: "boisson", 0x02: "barre", 0x03: "nourriture", 0x0B: "note", 0x0C: "objet clé",
    0x0E: "formation offensive", 0x0F: "manuel", 0x11: "formation défensive", 0x15: "maillot", 0x16: "crampons",
    0x17: "gants", 0x18: "bracelet", 0x19: "pendentif",
}
POINT_NAMES = {
    "en": {512: "Friendship points", 513: "Prestige points"},
    "fr": {512: "Points d'amitié", 513: "Points de motivation"},
}
"""Les deux sortes de points n'ont qu'un nom japonais dans item.dat (友情ポイント, 熱血ポイント) : noms officiels pris
dans les consignes n° 1 et 4 du réseau (« You need more Friendship points. », « … Prestige points. »)."""
CHAPTERS = 11
STORY_CHAPTER_START = 21  # eve21CC0000 : début du chapitre CC (EVENTINFO.TXT)
STORY_SCENE = 22  # eve22CCxxxx : scène du chapitre CC (DEBUG_SCRIPT_LIST.txt)
AFTER_ENDING = CHAPTERS + 1
"""« Chapitre » des cartes marquées クリア後 (après la fin) dans SCRIPTINFOMAP.TXT : la forêt du Fuji d'après-jeu."""
REGIONS = {
    1: "Inazuma Town", 2: "Inazuma Town", 3: "Inazuma Town", 6: "Inazuma Town", 7: "Inazuma Town",
    8: "Inazuma Town", 9: "Nara", 10: "Hokkaido", 11: "Kyoto", 12: "Ehime", 13: "Osaka", 14: "Fukuoka",
    15: "Okinawa", 16: "Fuji Forest", 18: "Caravan", 99: "Tokyo (Diet)",
}
"""Région d'une carte par son n° de zone (mrXX), d'après les noms japonais de SCRIPTINFOMAP.TXT (traduits par Claude)
et les lieux nommés dans le réseau (« Naniwa Land », « Fuji Forest »…)."""
MATCH_GROUPS = [
    (1, 16, "histoire, match principal"),
    (16, 51, "histoire, match secondaire"),
    (51, 101, "revanche"),
    (101, 300, "rencontre"),
    (300, 350, "NNW (?)"),
    (350, 512, "équipe spéciale"),
]
VERSION_FILES = {
    "BinderData": ("data_iz/logic/{lang}/BinderData_F.dat", "data_iz/logic/{lang}/BinderData_B.dat"),
    "PracticeData": ("data_iz/logic/{lang}/PracticeDataF.dat", "data_iz/logic/{lang}/PracticeDataB.dat"),
    "rpgencount": ("data_iz/script/rpgencountf.dat", "data_iz/script/rpgencountb.dat"),
    **{f"PracticeGame{k}": (f"data_iz/logic/{{lang}}/PracticeGame{k}F.dat", f"data_iz/logic/{{lang}}/PracticeGame{k}B.dat")
       for k in range(5)},
}


# --- Lecture des tables (fonctions pures, testées sans ROM) ------------------------------------------------------


@dataclass
class Item:
    id: int
    category: int
    name: str


def read_items(data: bytes) -> dict[int, Item]:
    items = {}
    for i in range(1, len(data) // ITEM_SIZE):
        base = i * ITEM_SIZE
        name = decode(data[base:base + 32])
        if name:
            items[i] = Item(i, data[base + 33], name)
    return items


def read_treasure(data: bytes) -> dict[int, list[tuple[int, int]]]:
    """N° de coffre → ses 4 paires (objet, quantité), pour les cases dont au moins une paire a un objet."""
    count = struct.unpack_from("<I", data, 0)[0]
    chests = {}
    for i in range(count):
        words = struct.unpack_from(f"<{2 * TREASURE_PAIRS}H", data, TREASURE_HEADER + i * TREASURE_SIZE)
        pairs = [(words[k], words[k + 1]) for k in range(0, 2 * TREASURE_PAIRS, 2)]
        if any(item for item, _ in pairs):
            chests[i + 1] = pairs
    return chests


def chest_content(pairs: list[tuple[int, int]], version: str) -> tuple[int, int] | None:
    """Objet donné par un coffre dans une version (ARM9 0x02053F5C–0x02053FB0, C16) ; une quantité 0 donne 1."""
    if not pairs:
        return None
    item, quantity = pairs[VERSION_PAIR[version]]
    if not item:
        item, quantity = pairs[0]
    return (item, quantity or 1) if item else None


def read_map_objects(data: bytes) -> dict[int, int]:
    """Fiches de coffre d'une carte (paquet mrobj) : n° dans la carte → n° de coffre."""
    chests = {}
    for k in range(struct.unpack_from("<I", data, 0)[0]):
        base = MAP_OBJECT_HEADER + k * MAP_OBJECT_SIZE
        if data[base + 1] == MAP_OBJECT_CHEST:
            chests[data[base]] = struct.unpack_from("<I", data, base + 0x28)[0]
    return chests


def chest_links(code: list[Instruction]) -> list[tuple[Instruction, Instruction]]:
    """(boîte 0x4020, lien 0x4021 (4, n° dans la carte, 0, x)) de chaque coffre d'un script de carte."""
    return [(box, link) for box, link in itertools.pairwise(code)
            if box.opcode == OP_BOX and link.opcode == OP_LINK and link.args and link.args[0] == CHEST_LINK]


def region(code: str) -> str:
    return REGIONS.get(int(code[2:4]), "?")


def after_ending_maps(script_info_map: str) -> set[str]:
    """Cartes marquées « クリア後 » (après la fin) dans SCRIPTINFOMAP.TXT (« mr16b20.mbld, 樹海（クリア後）Ｂ－０１ »)."""
    return {line[:7] for line in script_info_map.splitlines() if "クリア後" in line and MAP_CODE.fullmatch(line[:7])}


@dataclass(frozen=True)
class Mention:
    """Une scène de l'histoire (22CCxxxx) ou un script de début de chapitre (21CC0000) qui cite des cartes."""
    chapter: int
    chapter_script: bool
    maps: frozenset[str]


def date_maps(maps: Iterable[str], mentions: Iterable[Mention], after_ending: set[str]) -> dict[str, int]:
    """Chapitre où chaque carte devient accessible (hypothèse tirée des scripts, C17).

    Chapitre d'une région = celui où ses cartes sont le plus citées par les scènes (le plus petit en cas
    d'égalité). Une carte prend ce chapitre, sauf si toutes ses citations sont plus tardives : elle prend alors la
    première. Les citations d'une carte par tous les scripts de début de chapitre ne comptent pas (code commun à tous
    les chapitres), ni celles du dernier chapitre pour retarder une carte (il cite toutes les régions). Les cartes
    d'après la fin (SCRIPTINFOMAP) prennent AFTER_ENDING.
    """
    mentions = list(mentions)
    per_region: dict[str, Counter[int]] = {}
    seen: dict[str, set[int]] = {}
    in_chapter_scripts: dict[str, set[int]] = {}
    for mention in mentions:
        if mention.chapter_script:
            for code in mention.maps:
                in_chapter_scripts.setdefault(code, set()).add(mention.chapter)
            continue
        for name in {region(code) for code in mention.maps}:
            per_region.setdefault(name, Counter())[mention.chapter] += 1
        for code in mention.maps:
            seen.setdefault(code, set()).add(mention.chapter)
    for code, chapters in in_chapter_scripts.items():
        if len(chapters) < CHAPTERS:
            seen.setdefault(code, set()).update(chapters)
    region_chapter = {name: min(c, key=lambda k: (-c[k], k)) for name, c in per_region.items()}
    dated = {}
    for code in sorted(maps):
        if code in after_ending:
            dated[code] = AFTER_ENDING
            continue
        start = region_chapter.get(region(code))
        chapters = seen.get(code, set())
        before_last = {c for c in chapters if c < CHAPTERS}
        if start is None:
            start = min(chapters) if chapters else None
        elif before_last and min(before_last) > start:
            start = min(before_last)
        if start is not None:
            dated[code] = start
    return dated


def read_teams(pkh: bytes, pkb: bytes) -> dict[int, str]:
    count = len(pkb) // TEAM_SIZE
    ids = struct.unpack_from(f"<{count}I", pkh, 0x30)
    return {team_id: decode(pkb[k * TEAM_SIZE:k * TEAM_SIZE + 32]) for k, team_id in enumerate(ids)}


def read_matches(data: bytes) -> dict[int, int]:
    """N° de fiche → n° de l'équipe adverse, pour les fiches non vides de games.dat."""
    matches = {}
    for i in range(len(data) // GAME_SIZE):
        team = struct.unpack_from("<H", data, i * GAME_SIZE)[0]
        if team:
            matches[i] = team
    return matches


def match_group(number: int) -> str:
    return next(name for start, end, name in MATCH_GROUPS if start <= number < end)


def read_command_names(data: bytes, text: bytes) -> dict[int, str]:
    """N° de fiche de command.dat (technique) → nom."""
    names = {}
    for k in range(1, len(data) // COMMAND_SIZE):
        slot = struct.unpack_from("<H", data, k * COMMAND_SIZE + 20)[0]
        name = decode(text[slot * COMMAND_TEXT_SLOT:(slot + 1) * COMMAND_TEXT_SLOT]) if slot else ""
        if name:
            names[k] = name
    return names


NETWORK_NODE = struct.Struct("<BBHHHHHH")
PLAYER_SIZE = 96
RECRUIT_SCRIPT = 23_000_000  # eve23000000 + n° de joueur : sa rencontre et son recrutement (C89)


@dataclass(frozen=True)
class NetworkNode:
    """Une case de la carte du réseau (C88). `player` : le joueur à recruter, ou celui du jalon « X joined »."""

    index: int
    page: int
    objective: int
    cost: int
    player: int
    value: int
    kind: int | None = None  # None = joueur à recruter par la carte ; 0 = jalon « X joined » ; 2 = fin de chapitre
    title: str = ""


def read_network(data: bytes) -> tuple[list[NetworkNode], list[tuple[int, int]], list[tuple[int, str]]]:
    """Réseau (`JinmyakuData.dat`) : cases, liens entre cases et consignes (n°, texte) (C88).

    u16 nombre de cases ; chaque case : u8 page, u8 consigne, u16 ?, u16 coût, u16 x, u16 y, u16 joueur, u16 valeur.
    Un jalon (joueur = 0) a son n° à la place de la valeur, puis u16 sorte, u16 n°, u16 longueur, titre. Ensuite
    u16 nombre de liens, des paires u8, u8 nombre de consignes, puis u8 n°, u8 longueur, texte.
    """
    nodes = []
    pos = 2
    for index in range(struct.unpack_from("<H", data)[0]):
        page, objective, _, cost, _, _, player, value = NETWORK_NODE.unpack_from(data, pos)
        pos += NETWORK_NODE.size
        if player:
            nodes.append(NetworkNode(index, page, objective, cost, player, value))
            continue
        kind, number, length = struct.unpack_from("<HHH", data, pos)
        title = decode(data[pos + 6:pos + 6 + length])
        pos += 6 + length
        nodes.append(NetworkNode(index, page, objective, cost, number if kind == 0 else 0, number, kind, title))
    count = struct.unpack_from("<H", data, pos)[0]
    pos += 2
    links = [(data[pos + 2 * k], data[pos + 2 * k + 1]) for k in range(count)]
    pos += 2 * count
    total = data[pos]
    pos += 1
    objectives = []
    for _ in range(total):
        objectives.append((data[pos], decode(data[pos + 2:pos + 2 + data[pos + 1]])))
        pos += 2 + data[pos + 1]
    return nodes, links, objectives


SEARCH_SIZE = 56  # usearch.dat : une fiche par joueur de la recherche
MAP_ONLY_RANK = 201  # rang des joueurs de la carte du réseau : la recherche ne les propose jamais (C91)
LOCAL_RANKS = range(221, 230)  # rang 220 + région : proposé après un match contre son équipe (C91)


def read_search_ranks(data: bytes) -> dict[int, int]:
    """N° de joueur → rang (`usearch.dat` : u16 n° à l'octet 42, u8 rang à l'octet 44) (C91)."""
    return {struct.unpack_from("<H", data, i + 42)[0]: data[i + 44]
            for i in range(0, len(data) - SEARCH_SIZE + 1, SEARCH_SIZE) if struct.unpack_from("<H", data, i + 42)[0]}


def scout_price(data: bytes, rank: int) -> tuple[int, int]:
    """(niveau du joueur, points d'amitié) d'un rang (`ScoutData.dat` : u16 nombre, puis 2 × u16 par rang) (C91)."""
    return struct.unpack_from("<HH", data, 2 + (rank - 1) * 4)


def recruit_map(texts: dict[int, list[bytes]]) -> str:
    """Carte où trouver un joueur : le dernier code de carte cité par son script (C89)."""
    codes = [t.rstrip(b"\0") for _, values in sorted(texts.items()) for t in values]
    return next((c.decode() for c in reversed(codes) if re.fullmatch(rb"mr\d\d[a-z]\d\d", c)), "")


def item_operations(code: list[Instruction]) -> list[tuple[str, int]]:
    """(« donne » / « compte » / « retire », objet) des constantes d'un script, y compris à travers une fonction
    locale (opcode 0x20xx) qui passe son paramètre à une commande d'inventaire (IE1 C11, IE2 C9)."""
    kinds = {**dict.fromkeys(OP_GIVE, "donne"), OP_COUNT: "compte", OP_REMOVE: "retire"}
    functions: dict[int, set[tuple[str, int]]] = {}
    current = None
    params: tuple[int, ...] = ()
    for ins in code:
        if ins.opcode == OP_FUNCTION:
            current = ins.args[1] if len(ins.args) >= 2 and 0x2000 <= ins.args[1] < 0x2100 else None
            params = ins.args[2:]
            if current is not None:
                functions.setdefault(current, set())
        elif ins.opcode in kinds and ins.args and ins.types[0] == 5 and current is not None and ins.args[0] in params:
            functions[current].add((kinds[ins.opcode], params.index(ins.args[0])))
    out = []
    for ins in code:
        if ins.opcode in kinds and ins.args and ins.types[0] == 1:
            out.append((kinds[ins.opcode], ins.args[0]))
        for kind, position in sorted(functions.get(ins.opcode, ())):
            if position < len(ins.args) and ins.types[position] == 1:
                out.append((kind, ins.args[position]))
    return out


def minimap_names(code: list[Instruction], texts: dict[int, list[bytes]]) -> dict[str, str]:
    """Code de carte → nom du lieu, d'après la forme longue de 0x4037 (texte « mrXXyYY_mn », texte du nom)."""
    names = {}
    for ins in code:
        found = texts.get(ins.number, [])
        if ins.opcode == OP_MINIMAP and len(ins.args) == MINIMAP_ARGS and len(found) >= 2:
            file_name = found[0].decode("latin-1")
            if file_name.endswith("_mn") and MAP_CODE.fullmatch(file_name[:-3]):
                names.setdefault(file_name[:7], decode(found[1]))
    return names


def map_mentions(code: list[Instruction], texts: dict[int, list[bytes]]) -> frozenset[str]:
    """Cartes citées par leur code (« mr07b01 ») dans les textes d'un script : changement de carte 0x4090, test de la
    carte en cours 0x7011, 0x4019…"""
    return frozenset(text.decode("latin-1") for ins in code for text in texts.get(ins.number, [])
                     if MAP_CODE.fullmatch(text.decode("latin-1")))


def map_links(code: list[Instruction], texts: dict[int, list[bytes]]) -> list[tuple[str, int]]:
    """(carte d'arrivée, clé exigée ou 0) des sorties (0x4027) et des portes (0x4021 à 24 arguments) d'une carte."""
    links = []
    for ins in code:
        target = texts.get(ins.number, [b""])[0].decode("latin-1")
        if not MAP_CODE.fullmatch(target):
            continue
        if ins.opcode == OP_EXIT:
            links.append((target, 0))
        elif ins.opcode == OP_LINK and len(ins.args) == DOOR_ARGS:
            links.append((target, ins.args[DOOR_KEY]))
    return links


def reachable(start: str, links: dict[str, list[tuple[str, int]]], blocked: Iterable[tuple[str, str]] = (),
              avoid: Iterable[str] = ()) -> set[str]:
    """Cartes atteintes depuis start par les sorties et portes sans clé, sans passer par blocked ni avoid."""
    closed, skip, seen, todo = set(blocked), set(avoid), {start}, [start]
    while todo:
        current = todo.pop()
        for target, key in links.get(current, ()):
            if not key and (current, target) not in closed and target not in seen | skip:
                seen.add(target)
                todo.append(target)
    return seen


def read_shops(data: bytes) -> dict[int, list[int]]:
    """N° de boutique → objets vendus (listes de shop.dat, dans l'ordre des noms de ShopName.dat)."""
    shops = {}
    for number in range(len(data) // (2 * SHOP_LIST)):
        items = [v for v in struct.unpack_from(f"<{SHOP_LIST}H", data, number * 2 * SHOP_LIST) if v]
        if items:
            shops[number] = items
    return shops


def scene_maps(code: list[Instruction], texts: dict[int, list[bytes]]) -> dict[int, str]:
    """Scène → carte où le script de chapitre la lance (0x7011 « carte » … 0x200C scène, dans une même fonction)."""
    out: dict[int, str] = {}
    current = None
    for ins in code:
        if ins.opcode == OP_FUNCTION:
            current = None
        elif ins.opcode == OP_ON_MAP and texts.get(ins.number):
            current = texts[ins.number][0].decode("latin-1")
        elif ins.opcode == OP_SCENE and ins.args and current:
            out.setdefault(ins.args[0], current)
    return out


def read_area_names(data: bytes) -> dict[int, str]:
    names = {}
    for number in range(len(data) // AREA_RECORD):
        raw = data[number * AREA_RECORD:(number + 1) * AREA_RECORD].split(b"\0")[0]
        if raw:
            names[number] = raw.decode("cp932")
    return names


def world_map_arrivals(code: list[Instruction], texts: dict[int, list[bytes]]) -> dict[int, list[tuple[str, int]]]:
    """Zone → (carte d'arrivée, étape de l'histoire à partir de laquelle on y arrive). Étape : la borne « N ≤ étape »
    (0x7006) qui précède la carte ; sans elle, la plus grande borne « étape < N » (0x7005) déjà vue dans le cas, ou 0
    pour la 1re carte du cas."""
    arrivals: dict[int, list[tuple[str, int]]] = {}
    case = lower = None
    uppers: list[int] = []
    for ins in code:
        bound = dict(zip(ins.types, ins.args))
        if ins.opcode == OP_CASE and len(ins.args) == 2:
            case, lower, uppers = ins.args[1], None, []
            arrivals[case] = []
        elif ins.opcode in (OP_LESS, OP_NOT_LESS) and bound.get(5) == STORY_STEP and 1 in bound:
            if ins.opcode == OP_NOT_LESS:
                lower = bound[1]
            else:
                uppers.append(bound[1])
        elif ins.opcode == OP_WARP and case is not None:
            step = lower if lower is not None else max(uppers) if uppers and arrivals[case] else 0
            arrivals[case] += [(m, step) for t in texts.get(ins.number, [])
                               if MAP_CODE.fullmatch(m := t.decode("latin-1"))]
            lower = None
    return arrivals


def function_bodies(code: list[Instruction]) -> list[tuple[Instruction | None, list[Instruction]]]:
    """(en-tête 0x3001 ou None pour le début, instructions) de chaque fonction d'un script."""
    out: list[tuple[Instruction | None, list[Instruction]]] = [(None, [])]
    for ins in code:
        if ins.opcode == OP_FUNCTION:
            out.append((ins, []))
        else:
            out[-1][1].append(ins)
    return out


def direct_role(ins: Instruction) -> tuple[str, int, int] | None:
    """(rôle, type, valeur) si l'instruction est une commande de ROLES."""
    for role, (opcode, fixed) in ROLES.items():
        k = len(fixed)
        if ins.opcode == opcode and ins.args[:k] == fixed and len(ins.args) > k:
            if role == "flag" and (len(ins.args) != 3 or ins.args[1] != ins.args[2]):
                continue
            return role, ins.types[k], ins.args[k]
    return None


def local_roles(code: list[Instruction]) -> dict[int, set[tuple[str, int]]]:
    """Fonction locale (opcode 0x20xx) → (rôle, position du paramètre) : les n° des fonctions locales changent d'un
    script à l'autre (C26). Suit les appels entre fonctions locales."""
    functions = {head.args[1]: (head.args[2:], body) for head, body in function_bodies(code)
                 if head and len(head.args) >= 2 and 0x2000 <= head.args[1] < 0x2100}
    roles: dict[int, set[tuple[str, int]]] = {op: set() for op in functions}
    changed = True
    while changed:
        changed = False
        for op, (params, body) in functions.items():
            for ins in body:
                found = set()
                direct = direct_role(ins)
                if direct and direct[1] == 5 and direct[2] in params:
                    found.add((direct[0], params.index(direct[2])))
                for role, position in roles.get(ins.opcode, ()):
                    if position < len(ins.args) and ins.types[position] == 5 and ins.args[position] in params:
                        found.add((role, params.index(ins.args[position])))
                if not found <= roles[op]:
                    roles[op] |= found
                    changed = True
    return roles


def is_debug(body: list[Instruction], texts: dict[int, list[bytes]]) -> bool:
    return any(ins.opcode == OP_DEBUG_TEXT and DEBUG_MARK.encode() in b"".join(texts.get(ins.number, []))
               for ins in body)


def role_calls(body: list[Instruction], roles: dict[int, set[tuple[str, int]]]) -> list[tuple[str, int]]:
    """(rôle, valeur constante) des commandes de ROLES, directement ou par une fonction locale, dans l'ordre."""
    out = []
    for ins in body:
        direct = direct_role(ins)
        if direct and direct[1] == 1:
            out.append((direct[0], direct[2]))
        for role, position in sorted(roles.get(ins.opcode, ())):
            if position < len(ins.args) and ins.types[position] == 1:
                out.append((role, ins.args[position]))
    return out


def script_calls(code: list[Instruction], texts: dict[int, list[bytes]]) -> list[tuple[str, int]]:
    """role_calls de tout un script, sans les fonctions de débogage."""
    roles = local_roles(code)
    return [call for _, body in function_bodies(code) if not is_debug(body, texts) for call in role_calls(body, roles)]


def world_map_openings(calls: Iterable[tuple[str, int]]) -> tuple[set[int], set[int]]:
    """(zones ajoutées, régions ouvertes) d'après les drapeaux posés par un script."""
    flags = {value for role, value in calls if role == "flag"}
    return {f for f in flags if AREA_FILES < f < AREA_LIMIT}, {f for f in flags if 0 < f < AREA_FILES}


def story_chapter(script: int) -> int | None:
    """Chapitre d'une scène de l'histoire 22CCxxxx (liste de DEBUG_SCRIPT_LIST.txt) ; début de chapitre 21CC0000."""
    prefix, chapter = divmod(script // 10000, 100)
    return chapter if prefix in (STORY_CHAPTER_START, STORY_SCENE) and 1 <= chapter <= CHAPTERS else None


def byte_runs(a: bytes, b: bytes, gap: int = 16) -> list[tuple[int, int]]:
    """Plages (début, longueur) où deux contenus de même taille diffèrent ; deux écarts proches sont réunis."""
    runs: list[list[int]] = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            if runs and i - runs[-1][1] <= gap:
                runs[-1][1] = i
            else:
                runs.append([i, i])
    return [(start, end - start + 1) for start, end in runs]


def u16_differences(a: bytes, b: bytes) -> list[tuple[int, int, int]]:
    return [(i, struct.unpack_from("<H", a, i)[0], struct.unpack_from("<H", b, i)[0])
            for i in range(0, min(len(a), len(b)) - 1, 2) if a[i:i + 2] != b[i:i + 2]]


# --- Lecture d'une ROM --------------------------------------------------------------------------------------------


@dataclass
class Rom:
    key: str
    rom: ndspy.rom.NintendoDSRom
    _names: list[str] = field(default_factory=list)

    @property
    def lang(self) -> str:
        return self.key.split("_")[1]

    def get(self, path: str) -> bytes:
        return bytes(self.rom.getFileByName(path.format(lang=self.lang)))

    def pack(self, name: str) -> dict[int, bytes]:
        return read_pack(self.get(f"data_iz/script/{name}.pkh"), self.get(f"data_iz/script/{name}.pkb"))

    def raw_pack(self, name: str) -> dict[int, bytes]:
        return read_raw_pack(self.get(f"data_iz/script/{name}.pkh"), self.get(f"data_iz/script/{name}.pkb"))

    @cached_property
    def items(self) -> dict[int, Item]:
        items = read_items(self.get("data_iz/logic/{lang}/item.dat"))
        for number, name in POINT_NAMES[self.lang].items():
            items[number].name = name
        return items

    @cached_property
    def teams(self) -> dict[int, str]:
        return read_teams(self.get("data_iz/logic/{lang}/team.pkh"), self.get("data_iz/logic/{lang}/team.pkb"))

    @cached_property
    def techniques(self) -> dict[int, str]:
        return read_command_names(self.get("data_iz/logic/{lang}/command.dat"),
                                  self.get("data_iz/logic/{lang}/command.STR"))

    @cached_property
    def eve(self) -> dict[int, bytes]:
        return self.pack("{lang}/eve")

    @cached_property
    def evet(self) -> dict[int, bytes]:
        return self.pack("{lang}/evet")

    @cached_property
    def map_names(self) -> dict[str, str]:
        names: dict[str, str] = {}
        for number in sorted(self.eve):
            texts = records(self.evet.get(number, b"\0" * 4), 4)
            for code, name in minimap_names(parse(self.eve[number])[0], texts).items():
                names.setdefault(code, name)
        return names

    @cached_property
    def map_chapters(self) -> dict[str, int]:
        mentions = []
        for number in sorted(self.eve):
            chapter = story_chapter(number)
            if chapter is None:
                continue
            texts = records(self.evet.get(number, b"\0" * 4), 4)
            maps = map_mentions(parse(self.eve[number])[0], texts)
            if maps:
                mentions.append(Mention(chapter, number // 1_000_000 == STORY_CHAPTER_START, maps))
        info = self.get("data_iz/SCRIPTINFOMAP.TXT").decode("cp932")
        maps = {map_code(n) for n in self.raw_pack("{lang}/mr_mbld")}
        return date_maps(maps, mentions, after_ending_maps(info))

    @cached_property
    def map_scripts(self) -> dict[str, tuple[list[Instruction], dict[int, list[bytes]]]]:
        out = {}
        for number, data in self.raw_pack("{lang}/mr_mbld").items():
            code, end = parse(data)
            out[map_code(number)] = (code, records(data, end))
        return out

    @cached_property
    def links(self) -> dict[str, list[tuple[str, int]]]:
        return {code: map_links(*script) for code, script in self.map_scripts.items()}

    def calls(self, number: int) -> list[tuple[str, int]]:
        return script_calls(parse(self.eve[number])[0], records(self.evet.get(number, b"\0" * 4), 4))

    @cached_property
    def world_map(self) -> dict[int, list[str]]:
        return world_map_arrivals(parse(self.eve[WORLD_MAP_SCRIPT])[0], records(self.evet[WORLD_MAP_SCRIPT], 4))

    @cached_property
    def openings(self) -> tuple[dict[int, list[int]], dict[int, list[int]]]:
        """(zone → scripts 21CC0000 / 22CCxxxx qui l'ajoutent, région → scripts qui l'ouvrent) (C26)."""
        areas: dict[int, list[int]] = {}
        regions: dict[int, list[int]] = {}
        for number in sorted(self.eve):
            if story_chapter(number):
                added, opened = world_map_openings(self.calls(number))
                for area in added:
                    areas.setdefault(area, []).append(number)
                for place in opened:
                    regions.setdefault(place, []).append(number)
        return areas, regions

    @cached_property
    def areas(self) -> dict[int, Area]:
        return read_areas(self)

    @cached_property
    def chapters(self) -> dict[str, int]:
        """Chapitre d'accès d'une carte : par le graphe (C25), sinon par les mentions des scènes (C17)."""
        return {**self.map_chapters, **graph_chapters(self, self.areas)}

    @cached_property
    def shops(self) -> dict[int, tuple[str, list[str], list[int]]]:
        """N° → (nom, cartes du comptoir, objets vendus)."""
        names = self.get("data_iz/logic/{lang}/ShopName.dat").decode("cp932").splitlines()
        counters: dict[int, list[str]] = {}
        for code, (instructions, _) in sorted(self.map_scripts.items()):
            for ins in instructions:
                if ins.opcode == OP_LINK and len(ins.args) == 4 and ins.args[0] == SHOP_LINK:
                    places = counters.setdefault(ins.args[1] - SHOP_LINK_BASE, [])
                    if code not in places:
                        places.append(code)
        return {n: (names[n] if n < len(names) else "?", counters.get(n, []), items)
                for n, items in read_shops(self.get("data_iz/logic/{lang}/shop.dat")).items()}

    def price(self, item: int) -> int:
        return struct.unpack_from("<H", self.get("data_iz/logic/{lang}/item.dat"), item * ITEM_SIZE + ITEM_PRICE)[0]

    @cached_property
    def network(self) -> tuple[list[NetworkNode], list[tuple[int, int]], list[tuple[int, str]]]:
        return read_network(self.get("data_iz/logic/{lang}/JinmyakuData.dat"))

    @cached_property
    def search_ranks(self) -> dict[int, int]:
        return read_search_ranks(self.get("data_iz/logic/{lang}/usearch.dat"))

    @cached_property
    def team_members(self) -> dict[str, set[int]]:
        """Nom d'équipe → les u16 de sa fiche, dont les n° de ses joueurs."""
        data = self.get("data_iz/logic/{lang}/team.pkb")
        return {decode(data[i:i + 32]): {v for (v,) in struct.iter_unpack("<H", data[i + 32:i + TEAM_SIZE])}
                for i in range(0, len(data), TEAM_SIZE)}

    @cached_property
    def players(self) -> dict[int, tuple[int, str]]:
        """N° de joueur → (fiche de `unitbase.dat`, nom). La fiche est aussi le n° du bit « a rejoint » (C89)."""
        records_ = self.get("data_iz/logic/{lang}/unitbase.dat")
        numbers = self.get("data_iz/logic/{lang}/unitno.dat")
        return {number: (i, decode(records_[i * PLAYER_SIZE:i * PLAYER_SIZE + 32].split(b"\0")[0]))
                for i, (number,) in enumerate(struct.iter_unpack("<H", numbers)) if number}

    def all_files(self) -> dict[str, bytes]:
        out = {}

        def walk(folder: ndspy.fnt.Folder, prefix: str) -> None:
            for k, name in enumerate(folder.files):
                out[prefix + name] = bytes(self.rom.files[folder.firstID + k])
            for name, sub in folder.folders:
                walk(sub, f"{prefix}{name}/")

        walk(self.rom.filenames, "")
        return out


def load(key: str) -> Rom:
    path = ROMS[key]
    data = path.read_bytes()
    sha1 = hashlib.sha1(data).hexdigest()
    if sha1 != EXPECTED_SHA1[key]:
        raise SystemExit(f"{path} : SHA-1 {sha1}, attendu {EXPECTED_SHA1[key]} ({key}). Mauvaise ROM ?")
    return Rom(key, ndspy.rom.NintendoDSRom(data))


@dataclass
class Chest:
    number: int
    fire: tuple[int, int] | None
    bliz: tuple[int, int] | None
    maps: list[str]
    leftovers: list[str]
    chapter: int | None


def read_chests(rom: Rom) -> dict[int, Chest]:
    """Tous les coffres non vides ou posés. Une carte pose un coffre si sa fiche mrobj est reliée à un 0x4021 de son
    script ; les fiches des cartes sans script sont des restes (C18). Chapitre = le plus tôt de ses cartes (C25)."""
    contents = read_treasure(rom.get("data_iz/script/treasurebox.dat"))
    scripts = rom.raw_pack("{lang}/mr_mbld")
    placed: dict[int, list[str]] = {}
    leftovers: dict[int, list[str]] = {}
    for number, data in sorted(rom.raw_pack("mrobj").items()):
        in_map = read_map_objects(data)
        if number not in scripts:
            for chest in in_map.values():
                leftovers.setdefault(chest, []).append(map_code(number))
            continue
        linked = {link.args[1] for _, link in chest_links(parse(scripts[number])[0])}
        for slot, chest in in_map.items():
            if slot in linked:
                placed.setdefault(chest, []).append(map_code(number))
    chests = {}
    for n in sorted(set(contents) | set(placed) | set(leftovers)):
        pairs, maps = contents.get(n, []), placed.get(n, [])
        dates = [rom.chapters[m] for m in maps if m in rom.chapters]
        chests[n] = Chest(n, chest_content(pairs, "fire"), chest_content(pairs, "bliz"), maps, leftovers.get(n, []),
                          min(dates) if dates else None)
    return chests


def chests_on(maps: set[str], chests: dict[int, Chest]) -> list[int]:
    return [c.number for c in chests.values() if c.fire and set(c.maps) & maps]


@dataclass
class Door:
    place: str
    target: str
    key: int
    behind: list[int]
    """Coffres des cartes atteintes après la porte sans revenir par place."""


def read_doors(rom: Rom, chests: dict[int, Chest]) -> list[Door]:
    return [Door(place, target, key, chests_on(reachable(target, rom.links, avoid=[place]), chests))
            for place, links in sorted(rom.links.items()) for target, key in links if key]


@dataclass
class Area:
    number: int
    region: int
    name: str
    """Nom japonais de développement (gmapbase) : la ROM n'a pas de nom anglais pour les zones (C24)."""
    arrivals: list[tuple[str, int]]
    scenes: list[int]
    chapter: int
    maps: dict[str, int]
    """Carte atteinte sans clé depuis une carte d'arrivée → chapitre (le plus tard de la zone et de l'étape)."""


def read_regions(rom: Rom) -> dict[int, tuple[str, list[int]]]:
    """Région → (nom japonais, scènes qui l'ouvrent sur la carte du Japon)."""
    names = read_area_names(rom.get("data_iz/logic/{lang}/gmapbase_01.dat"))
    return {n: (names[n], rom.openings[1].get(n, [])) for n in range(1, AREA_FILES)}


def read_areas(rom: Rom) -> dict[int, Area]:
    """Zones de la carte générale. Chapitre = 1re scène qui ajoute la zone ; sinon celui de sa région (Tokyo : dès le
    début). **Hypothèse** (C25)."""
    regions = read_regions(rom)
    areas = {}
    for region in regions:
        opened = [story_chapter(s) or CHAPTERS for s in regions[region][1]]
        default = 1 if region == 1 else min(opened, default=CHAPTERS)
        for number, name in read_area_names(rom.get(f"data_iz/logic/{{lang}}/gmapbase_{region + 1:02d}.dat")).items():
            if number not in rom.world_map:
                continue
            scenes = rom.openings[0].get(number, [])
            chapter = min((story_chapter(s) or CHAPTERS for s in scenes), default=default)
            maps: dict[str, int] = {}
            for arrival, step in rom.world_map[number]:
                for code in reachable(arrival, rom.links) if arrival in rom.links else {arrival}:
                    maps[code] = min(maps.get(code, AFTER_ENDING), max(chapter, step // 10_000))
            areas[number] = Area(number, region, name, rom.world_map[number], scenes, chapter, maps)
    return areas


def graph_chapters(rom: Rom, areas: dict[int, Area]) -> dict[str, int]:
    """Chapitre d'une carte par le graphe : le plus tôt des zones qui l'atteignent ; une carte derrière une porte à clé
    prend le chapitre de la porte ; « après la fin » pour les cartes クリア後 de SCRIPTINFOMAP.TXT (C25)."""
    chapters: dict[str, int] = {}
    for area in areas.values():
        for code, chapter in area.maps.items():
            chapters[code] = min(chapters.get(code, AFTER_ENDING), chapter)
    for place, links in sorted(rom.links.items()):
        for target, key in links:
            if key and place in chapters:
                for code in reachable(target, rom.links, avoid=[place]) - set(chapters):
                    chapters[code] = chapters[place]
    after = after_ending_maps(rom.get("data_iz/SCRIPTINFOMAP.TXT").decode("cp932"))
    return {code: AFTER_ENDING if code in after else chapter for code, chapter in chapters.items()}


@dataclass
class SecurityDoor:
    card: int
    scene: int
    place: str
    behind: list[int]


def read_security_doors(rom: Rom, chests: dict[int, Chest]) -> list[SecurityDoor]:
    """Portes de l'institut : une scène 22CCxxxx compte la carte (0x409D) ; le script du chapitre la lance sur une
    carte ; coffres ouverts par la carte = ceux qu'on atteint avec les cartes 1 à n, pas avec 1 à n − 1 (C22)."""
    def reach(cards: int) -> set[str]:
        blocked = [passage for card, passage in CARD_BARRIERS.items() if card > cards]
        return reachable(INSTITUTE_ENTRY, rom.links, blocked=blocked)
    doors = []
    for number in sorted(rom.eve):
        chapter = story_chapter(number)
        if chapter is None or number // 1_000_000 != STORY_SCENE:
            continue
        for kind, item in dict.fromkeys(item_operations(parse(rom.eve[number])[0])):
            if kind == "compte" and item in CARD_KEYS:
                start = STORY_CHAPTER_START * 1_000_000 + chapter * 10_000
                places = scene_maps(parse(rom.eve[start])[0], records(rom.evet.get(start, b"\0" * 4), 4))
                card = item - CARD_KEYS.start + 1
                doors.append(SecurityDoor(card, number, places.get(number, "?"),
                                          chests_on(reach(card) - reach(card - 1), chests)))
    return doors


@dataclass
class KeyItem:
    number: int
    sources: list[str] = field(default_factory=list)
    checks: list[str] = field(default_factory=list)
    removals: list[str] = field(default_factory=list)


def read_key_items(rom: Rom, chests: dict[int, Chest]) -> dict[int, KeyItem]:
    """Objets clés (catégorie 0x0C) : d'où ils viennent (coffre, don d'un script, boutique) et qui les vérifie."""
    keys = {n: KeyItem(n) for n, item in rom.items.items() if item.category == KEY_ITEM}
    for chest in chests.values():
        for content in dict.fromkeys([chest.fire, chest.bliz]):
            if content and content[0] in keys and chest.maps:
                keys[content[0]].sources.append(f"coffre {chest.number} (`{chest.maps[0]}`)")
    for number in sorted(rom.eve):
        for kind, item in dict.fromkeys(item_operations(parse(rom.eve[number])[0])):
            if item in keys:
                {"donne": keys[item].sources, "compte": keys[item].checks,
                 "retire": keys[item].removals}[kind].append(f"`{number}`")
    for name, places, items in rom.shops.values():
        for item in items:
            if item in keys:
                where = ", ".join(f"`{p}`" for p in places)
                keys[item].sources.append(f"boutique {name} ({where}), {rom.price(item)}")
    for door in read_doors(rom, chests):
        keys[door.key].checks.append(f"porte `{door.place}` → `{door.target}`")
    return keys


# --- Écriture de rom_names.md -------------------------------------------------------------------------------------


def md(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").replace("\\n", " ")


def table(header: Iterable[str], rows: Iterable[Iterable[object]]) -> list[str]:
    header = list(header)
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(md(str(cell)) for cell in row) + " |" for row in rows]
    return lines


def item_label(rom: Rom, item: int, quantity: int = 1) -> str:
    name = rom.items[item].name if item in rom.items else f"objet {item} ?"
    return f"{name} ×{quantity}" if quantity != 1 else name


def build_markdown(fire: Rom, bliz: Rom, fr: Rom | None) -> str:
    out = [
        "# Noms et nombres tirés des ROM d'Inazuma Eleven 2",
        "",
        "**Fichier produit par `research/scripts/extract_rom_data.py` : ne pas le modifier à la main.** Seuls des noms",
        "et des nombres y sont recopiés, avec leur source ; aucun fichier du jeu.",
        "",
        "ROM lues (SHA-1 vérifiés) : " + ", ".join(f"`{r.key}` `{EXPECTED_SHA1[r.key]}`" for r in (fire, bliz, fr) if r)
        + ". Noms anglais = Firestorm anglais (`BEEP`) ; noms français = Tempête de Feu (`BEEF`).",
        "",
    ]
    out += formats_section()
    out += items_section(fire, fr)
    out += chests_section(fire, fr)
    out += keys_section(fire)
    out += maps_section(fire, fr)
    out += matches_section(fire, fr)
    out += network_section(fire, fr)
    out += script_items_section(fire)
    out += chapters_section(fire)
    out += techniques_section(fire, fr)
    out += versions_section(fire, bliz)
    return "\n".join(out) + "\n"


def formats_section() -> list[str]:
    return ["## Formats", "", *table(["Fichier", "Format (IE2)"], [
        ("`data_iz/logic/<langue>/item.dat`", (f"fiches de {ITEM_SIZE} octets, n° = identifiant de l'objet ; nom sur 32 "
         "octets, catégorie à l'octet 33")),
        ("`data_iz/script/treasurebox.dat`", (f"u32 nombre de cases (1024) + 12 octets, puis cases de {TREASURE_SIZE} "
         "octets : 4 × (u16 objet, u16 quantité). Le coffre n° n lit la case n − 1 ; paire 0 sur Firestorm, paire 1 "
         "sur Blizzard si elle n'est pas vide (`IZ_TYPE`, C16)")),
        ("`data_iz/script/mrobj.pkh/.pkb`", ("paquet non compressé, un fichier par carte (n° = code de carte, C7) : u32 "
         f"nombre + 12 octets, puis fiches de {MAP_OBJECT_SIZE} octets ; octet 0 = n° dans la carte, octet 1 = type "
         f"({MAP_OBJECT_CHEST} = coffre), u32 n° de coffre à +0x28")),
        ("`data_iz/script/<langue>/mr_mbld.pkh/.pkb`", ("scripts SSD des cartes, paquet non compressé ; un coffre = boîte "
         "`0x4020` puis `0x4021 (4, n° dans la carte, 0, 1)`")),
        ("`data_iz/script/<langue>/eve.pkh/.pkb`, `evet`", ("scripts des événements (LZ10) et leurs textes ; texte = u16 "
         "n° d'instruction, u16 sorte, u16 taille, u16 rang, texte")),
        ("`data_iz/logic/<langue>/shop.dat`", (f"{SHOP_LIST} u16 par boutique (objets vendus, puis des zéros), dans "
         "l'ordre des lignes de `ShopName.dat` (cp932, ligne 0 = « ダミー »)")),
        ("porte (`mr_mbld`)", (f"`0x{OP_LINK:04X}` à {DOOR_ARGS} arguments : carte d'arrivée = texte, argument "
         f"n° {DOOR_KEY} = clé exigée (0 = aucune) ; sortie = `0x{OP_EXIT:04X}`, carte d'arrivée = texte")),
        ("`data_iz/logic/games.dat`", f"fiches de {GAME_SIZE} octets ; u16 n° 0 = équipe adverse"),
        ("`data_iz/logic/<langue>/team.pkh/.pkb`", (f"`.pkh` : u32 n° d'équipe dès `0x30` ; `.pkb` : fiches de "
         f"{TEAM_SIZE} octets, nom sur 32 octets")),
        ("`data_iz/logic/<langue>/command.dat` / `.STR`", (f"fiches de {COMMAND_SIZE} octets, u16 à l'octet 20 = case "
         f"du nom dans `command.STR` (cases de {COMMAND_TEXT_SLOT} octets)")),
        ("`data_iz/logic/<langue>/JinmyakuData.dat`", ("réseau : cases (joueurs et jalons), liens et "
         "consignes (format dans `read_network`, C88)")),
        ("scripts `2504xxxx` (arrivée sur une carte)", ("`0x4037 (1, « mrXXyYY_mn », nom du lieu, …)` : nom officiel "
         "affiché sur la mini-carte")),
        ("`data_iz/logic/<langue>/gmapbase_01–10.dat`", (f"128 noms japonais (cp932) de {AREA_RECORD} octets, n° = "
         "case ; `_01` = régions 1–9, `_02` … `_10` = zones de chaque région (n° 13 … 110)")),
        (f"`eve{WORLD_MAP_SCRIPT}` (carte générale)", (f"un cas `0x{OP_CASE:04X} (2, zone)` par zone, carte d'arrivée "
         f"= texte de `0x{OP_WARP:04X}`, choisie selon l'étape de l'histoire (variable {STORY_STEP})")),
        ("ouvertures (scripts `21CC0000`, `22CCxxxx`)", (f"drapeau k posé par `0x{OP_FLAGS:04X} (1, k, k)`, "
         "directement ou par une fonction locale : k = 1–9 ouvre la région k, k = 13–110 ajoute la zone k ; sans les "
         "fonctions de débogage (« ■dbg_ »)")),
        ("fonctions locales", ("`0x3001 (n, 0x20xx, paramètres…)` déclare la commande 0x20xx du script ; son n° change "
         "d'un script à l'autre : son rôle se lit dans son corps (C26)")),
    ]), ""]


def items_section(fire: Rom, fr: Rom | None) -> list[str]:
    counts = Counter(CATEGORIES.get(item.category, hex(item.category)) for item in fire.items.values())
    rows = []
    for number, item in fire.items.items():
        french = fr.items[number].name if fr and number in fr.items else ""
        rows.append((number, CATEGORIES.get(item.category, hex(item.category)), item.name, french))
    return ["## Objets", "", f"Source : `item.dat`. {len(fire.items)} objets nommés : "
            + ", ".join(f"{n} {k}" for k, n in counts.most_common()) + ".", "",
            *table(["N°", "Catégorie", "Nom (EN)", "Nom (FR)"], rows), ""]


def chapter_label(chapter: int | None) -> str:
    if chapter is None:
        return ""
    return "après la fin" if chapter == AFTER_ENDING else str(chapter)


def chests_section(fire: Rom, fr: Rom | None) -> list[str]:
    chests = read_chests(fire)
    placed = [c for c in chests.values() if c.maps and c.fire]
    unplaced = [c for c in chests.values() if not c.maps and c.fire]
    differ = [c for c in placed if c.fire != c.bliz]
    per_chapter = Counter(c.chapter for c in placed)
    rows = []
    for chest in placed:
        blizzard = item_label(fire, *chest.bliz) if chest.bliz and chest.bliz != chest.fire else ""
        if blizzard and blizzard == item_label(fire, *chest.fire):
            blizzard += f" (objet n° {chest.bliz[0]} ; Firestorm n° {chest.fire[0]})"
        places = ", ".join(f"`{m}` {fire.map_names.get(m, '')}".strip() for m in chest.maps)
        rows.append((chest.number, item_label(fire, *chest.fire), blizzard, places, region(chest.maps[0]),
                     chapter_label(chest.chapter)))
    others = [(c.number, item_label(fire, *c.fire) if c.fire else "(vide)",
               ", ".join(f"`{m}`" for m in c.maps + c.leftovers) or "aucune")
              for c in chests.values() if c not in placed]
    return ["## Coffres", "",
            (f"Sources : `treasurebox.dat`, `mrobj`, `mr_mbld`. **{len(placed)} coffres posés sur une carte** (fiche "
             "`mrobj` reliée à un `0x4021` du script de la carte). Contenu : la paire 0 de la case sur Firestorm, la "
             "paire 1 sur Blizzard si elle n'est pas vide (C16) : **" + str(len(differ)) + " coffres diffèrent** "
             "(colonne Blizzard)."), "",
            ("**Chapitre = hypothèse tirée des scripts** (C25) : le plus tôt des chapitres où ses cartes deviennent "
             "accessibles (section « Cartes »), à vérifier en jeu. Coffres par chapitre : "
             + ", ".join(f"{chapter_label(k)} → {n}" for k, n in sorted(per_chapter.items(), key=lambda x: x[0] or 0))
             + "."), "",
            *table(["Coffre", "Contenu", "Blizzard", "Cartes", "Région", "Chapitre"], rows), "",
            (f"### Coffres non posés ({len(others)})"), "",
            (f"{len(unplaced)} cases non vides ne sont posées par aucune carte : aucune fiche `mrobj`, aucun script "
             "(C18). Les cartes sans script (`mr01i01`, `mr01i28`, `mr06b01`, `mr08b02`) sont des restes : elles "
             "reprennent des coffres posés ailleurs ou vides."), "",
            *table(["Coffre", "Contenu (Firestorm)", "Fiches sans script"], others), ""]


def keys_section(fire: Rom) -> list[str]:
    chests = read_chests(fire)
    keys = read_key_items(fire, chests)

    def chest_list(numbers: list[int]) -> str:
        return ", ".join(f"{n} {item_label(fire, *chests[n].fire)}" for n in numbers) or "aucun"
    used = [k for k in keys.values() if k.sources or k.checks or k.removals]
    unused = [k for k in keys.values() if k not in used]
    no_source = [k for k in used if not k.sources]
    doors = read_doors(fire, chests)
    security = read_security_doors(fire, chests)
    shop_rows = [(n, name, ", ".join(f"`{p}`" for p in places), len(items),
                  ", ".join(fire.items[i].name for i in items if fire.items[i].category == KEY_ITEM))
                 for n, (name, places, items) in fire.shops.items()]
    return ["## Objets clés et portes", "",
            ("Sources : catégorie `0x0C` d'`item.dat`, coffres, commandes d'inventaire des scripts `eve` (C9), "
             "boutiques (`shop.dat`), portes des scripts de carte. Prix = u16 à l'octet 36 d'`item.dat` "
             "(**hypothèse**). Aucun objet clé n'est retiré à l'ouverture d'une porte."), "",
            f"### Objets clés utilisés ({len(used)})", "",
            *table(["N°", "Nom", "Obtenu", "Vérifié par", "Retiré par"],
                   [(k.number, fire.items[k.number].name, "<br>".join(k.sources) or "**rien trouvé**",
                     "<br>".join(k.checks), "<br>".join(k.removals)) for k in used]), "",
            ("Sans source trouvée dans la ROM : " + ", ".join(f"{k.number} {fire.items[k.number].name}"
                                                             for k in no_source) + " (C21)."), "",
            f"### Objets clés jamais utilisés ({len(unused)})", "",
            ("Ni donnés, ni vérifiés, ni vendus : restes d'IE1. **Ne pas en faire des objets du world.** "
             + ", ".join(f"{k.number} {fire.items[k.number].name}" for k in unused) + "."), "",
            f"### Portes fermées à clé ({len(doors)})", "",
            (f"`0x{OP_LINK:04X}` à {DOOR_ARGS} arguments dont le n° {DOOR_KEY} est un objet ; carte d'arrivée = texte "
             "de l'instruction. Derrière = coffres des cartes atteintes après la porte sans revenir en arrière."), "",
            *table(["Carte", "Vers", "Clé", "Derrière"],
                   [(f"`{d.place}` {fire.map_names.get(d.place, '')}", f"`{d.target}` {fire.map_names.get(d.target, '')}",
                     f"{d.key} {fire.items[d.key].name}", chest_list(d.behind)) for d in doors]), "",
            f"### Portes de sécurité de l'institut ({len(security)})", "",
            ("Une scène compte la carte ; sans elle : « It's not responding. » ; avec : « Security has been "
             f"deactivated. » et le bit `256 << (carte − 1)` de la variable `{SECURITY_FLAGS}`. Carte = celle où le "
             "script du chapitre lance la scène. **Derrière = hypothèse** (passages de `CARD_BARRIERS`, C22)."), "",
            *table(["Carte magnétique", "Scène", "Carte", "Ouvre (hypothèse)", "Derrière (hypothèse)"],
                   [(f"{s.card} {fire.items[CARD_KEYS.start + s.card - 1].name}", f"`{s.scene}`",
                     f"`{s.place}` {fire.map_names.get(s.place, '')}",
                     " → ".join(f"`{m}`" for m in CARD_BARRIERS[s.card]), chest_list(s.behind)) for s in security]),
            "",
            f"### Boutiques ({len(shop_rows)})", "",
            (f"`shop.dat` : {SHOP_LIST} u16 par boutique, dans l'ordre des lignes de `ShopName.dat` ; comptoir = "
             f"`0x{OP_LINK:04X} ({SHOP_LINK}, {SHOP_LINK_BASE} + n°, 0, 1)` d'un script de carte (le nom de la "
             "boutique correspond à celui de la carte). Sans comptoir dans les scripts de carte : ouverte autrement, "
             "pas encore cherché."), "",
            *table(["N°", "Nom", "Comptoir", "Objets", "Objets clés"], shop_rows), ""]


def scene_list(numbers: Iterable[int]) -> str:
    return ", ".join(f"`{n}`" for n in numbers)


def maps_section(fire: Rom, fr: Rom | None) -> list[str]:
    chests = read_chests(fire)
    per_map = Counter(m for c in chests.values() if c.fire for m in c.maps)
    areas, regions, graph = fire.areas, read_regions(fire), graph_chapters(fire, fire.areas)
    region_names = {a.region: region(a.arrivals[0][0]) for a in areas.values()}
    region_rows = [(n, name, region_names.get(n, ""), scene_list(opened),
                    chapter_label(min((story_chapter(s) or CHAPTERS for s in opened), default=None)))
                   for n, (name, opened) in regions.items()]
    area_rows = []
    for area in areas.values():
        arrivals = ", ".join(f"`{m}`" + (f" (étape ≥ {step})" if step else "") for m, step in area.arrivals)
        area_rows.append((area.number, area.region, area.name, fire.map_names.get(area.arrivals[0][0], ""), arrivals,
                          scene_list(area.scenes) or "aucune", chapter_label(area.chapter), len(area.maps),
                          len(chests_on(set(area.maps), chests)) or ""))
    zone_of: dict[str, list[int]] = {}
    for area in areas.values():
        for code in area.maps:
            zone_of.setdefault(code, []).append(area.number)
    codes = sorted(fire.map_scripts)
    rows = []
    for code in codes:
        links = ", ".join(dict.fromkeys(f"`{t}`" + (f" 🔑{k}" if k else "") for t, k in fire.links[code]))
        rows.append((f"`{code}`", region(code), fire.map_names.get(code, ""),
                     fr.map_names.get(code, "") if fr else "", ", ".join(map(str, zone_of.get(code, []))),
                     chapter_label(graph.get(code)), chapter_label(fire.map_chapters.get(code)),
                     per_map.get(code, ""), links))
    targets = {t for links in fire.links.values() for t, _ in links}
    missing = sorted(targets - set(codes))
    lonely = [c for c in codes if c not in graph]
    return ["## Cartes", "",
            ("Sources : `logic/<langue>/gmapbase_01–10.dat` (noms japonais des régions et des zones), script de la "
             f"carte générale `eve{WORLD_MAP_SCRIPT}` (carte d'arrivée de chaque zone), scripts `21CC0000` / `22CCxxxx` (ouvertures, "
             "C24–C26), scripts de carte `mr_mbld` (liens). La ROM n'a **pas de nom anglais** pour les régions et les "
             "zones (images) : nom de région = traduction de Claude (`REGIONS`) ; pour une zone, on donne le nom "
             "officiel de sa 1re carte d'arrivée."), "",
            "### Régions (carte du Japon)", "",
            "Ouverte par le drapeau k (`0x4054 (1, k, k)`, C26). Tokyo est ouverte dès le début (`eve21010000`).", "",
            *table(["N°", "Nom (JP)", "Région", "Ouverte par", "Chapitre"], region_rows), "",
            "### Zones de la carte générale", "",
            ("Une zone = un point de la carte de sa région. **Chapitre (hypothèse, C25)** : 1re scène qui pose son "
             "drapeau (C26), sinon celui de sa région (Tokyo : dès le début). La carte d'arrivée change avec l'étape de "
             f"l'histoire (variable {STORY_STEP})."), "",
            *table(["Zone", "Région", "Nom (JP)", "1re arrivée (EN)", "Cartes d'arrivée", "Ajoutée par", "Chapitre", "Cartes atteintes",
                    "Coffres"], area_rows), "",
            "### Graphe des cartes", "",
            (f"{len(codes)} cartes ont un script. Noms officiels de la mini-carte (scripts d'arrivée `2504xxxx`, "
             f"`0x4037`) : {sum(c in fire.map_names for c in codes)} cartes nommées. Liens = sorties `0x4027` et portes "
             "`0x4021` (🔑 = clé exigée). **Chapitre (graphe)** = la plus tôt des zones qui atteignent la carte sans "
             "clé, ou chapitre de la porte à clé ; « après la fin » pour les cartes « クリア後 » de "
             "`SCRIPTINFOMAP.TXT`. **Chapitre (C17)** = l'ancienne estimation par les mentions des scènes, gardée pour "
             "les cartes que le graphe n'atteint pas. Le chapitre des coffres prend le graphe, sinon C17."), "",
            *table(["Carte", "Région", "Nom (EN)", "Nom (FR)", "Zones", "Chapitre (graphe)", "Chapitre (C17)",
                    "Coffres", "Liens"], rows), "",
            (f"**Cartes non atteintes par le graphe ({len(lonely)})** : " + ", ".join(f"`{c}`" for c in lonely)
             + ". On y entre par l'histoire, par un mécanisme pas encore trouvé (le phare d'Okinawa, le centre "
             "d'entraînement), ou ce sont des restes."), "",
            (f"**Liens vers des cartes sans script ({len(missing)})** : " + ", ".join(f"`{c}`" for c in missing)
             + " (restes d'IE1, ou sortie vers la carte générale pour `mr00b01`)."), ""]


def matches_section(fire: Rom, fr: Rom | None) -> list[str]:
    matches = read_matches(fire.get("data_iz/logic/games.dat"))
    groups = Counter(match_group(n) for n in matches)
    rows = [(n, team, fire.teams.get(team, "?"), fr.teams.get(team, "") if fr else "", match_group(n))
            for n, team in matches.items()]
    return ["## Matchs", "", f"Source : `games.dat`, noms dans `team.pkb`. {len(matches)} fiches : "
            + ", ".join(f"{n} {k}" for k, n in groups.items()) + ". Groupes d'après l'ordre des fiches (C10).", "",
            *table(["Fiche", "Équipe", "Nom (EN)", "Nom (FR)", "Groupe"], rows), ""]


def network_section(fire: Rom, fr: Rom | None) -> list[str]:
    nodes, links, objectives = fire.network
    fr_nodes, _, fr_objectives = fr.network if fr else ([], [], [])
    fr_title = {n.index: n.title for n in fr_nodes}
    fr_obj = dict(fr_objectives)
    kinds = {0: "recrue", 2: "fin de chapitre"}
    titled = [n for n in nodes if n.kind is not None]
    rows = [(kinds[n.kind], n.value, n.title, fr_title.get(n.index, "")) for n in titled]
    count = Counter(kinds[n.kind] for n in titled)
    return ["## Réseau (`JinmyakuData.dat`)", "", (f"{len(nodes)} cases, {len(links)} liens ; jalons : "
            f"{count['recrue']} recrues et {count['fin de chapitre']} fins de chapitre ; {len(objectives)} "
            "consignes."), "",
            *table(["Sorte", "N°", "Titre (EN)", "Titre (FR)"], rows), "", "Consignes :", "",
            *table(["N°", "Consigne (EN)", "Consigne (FR)"], [(n, t, fr_obj.get(n, "")) for n, t in objectives]), "",
            *recruit_section(fire)]


def recruit_section(fire: Rom) -> list[str]:
    nodes, links, objectives = fire.network
    graph = graph_chapters(fire, fire.areas)
    text = dict(objectives)
    neighbours: dict[int, list[int]] = {}
    for a, b in links:
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
    rows = []
    for node in nodes[1:]:  # case 0 : Mark, le point de départ
        if not node.player:
            continue
        record, name = fire.players[node.player]
        code = recruit_map(records(fire.evet.get(RECRUIT_SCRIPT + node.player, b"\0" * 4), 4))
        chapter = graph.get(code, "")
        rank = fire.search_ranks.get(node.player, 0)
        if node.kind is None:
            condition = "" if node.objective == 8 else f"{text[node.objective]} ({node.value})"
            way, cost = "carte", node.cost
        else:
            way, cost = "recherche", scout_price(fire.get("data_iz/logic/ScoutData.dat"), rank)[1]
            if rank in LOCAL_RANKS:
                teams = [team for team, members in fire.team_members.items() if node.player in members]
                condition = "avoir affronté : " + " / ".join(teams)
            else:
                condition = f"niveau d'équipe ≥ {rank}"
        rows.append((node.index, name, node.player, record, way, cost, condition, f"`{code}`",
                     fire.map_names.get(code, ""), "après la fin" if chapter == AFTER_ENDING else chapter,
                     ", ".join(map(str, sorted(neighbours.get(node.index, []))))))
    return ["### Recrues du réseau", "",
            ("« carte » : case à recruter par la carte du réseau (contre des points d'amitié) ; « recherche » : jalon "
             "« X joined », le joueur vient par la recherche du vidéophone (C91). Fiche = n° du bit « a rejoint » "
             "(`ram_map.md`). Chapitre = celui de la carte (C25), **hypothèse**."), "",
            *table(["Case", "Joueur", "N°", "Fiche", "Voie", "Coût", "Condition", "Carte", "Lieu", "Chapitre",
                    "Voisines"], rows), ""]


def script_items_section(fire: Rom) -> list[str]:
    rows = []
    for number in sorted(fire.eve):
        operations = item_operations(parse(fire.eve[number])[0])
        chapter = story_chapter(number)
        for kind, item in dict.fromkeys(operations):
            category = fire.items[item].category if item in fire.items else None
            if kind == "donne" and number // 1000000 in (21, 29) and category in (0x0E, 0x11, 0x15, 0x17):
                continue  # débuts de chapitre et scripts de débogage : maillot, gants et formations de départ
            rows.append((number, chapter or "", kind, item, item_label(fire, item)))
    return ["## Objets dans les scripts d'événements", "",
            ("Commandes `0x404B` (donne), `0x409D` (compte), `0x40A5` (retire), directement ou par une fonction locale "
            "(C9). Sans les maillots, gants et formations redonnés à chaque début de chapitre (`21CC0000`) et par les "
            "scripts de débogage (`2901xxxx`). Chapitre = celui d'une scène `22CCxxxx`."), "",
            *table(["Script", "Chapitre", "Action", "Objet", "Nom"], rows), ""]


def chapters_section(fire: Rom) -> list[str]:
    text = fire.get("data_iz/DEBUG_SCRIPT_LIST.txt").decode("shift_jis", "replace")
    scenes: Counter[int] = Counter()
    chapter = 0
    for line in text.splitlines():
        found = re.search(r"-chap(\d+)-", line)
        if found:
            chapter = int(found.group(1))
        elif re.fullmatch(r"\d{8}", line.strip()) and chapter:
            scenes[chapter] += 1
    return ["## Chapitres", "", "Source : `DEBUG_SCRIPT_LIST.txt` (scènes) et `EVENTINFO.TXT` (début = `21CC0000`).", "",
            *table(["Chapitre", "Script de début", "Scènes"],
                   [(c, f"eve{21000000 + c * 10000}", n) for c, n in sorted(scenes.items())]), ""]


def techniques_section(fire: Rom, fr: Rom | None) -> list[str]:
    rows = [(n, name, fr.techniques.get(n, "") if fr else "") for n, name in fire.techniques.items()]
    return ["## Techniques", "", f"Source : `command.dat` / `command.STR`. {len(rows)} noms.", "",
            *table(["N°", "Nom (EN)", "Nom (FR)"], rows), ""]


def versions_section(fire: Rom, bliz: Rom) -> list[str]:
    a, b = fire.all_files(), bliz.all_files()
    changed = sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))
    out = ["## Différences entre Firestorm et Blizzard", "",
           (f"Comparaison de Firestorm anglais et Blizzard anglais (C2, C11). {len(a)} / {len(b)} fichiers ; "
           f"{len(changed)} diffèrent :"), ""]
    groups = Counter(re.sub(r"\d+", "N", p) for p in changed)
    out += [f"- `{pattern}`" + (f" ({n} fichiers)" if n > 1 else "") for pattern, n in sorted(groups.items())]
    out += ["", "Fichiers propres à chaque version (présents dans les deux ROM, choisis par `IZ_TYPE`) :", ""]
    rows = []
    for name, (path_f, path_b) in VERSION_FILES.items():
        data_f, data_b = fire.get(path_f), fire.get(path_b)
        if data_f == data_b:
            rows.append((name, "identiques", ""))
            continue
        strings_f = {m.group().decode() for m in re.finditer(rb"[ -~]{4,}", data_f)}
        strings_b = {m.group().decode() for m in re.finditer(rb"[ -~]{4,}", data_b)}
        detail = ""
        if strings_f != strings_b:
            detail = f"textes : {', '.join(sorted(strings_f - strings_b))} (F) / {', '.join(sorted(strings_b - strings_f))} (B)"
        elif name == "rpgencount":
            diffs = u16_differences(data_f, data_b)
            detail = f"{len(diffs)} équipes de rencontre changent : " + "; ".join(
                f"{fire.teams.get(x, x)} / {fire.teams.get(y, y)}" for _, x, y in diffs)
        else:
            detail = "u16 (position : F / B) : " + ", ".join(
                f"{i:#x} : {x} / {y}" for i, x, y in u16_differences(data_f, data_b))
        rows.append((name, f"{sum(x != y for x, y in zip(data_f, data_b))} octets diffèrent", detail))
    out += table(["Données", "F / B", "Détail (Firestorm / Blizzard)"], rows)
    arm9_f = bytes(ndspy.code.MainCodeFile(fire.rom.arm9, 0x02000000).save(compress=False))
    arm9_b = bytes(ndspy.code.MainCodeFile(bliz.rom.arm9, 0x02000000).save(compress=False))
    runs = byte_runs(arm9_f[SECURE_AREA:], arm9_b[SECURE_AREA:])
    runs = [(start + SECURE_AREA, length) for start, length in runs]
    out += ["", "Code : les 2 premiers Ko de l'ARM9 (zone sécurisée de la cartouche, chiffrée avec le code du jeu) "
            f"diffèrent forcément ; après elle, ARM9 décompressé : {len(runs)} plages différentes ("
            + ", ".join(f"`{0x02000000 + s:#010x}` {n} o." for s, n in runs) + ")."]
    overlays_f, overlays_b = fire.rom.loadArm9Overlays(), bliz.rom.loadArm9Overlays()
    for index in sorted(overlays_f):
        data_f = bytes(overlays_f[index].save(compress=False))
        data_b = bytes(overlays_b[index].save(compress=False))
        if data_f != data_b:
            runs = byte_runs(data_f, data_b)
            out.append(f"Overlay {index} (`{overlays_f[index].ramAddress:#010x}`) : {len(runs)} plages ("
                       + ", ".join(f"`{overlays_f[index].ramAddress + s:#010x}` {n} o." for s, n in runs) + ").")
    return [*out, ""]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO / "research" / "rom_names.md")
    parser.add_argument("--no-fr", action="store_true", help="sans les noms français")
    args = parser.parse_args()
    fire, bliz = load("fire_en"), load("bliz_en")
    fr = None if args.no_fr else load("fire_fr")
    args.out.write_text(build_markdown(fire, bliz, fr), encoding="utf-8")
    print(f"{args.out} écrit", file=sys.stderr)


if __name__ == "__main__":
    main()
