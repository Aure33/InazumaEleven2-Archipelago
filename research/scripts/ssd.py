"""Lecture des scripts SSD d'Inazuma Eleven 2 (événements, matchs, cartes).

Paquets `.pkh` / `.pkb` (ex. `script/en/eve.pkh`) : en-tête « PackNum 20080626 », puis dès 0x30 des entrées de
12 octets (u32 numéro du script, u32 position dans le `.pkb`, u32 taille). Les scripts d'événements (`eve`, `evet`,
`mch`) sont compressés en LZ10 (`read_pack`) ; les paquets des cartes (`script/en/mr_mbld`, `mr_mdjd`,
`script/mrobj`) ne le sont pas (`read_raw_pack`), et leur numéro est le code de la carte (`map_code`, IE2 C7).

Un SSD : en-tête de 0x20 octets (« SSD\\0 », u16 1, u16 3, u32 taille du fichier, u32 ?, u32 taille du code à
+0x10, u32 ?), puis des instructions :
    u16 numéro (1, 2, 3…), u16 taille totale, u16 opcode, u8 nombre d'arguments, u8 ?,
    types des arguments (4 bits chacun, sur un multiple de 4 octets), puis un s32 par argument.
Types vus : 1 = constante, 2 = nombre à virgule fixe, 3 = texte (n° de texte), 4 = n° d'instruction (saut),
5 = variable locale ou paramètre, 6 = variable globale.
Après le code, les scripts de carte rangent leurs textes : u16 n° d'instruction, u16 sorte, u16 taille, u16 rang du
texte dans l'instruction, texte (IE1 : la taille était lue sur 4 octets, le rang y valait toujours 0).
Les textes des événements sont dans un paquet à part (`script/en/evet`), même forme d'enregistrement après un u32.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

import ndspy.lz10

BASE36 = "0123456789abcdefghijklmnopqrstuvwxyz"

PACK_ENTRIES = 0x30
SSD_HEADER = 0x20


@dataclass(frozen=True)
class Instruction:
    number: int
    opcode: int
    types: tuple[int, ...]
    args: tuple[int, ...]


PACK_PADDING = 0xFFFFFFFF
"""Entrée de bourrage en fin de `.pkh` (vue dans `script/fr/eve.pkh`) : n°, position et taille valent 0xFFFFFFFF."""


def read_pack(header: bytes, body: bytes) -> dict[int, bytes]:
    """N° de script → contenu décompressé."""
    scripts = {}
    for k in range((len(header) - PACK_ENTRIES) // 12):
        number, offset, size = struct.unpack_from("<III", header, PACK_ENTRIES + k * 12)
        if size and number != PACK_PADDING:
            scripts[number] = ndspy.lz10.decompress(body[offset:offset + size])
    return scripts


def read_raw_pack(header: bytes, body: bytes) -> dict[int, bytes]:
    """N° → contenu, pour les paquets non compressés (cartes)."""
    entries = {}
    for k in range((len(header) - PACK_ENTRIES) // 12):
        number, offset, size = struct.unpack_from("<III", header, PACK_ENTRIES + k * 12)
        if size and number != PACK_PADDING:
            entries[number] = body[offset:offset + size]
    return entries


def map_code(number: int) -> str:
    """N° d'une carte dans un paquet → son code : (XX × 36 + lettre en base 36) × 100 + YY ; 4707 → « mr01b07 »."""
    prefix, room = divmod(number, 100)
    area, letter = divmod(prefix, 36)
    return f"mr{area:02d}{BASE36[letter]}{room:02d}"


def map_number(code: str) -> int:
    """Inverse de `map_code` : « mr01b07 » → 4707."""
    return (int(code[2:4]) * 36 + BASE36.index(code[4])) * 100 + int(code[5:7])


def parse(data: bytes) -> tuple[list[Instruction], int]:
    """Instructions d'un SSD et position de la fin du code."""
    out = []
    i = SSD_HEADER
    code_end = SSD_HEADER + struct.unpack_from("<I", data, 0x10)[0]
    if not SSD_HEADER <= code_end <= len(data):
        code_end = len(data)
    while i + 8 <= code_end:
        number, size, opcode, argc, _ = struct.unpack_from("<HHHBB", data, i)
        if number == 0 or size < 8 or i + size > code_end:
            break
        types_size = (argc + 7) // 8 * 4
        types = tuple((data[i + 8 + k // 2] >> (4 * (k % 2))) & 0xF for k in range(argc))
        start = i + 8 + types_size
        args = struct.unpack_from(f"<{(size - 8 - types_size) // 4}i", data, start) if size > 8 + types_size else ()
        out.append(Instruction(number, opcode, types, tuple(args)))
        i += size
    return out, i


def records(data: bytes, start: int) -> dict[int, list[bytes]]:
    """Textes rangés après le code (ou après le u32 d'un fichier de textes) : n° d'instruction → textes."""
    out: dict[int, list[bytes]] = {}
    i = start
    while i + 8 <= len(data):
        number, _, size = struct.unpack_from("<HHH", data, i)
        if size < 8 or i + size > len(data):
            break
        out.setdefault(number, []).append(data[i + 8:i + size].split(b"\0", 1)[0])
        i += size
    return out
