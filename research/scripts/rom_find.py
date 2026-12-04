"""Recherches dans la ROM : textes, scripts d'événements, code ARM. Reprise d'IE1, chemins d'IE2 (paquets de
`script/<langue>/`). ROM et langue choisies par IE2_ROM (paths.py).

    research/.venv/bin/python research/scripts/rom_find.py text "<texte>"         # fichiers, LZ10 et paquets .pkh
    research/.venv/bin/python research/scripts/rom_find.py event <n°>             # code d'un script eve, avec ses textes
    research/.venv/bin/python research/scripts/rom_find.py texts <n°>             # textes d'un script (evet)
    research/.venv/bin/python research/scripts/rom_find.py opcode <hex>...        # scripts qui utilisent ces instructions
    research/.venv/bin/python research/scripts/rom_find.py arm <adresse> <nombre> [overlay]   # désassemblage ARM
    research/.venv/bin/python research/scripts/rom_find.py callers <adresse>...   # BL vers ces adresses, mots égaux

Les textes sont décodés par rom_text.decode ; un texte d'événement est rangé sous le n° de l'instruction qui l'affiche.
"""
from __future__ import annotations

import struct
import sys
from collections.abc import Iterator
from functools import cache

import ndspy.code
import ndspy.lz10
import ndspy.rom
from paths import LANG, ROM
from rom_text import decode
from ssd import parse, read_pack, read_raw_pack, records


@cache
def rom() -> ndspy.rom.NintendoDSRom:
    return ndspy.rom.NintendoDSRom(ROM.read_bytes())


@cache
def pack(name: str) -> dict[int, bytes]:
    return read_pack(rom().getFileByName(f"data_iz/script/{name}.pkh"), rom().getFileByName(f"data_iz/script/{name}.pkb"))


def blobs() -> Iterator[tuple[str, bytes]]:
    """Chaque fichier, sa version LZ10 décompressée, et chaque entrée des paquets .pkh."""
    for fid, data in enumerate(rom().files):
        name = rom().filenames.filenameOf(fid) or f"#{fid}"
        yield name, data
        try:
            yield f"{name} (lz10)", ndspy.lz10.decompress(data)
        except Exception:  # noqa: BLE001, S110 - la plupart des fichiers ne sont pas compressés
            pass
        if name.endswith(".pkh"):
            body = rom().getFileByName(name[:-1] + "b")
            try:
                entries = read_pack(data, body)
            except Exception:  # noqa: BLE001 - paquet non compressé (cartes) ou d'un autre format
                entries = read_raw_pack(data, body) if data.startswith(b"PackNum") else {}
            for number, content in entries.items():
                yield f"{name}#{number}", content


def code_blobs() -> Iterator[tuple[str, int, bytes]]:
    yield "arm9", 0x02000000, ndspy.code.MainCodeFile(rom().arm9, 0x02000000).save(compress=False)
    for index, overlay in rom().loadArm9Overlays().items():
        yield f"ov{index}", overlay.ramAddress, overlay.data


def event_texts(number: int) -> dict[int, list[str]]:
    evet = pack(f"{LANG}/evet")
    if number not in evet:
        return {}
    return {k: [decode(x) for x in v] for k, v in records(evet[number], 4).items()}


def show_event(number: int) -> None:
    code, _ = parse(pack(f"{LANG}/eve")[number])
    texts = event_texts(number)
    for ins in code:
        args = " ".join(f"{t}:{v}" for t, v in zip(ins.types, ins.args))
        said = " | ".join(texts.get(ins.number, []))
        print(f"{ins.number} {ins.opcode:#06x} {args}" + (f"  « {said[:160]} »" if said else ""))


def disassemble(address: int, count: int, overlay: int | None) -> None:
    from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs
    for name, base, data in code_blobs():
        if overlay is not None and name != f"ov{overlay}":
            continue
        if base <= address < base + len(data):
            for ins in Cs(CS_ARCH_ARM, CS_MODE_ARM).disasm(data[address - base:address - base + 4 * count], address):
                extra = ""
                if ins.mnemonic.startswith("ldr") and "[pc, #" in ins.op_str:
                    literal = ins.address + 8 + int(ins.op_str.split("#")[1].rstrip("]"), 16)
                    if base <= literal < base + len(data) - 3:
                        extra = f"  ; ={struct.unpack_from('<I', data, literal - base)[0]:#010x}"
                print(f"{ins.address:#x} {ins.mnemonic} {ins.op_str}{extra}")
            return
    print("adresse hors du code chargé")


def callers(targets: set[int]) -> None:
    for name, base, data in code_blobs():
        for offset in range(0, len(data) - 3, 4):
            word = struct.unpack_from("<I", data, offset)[0]
            if (word >> 25) & 7 == 5 and word >> 28 != 0xF and (word >> 24) & 1:  # BL
                imm = word & 0xFFFFFF
                destination = base + offset + 8 + (imm - (1 << 24) if imm & 0x800000 else imm) * 4
                if destination in targets:
                    print(name, hex(base + offset), "BL", hex(destination))
            if word in targets:
                print(name, hex(base + offset), "mot", hex(word))


def main(argv: list[str]) -> None:
    command, rest = (argv[0], argv[1:]) if argv else ("", [])
    if command == "text" and rest:
        needle = rest[0].encode("latin-1")
        for name, data in blobs():
            position = data.find(needle)
            if position >= 0:
                print(name, hex(position))
    elif command == "event" and rest:
        show_event(int(rest[0]))
    elif command == "texts" and rest:
        for k, texts in sorted(event_texts(int(rest[0])).items()):
            for text in texts:
                print(k, text)
    elif command == "opcode" and rest:
        wanted = {int(x, 16) for x in rest}
        for number, content in pack(f"{LANG}/eve").items():
            hits = [(i.number, f"{i.opcode:#06x}", i.args) for i in parse(content)[0] if i.opcode in wanted]
            if hits:
                print(number, hits[:6], len(hits))
    elif command == "arm" and len(rest) >= 2:
        disassemble(int(rest[0], 16), int(rest[1]), int(rest[2]) if len(rest) > 2 else None)
    elif command == "callers" and rest:
        callers({int(x, 16) for x in rest})
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
