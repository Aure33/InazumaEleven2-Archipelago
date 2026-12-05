"""Sorties, zones et portes d'une carte (pour s'y téléporter avec play.py).

    research/.venv/bin/python research/scripts/map_boxes.py mr07b01

0x4027 = sortie vers la carte en texte (x, y, z, largeur, hauteur, profondeur) ; 0x4020 = boîte (type, x, y, z, …),
suivie d'un 0x4021 : (n,) = zone n des scripts de chapitre ; (4, n°, …) = coffre ; avec un texte = porte.
"""
from __future__ import annotations

import functools
import sys

from extract_rom_data import OP_EXIT, Rom, load, map_code
from paths import ROM_NAME
from ssd import Instruction, parse, records


@functools.cache
def _rom() -> Rom:
    return load(ROM_NAME)


@functools.cache
def script(name: str) -> tuple[list[Instruction], dict[int, list[bytes]]]:
    for number, data in _rom().raw_pack("{lang}/mr_mbld").items():
        if map_code(number) == name:
            code, end = parse(data)
            return code, records(data, end)
    raise KeyError(f"pas de script pour la carte {name}")


def exits(name: str) -> list[tuple[str, tuple[int, ...]]]:
    """Sorties de la carte : (carte d'arrivée, (x, y, z, largeur, hauteur, profondeur))."""
    code, texts = script(name)
    return [(texts[ins.number][0].decode("latin-1"), tuple(ins.args[:6])) for ins in code
            if ins.opcode == OP_EXIT and texts.get(ins.number)]


def main(name: str) -> None:
    code, texts = script(name)
    for ins in code:
        if ins.opcode in (0x4020, 0x4021, OP_EXIT):
            labels = [t.decode("latin-1") for t in texts.get(ins.number, [])]
            print(f"{ins.opcode:#06x} n°{ins.number} {ins.args[:9]} {labels or ''}")


if __name__ == "__main__":
    main(sys.argv[1])
