"""Tests de la lecture des scripts SSD, sur des octets fabriqués (pas de ROM). Repris d'IE1."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from ssd import map_code, map_number, parse, read_raw_pack, records


def instruction(number: int, opcode: int, args: list[tuple[int, int]]) -> bytes:
    """args = [(type, valeur)…]"""
    types_size = (len(args) + 7) // 8 * 4
    types = bytearray(types_size)
    for k, (kind, _) in enumerate(args):
        types[k // 2] |= kind << (4 * (k % 2))
    body = bytes(types) + b"".join(struct.pack("<i", value) for _, value in args)
    return struct.pack("<HHHBB", number, 8 + len(body), opcode, len(args), 1) + body


def ssd(*instructions: bytes, tail: bytes = b"") -> bytes:
    code = b"".join(instructions)
    header = b"SSD\0" + struct.pack("<HHIIII", 1, 3, 0x20 + len(code) + len(tail), 0, len(code), 0) + bytes(8)
    return header + code + tail


def test_parse_reads_types_and_arguments() -> None:
    code, end = parse(ssd(instruction(1, 0x404B, [(1, 81)]), instruction(2, 0x6002, [(1, 0), (4, 1)])))
    assert [(i.number, i.opcode, i.types, i.args) for i in code] == [
        (1, 0x404B, (1,), (81,)), (2, 0x6002, (1, 4), (0, 1))]
    assert end == 0x20 + 16 + 20


def test_text_records_have_a_two_byte_size() -> None:
    """IE2 : u16 n°, u16 sorte, u16 taille, u16 rang (non nul pour le 2e texte d'une instruction)."""
    def record(number: int, rank: int, text: bytes) -> bytes:
        body = text + b"\0" * (4 - len(text) % 4)
        return struct.pack("<HHHH", number, 1, 8 + len(body), rank) + body
    data = b"\0" * 4 + record(124, 1, b"You got %s!") + record(124, 2, b"Obtained") + record(134, 0, b"X")
    assert records(data, 4) == {124: [b"You got %s!", b"Obtained"], 134: [b"X"]}


def test_map_numbers_are_base_36_codes() -> None:
    assert map_code(4707) == "mr01b07"
    assert map_code(37101) == "mr10b01"
    assert map_code(59440) == "mr16i40"
    assert map_number("mr02i14") == 9014
    assert all(map_number(map_code(n)) == n for n in (4707, 5429, 8392, 59405))


def test_raw_pack_reads_entries() -> None:
    header = b"PackNum 20080626".ljust(0x30, b"\0") + struct.pack("<III", 4707, 0, 3) + struct.pack("<III", 8302, 3, 2)
    assert read_raw_pack(header, b"abcde") == {4707: b"abc", 8302: b"de"}


def test_packs_skip_the_padding_entry() -> None:
    header = (b"PackNum 20080626".ljust(0x30, b"\0") + struct.pack("<III", 4707, 0, 3)
              + struct.pack("<III", 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF))
    assert read_raw_pack(header, b"abc") == {4707: b"abc"}
