"""Lecture des scripts SSD d'Inazuma Eleven 2 (événements, matchs, cartes).

Paquets `.pkh` / `.pkb` (ex. `script/eve.pkh`) : en-tête « PackNum 20080626 », puis dès 0x30 des entrées de
12 octets (u32 numéro du script, u32 position dans le `.pkb`, u32 taille) ; chaque script est compressé en LZ10.
Les scripts de carte (`script/fr/mrXXyYY.mbld` / `.mdjd`) sont des SSD non compressés.

Un SSD : en-tête de 0x20 octets (« SSD\\0 », u16 1, u16 3, u32 taille du fichier, u32 ?, u32 taille du code à
+0x10, u32 ?), puis des instructions :
    u16 numéro (1, 2, 3…), u16 taille totale, u16 opcode, u8 nombre d'arguments, u8 ?,
    types des arguments (4 bits chacun, sur un multiple de 4 octets), puis un s32 par argument.
Types vus : 1 = constante, 2 = nombre à virgule fixe, 3 = texte (n° de texte), 4 = n° d'instruction (saut),
5 = variable locale ou paramètre, 6 = variable globale.
Après le code, les scripts de carte rangent leurs textes : u16 n° d'instruction, u16 ?, u32 taille, texte.
Les textes des événements sont dans un paquet à part (`script/fr/evet`), même forme d'enregistrement après un u32.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

import ndspy.lz10

PACK_ENTRIES = 0x30
SSD_HEADER = 0x20


@dataclass(frozen=True)
class Instruction:
    number: int
    opcode: int
    types: tuple[int, ...]
    args: tuple[int, ...]


def read_pack(header: bytes, body: bytes) -> dict[int, bytes]:
    """N° de script → contenu décompressé."""
    scripts = {}
    for k in range((len(header) - PACK_ENTRIES) // 12):
        number, offset, size = struct.unpack_from("<III", header, PACK_ENTRIES + k * 12)
        if size:
            scripts[number] = ndspy.lz10.decompress(body[offset:offset + size])
    return scripts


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
        number, _, size = struct.unpack_from("<HHI", data, i)
        if size < 8 or i + size > len(data):
            break
        out.setdefault(number, []).append(data[i + 8:i + size].split(b"\0", 1)[0])
        i += size
    return out
