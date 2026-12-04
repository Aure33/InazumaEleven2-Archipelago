"""Tests de la lecture des scripts SSD, sur des octets fabriqués (pas de ROM). Repris d'IE1."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from ssd import parse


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
