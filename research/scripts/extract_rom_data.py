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
OP_MINIMAP = 0x4037  # forme longue : (1, texte fichier « mrXXyYY_mn », texte nom du lieu, …)
MINIMAP_ARGS = 8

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
    """N° de coffre → [(objet, quantité)…] des cases non vides."""
    count = struct.unpack_from("<I", data, 0)[0]
    chests = {}
    for i in range(count):
        words = struct.unpack_from("<8H", data, TREASURE_HEADER + i * TREASURE_SIZE)
        content = [(words[k], words[k + 1]) for k in range(0, 8, 2) if words[k]]
        if content:
            chests[i + 1] = content
    return chests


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


_TEXT = re.compile(rb"[\x20-\x7e\xb1-\xcf]{4,}")


def read_network(data: bytes) -> tuple[list[tuple[int, int, str]], list[tuple[int, str]]]:
    """Réseau (`JinmyakuData.dat`) : titres (sorte, n°, texte) et consignes (n°, texte).

    Un titre = u16 sorte (0 recrue, 2 fin de chapitre), u16 n°, u16 longueur, texte ; il termine un nœud de la carte
    du réseau (positions et liens avant, pas encore décodés). Les consignes, en fin de fichier, sont des
    enregistrements u8 n°, u8 longueur, texte (IE1 : même forme).
    """
    titles = []
    end = len(data)
    i = 6
    while i < len(data) - 2:
        length = struct.unpack_from("<H", data, i)[0]
        body = data[i + 2:i + 2 + length]
        if 8 <= length <= 80 and _TEXT.fullmatch(body.rstrip(b"\0")) and len(body.rstrip(b"\0")) >= length - 1:
            kind, number = struct.unpack_from("<HH", data, i - 4)
            if kind in (0, 2):
                titles.append((kind, number, decode(body)))
                i += 2 + length
                continue
        if data[i:i + 1] and _objectives_at(data, i):
            end = i
            break
        i += 1
    objectives = []
    i = end
    while i + 2 <= len(data) and data[i + 1]:
        objectives.append((data[i], decode(data[i + 2:i + 2 + data[i + 1]])))
        i += 2 + data[i + 1]
    return titles, objectives


def _objectives_at(data: bytes, pos: int) -> bool:
    """Trois consignes de suite (u8 n°, u8 longueur, texte) commencent ici."""
    for _ in range(3):
        if pos + 2 > len(data):
            return False
        length = data[pos + 1]
        body = data[pos + 2:pos + 2 + length]
        if length < 8 or len(body) < length or not _TEXT.fullmatch(body):
            return False
        pos += 2 + length
    return True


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
            if re.fullmatch(r"mr\d\d[a-z]\d\d_mn", file_name):
                names.setdefault(file_name[:7], decode(found[1]))
    return names


def story_chapter(script: int) -> int | None:
    """Chapitre d'une scène de l'histoire 22CCxxxx (liste de DEBUG_SCRIPT_LIST.txt) ; début de chapitre 21CC0000."""
    prefix, chapter = divmod(script // 10000, 100)
    return chapter if prefix in (21, 22) and 1 <= chapter <= 11 else None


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
    def network(self) -> tuple[list[tuple[int, int, str]], list[tuple[int, str]]]:
        return read_network(self.get("data_iz/logic/{lang}/JinmyakuData.dat"))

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
    content: list[tuple[int, int]]
    maps: list[str]


def read_chests(rom: Rom) -> dict[int, Chest]:
    """Tous les coffres non vides, avec les cartes qui les posent (fiche mrobj reliée à un 0x4021 du script de la
    carte ; une fiche sans script de carte compte aussi)."""
    contents = read_treasure(rom.get("data_iz/script/treasurebox.dat"))
    scripts = rom.raw_pack("{lang}/mr_mbld")
    placed: dict[int, list[str]] = {}
    for number, data in sorted(rom.raw_pack("mrobj").items()):
        in_map = read_map_objects(data)
        code = parse(scripts[number])[0] if number in scripts else []
        linked = {link.args[1] for _, link in chest_links(code)}
        for slot, chest in in_map.items():
            if slot in linked or not code:
                placed.setdefault(chest, []).append(map_code(number))
    return {n: Chest(n, contents.get(n, []), placed.get(n, [])) for n in sorted(set(contents) | set(placed))}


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


def region(code: str) -> str:
    return REGIONS.get(int(code[2:4]), "?")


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
         "octets : 4 × (u16 objet, u16 quantité). Le coffre n° n lit la case n − 1")),
        ("`data_iz/script/mrobj.pkh/.pkb`", ("paquet non compressé, un fichier par carte (n° = code de carte, C7) : u32 "
         f"nombre + 12 octets, puis fiches de {MAP_OBJECT_SIZE} octets ; octet 0 = n° dans la carte, octet 1 = type "
         f"({MAP_OBJECT_CHEST} = coffre), u32 n° de coffre à +0x28")),
        ("`data_iz/script/<langue>/mr_mbld.pkh/.pkb`", ("scripts SSD des cartes, paquet non compressé ; un coffre = boîte "
         "`0x4020` puis `0x4021 (4, n° dans la carte, 0, 1)`")),
        ("`data_iz/script/<langue>/eve.pkh/.pkb`, `evet`", ("scripts des événements (LZ10) et leurs textes ; texte = u16 "
         "n° d'instruction, u16 sorte, u16 taille, u16 rang, texte")),
        ("`data_iz/logic/games.dat`", f"fiches de {GAME_SIZE} octets ; u16 n° 0 = équipe adverse"),
        ("`data_iz/logic/<langue>/team.pkh/.pkb`", (f"`.pkh` : u32 n° d'équipe dès `0x30` ; `.pkb` : fiches de "
         f"{TEAM_SIZE} octets, nom sur 32 octets")),
        ("`data_iz/logic/<langue>/command.dat` / `.STR`", (f"fiches de {COMMAND_SIZE} octets, u16 à l'octet 20 = case "
         f"du nom dans `command.STR` (cases de {COMMAND_TEXT_SLOT} octets)")),
        ("`data_iz/logic/<langue>/JinmyakuData.dat`", ("réseau : nœuds terminés par u16 sorte (0 recrue, 2 fin de "
         "chapitre), u16 n°, u16 longueur, titre ; puis consignes u8 n°, u8 longueur, texte")),
        ("scripts `2504xxxx` (arrivée sur une carte)", ("`0x4037 (1, « mrXXyYY_mn », nom du lieu, …)` : nom officiel "
         "affiché sur la mini-carte")),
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


