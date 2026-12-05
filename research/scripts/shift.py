"""Compare les adresses de données des 4 versions (issue #11), sans émulateur.

Pour chaque ROM : bornes de la zone de données statiques (paramètres du module ARM9) et liste des mots du code
(ARM9 et overlays) qui pointent dans cette zone. On compare ensuite à la version de référence (Firestorm anglais).

    research/.venv/bin/python research/scripts/shift.py
"""
from __future__ import annotations

import struct
from collections import Counter
from difflib import SequenceMatcher

import ndspy.code
import ndspy.rom
from paths import ROMS

MODULE_MAGIC = struct.pack("<2I", 0xDEC00621, 0x2106C0DE)


def load(name: str) -> tuple[bytes, tuple[int, int], list[tuple[str, bytes]]]:
    """ARM9 décompressé, (début, fin) des données statiques, et [(nom, code)] avec les overlays."""
    rom = ndspy.rom.NintendoDSRom(ROMS[name].read_bytes())
    arm9 = ndspy.code.MainCodeFile(rom.arm9, 0x02000000).save(compress=False)
    params = arm9.index(MODULE_MAGIC) - 0x1C  # autoload_list, autoload_list_end, autoload_start, bss_start, bss_end
    bss = struct.unpack_from("<2I", arm9, params + 0x0C)
    overlays = [(f"ov{i}", o.data) for i, o in sorted(rom.loadArm9Overlays().items())]
    return arm9, bss, [("arm9", arm9), *overlays]


def words(data: bytes) -> list[int]:
    return list(struct.unpack(f"<{len(data) // 4}I", data[:len(data) // 4 * 4]))


def moves(ref: list[int], other: list[int], bss: tuple[int, int]) -> Counter[tuple[int, int]]:
    """Paires (adresse de référence, adresse dans l'autre ROM) lues aux mêmes endroits du code.

    Le code est aligné par SequenceMatcher après avoir remplacé tout pointeur par la même marque.
    """
    def mask(values: list[int]) -> list[int]:
        return [0x02000000 if 0x02000000 <= v < 0x02400000 else v for v in values]

    found: Counter[tuple[int, int]] = Counter()
    matcher = SequenceMatcher(None, mask(ref), mask(other), autojunk=False)
    for a, b, size in matcher.get_matching_blocks():
        for k in range(size):
            if bss[0] <= ref[a + k] < bss[1]:
                found[ref[a + k], other[b + k]] += 1
    return found


def main() -> None:
    loaded = {name: load(name) for name in ROMS}
    _, ref_bss, ref_code = loaded["fire_en"]
    for name, (arm9, bss, _) in loaded.items():
        print(f"{name}: ARM9 {len(arm9):#x} octets, données statiques {bss[0]:#010x}-{bss[1]:#010x}"
              f" (taille {bss[1] - bss[0]:#x}, début {bss[0] - ref_bss[0]:+#x})")
    for name, (_, bss, code) in loaded.items():
        if name == "fire_en":
            continue
        found: Counter[tuple[int, int]] = Counter()
        for (label, ref_data), (_, data) in zip(ref_code, code):
            if ref_data == data:
                found.update((v, v) for v in words(ref_data) if ref_bss[0] <= v < ref_bss[1])
            else:
                found.update(moves(words(ref_data), words(data), ref_bss))
        deltas = Counter(b - a for a, b in found)
        addresses = len({a for a, _ in found})
        print(f"{name}: {addresses} adresses de données comparées ; décalages (nombre d'adresses) : "
              + ", ".join(f"{d:+#x} ({n})" for d, n in deltas.most_common(5)))


if __name__ == "__main__":
    main()