def chests_section(fire: Rom, fr: Rom | None) -> list[str]:
    chests = read_chests(fire)
    full = [c for c in chests.values() if c.content]
    on_maps = [c for c in full if c.maps]
    rows = []
    for chest in chests.values():
        content = ", ".join(item_label(fire, item, quantity) for item, quantity in chest.content) or "(vide)"
        places = ", ".join(f"`{m}` {fire.map_names.get(m, '')}".strip() for m in chest.maps) or "aucune carte connue"
        rows.append((chest.number, content, places, region(chest.maps[0]) if chest.maps else ""))
    return ["## Coffres", "",
            (f"Sources : `treasurebox.dat`, `mrobj`, `mr_mbld`. **{len(full)} coffres non vides**, dont **{len(on_maps)} "
            f"posés sur une carte** ; {len(full) - len(on_maps)} sans carte connue ; "
            f"{len([c for c in chests.values() if not c.content])} posés mais vides. Le chapitre d'apparition n'est pas "
            "dans le script de carte (C8) : il viendra de l'accès à la carte (issue #7)."), "",
            *table(["Coffre", "Contenu", "Cartes", "Région"], rows), ""]


def maps_section(fire: Rom, fr: Rom | None) -> list[str]:
    chests = read_chests(fire)
    per_map = Counter(m for c in chests.values() if c.content for m in c.maps)
    rows = [(f"`{code}`", region(code), name, fr.map_names.get(code, "") if fr else "", per_map.get(code, ""))
            for code, name in sorted(fire.map_names.items())]
    unnamed = sorted(set(per_map) - set(fire.map_names))
    return ["## Cartes", "", f"Noms officiels de la mini-carte (scripts d'arrivée `2504xxxx`, `0x4037`). "
            f"{len(fire.map_names)} cartes nommées. Cartes à coffres sans nom : "
            + (", ".join(f"`{m}`" for m in unnamed) or "aucune") + ".", "",
            *table(["Carte", "Région", "Nom (EN)", "Nom (FR)", "Coffres"], rows), ""]


def matches_section(fire: Rom, fr: Rom | None) -> list[str]:
    matches = read_matches(fire.get("data_iz/logic/games.dat"))
    groups = Counter(match_group(n) for n in matches)
    rows = [(n, team, fire.teams.get(team, "?"), fr.teams.get(team, "") if fr else "", match_group(n))
            for n, team in matches.items()]
    return ["## Matchs", "", f"Source : `games.dat`, noms dans `team.pkb`. {len(matches)} fiches : "
            + ", ".join(f"{n} {k}" for k, n in groups.items()) + ". Groupes d'après l'ordre des fiches (C10).", "",
            *table(["Fiche", "Équipe", "Nom (EN)", "Nom (FR)", "Groupe"], rows), ""]


def network_section(fire: Rom, fr: Rom | None) -> list[str]:
    titles, objectives = fire.network
    fr_titles, fr_objectives = fr.network if fr else ([], [])
    fr_title = {(k, n): t for k, n, t in fr_titles}
    fr_obj = dict(fr_objectives)
    kinds = {0: "recrue", 2: "fin de chapitre"}
    rows = [(kinds[k], n, t, fr_title.get((k, n), "")) for k, n, t in titles]
    count = Counter(kinds[k] for k, _, _ in titles)
    return ["## Réseau (`JinmyakuData.dat`)", "", (f"{count['recrue']} recrues et {count['fin de chapitre']} fins de "
            f"chapitre ; {len(objectives)} consignes."), "",
            *table(["Sorte", "N°", "Titre (EN)", "Titre (FR)"], rows), "", "Consignes :", "",
            *table(["N°", "Consigne (EN)", "Consigne (FR)"], [(n, t, fr_obj.get(n, "")) for n, t in objectives]), ""]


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
