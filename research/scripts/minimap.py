"""Mini-cartes de l'écran du haut (`data_iz/map2d/<langue>/map2d.pkb`), pour le pack PopTracker (issue #15).

    research/.venv/bin/python research/scripts/minimap.py render <dossier>          # une image PNG par carte
    research/.venv/bin/python research/scripts/minimap.py pins [--check DOSSIER]    # → tools/poptracker_pins.json

La ROM est celle de IE2_ROM (paths.py). Format d'une entrée (celui d'IE1, C48) : u32 nombre de blocs (3) et (début,
taille) de chaque bloc : palette de 16 couleurs BGR555, grille de cases u16 (n° de dessin bits 0-9, miroir horizontal
bit 10, vertical bit 11), dessins 8 × 8 en 4 bits par point. L'entrée d'une carte porte son n° (mr01b07 → 4707).

`pins` place chaque coffre sur la mini-carte de sa carte : centre de sa boîte dans le script de carte, passé par le
repère que le script « 2504xxxx » de la carte donne au jeu (commande 0x4037 ; pixel = décalage + position × échelle /
2^24, comme IE1 C70). Écrit des nombres seulement ; `--check` dessine chaque mini-carte avec ses points.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

from extract_rom_data import MINIMAP_ARGS, OP_MINIMAP, Rom, chest_links, load, map_code, read_map_objects
from paths import ROM_NAME
from PIL import Image, ImageChops, ImageDraw
from ssd import parse, read_pack, records

PINS = Path(__file__).resolve().parents[2] / "tools/poptracker_pins.json"


def decode(raw: bytes) -> Image.Image:
    count = struct.unpack_from("<I", raw, 0)[0]
    (palette_at, palette_size), (grid_at, grid_size), (tiles_at, _) = (struct.unpack_from("<2I", raw, 4 + 8 * i)
                                                                       for i in range(count))
    colours = [struct.unpack_from("<H", raw, palette_at + 2 * i)[0] for i in range(palette_size // 2)]
    rgb = [((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31) for c in colours]
    side = int((grid_size // 2) ** 0.5)
    image = Image.new("RGB", (side * 8, side * 8))
    pixels = image.load()
    for cell in range(side * side):
        entry = struct.unpack_from("<H", raw, grid_at + 2 * cell)[0]
        tile, mirror_x, mirror_y = entry & 0x3FF, entry >> 10 & 1, entry >> 11 & 1
        left, top = (cell % side) * 8, (cell // side) * 8
        for y in range(8):
            for x in range(8):
                byte = raw[tiles_at + tile * 32 + y * 4 + x // 2]
                pixels[left + (7 - x if mirror_x else x), top + (7 - y if mirror_y else y)] = \
                    rgb[byte >> 4 if x & 1 else byte & 15]
    return image


def minimaps(rom: Rom) -> dict[str, Image.Image]:
    """Les mini-cartes des cartes qui en ont une, par code de carte."""
    found = {}
    pack = read_pack(rom.get("data_iz/map2d/{lang}/map2d.pkh"), rom.get("data_iz/map2d/{lang}/map2d.pkb"))
    for number, data in pack.items():
        try:
            found[map_code(number)] = decode(data)
        except (struct.error, IndexError, ValueError):  # entrées d'un autre genre (images communes)
            continue
    return found


def frames(rom: Rom) -> dict[str, tuple[int, int, int, int]]:
    """Code de carte → (décalage X, décalage Z, échelle X, échelle Z), du premier script qui pose sa mini-carte."""
    found: dict[str, tuple[int, int, int, int]] = {}
    for number in sorted(rom.eve):
        texts = records(rom.evet.get(number, b"\0" * 4), 4)
        for ins in parse(rom.eve[number])[0]:
            text = texts.get(ins.number)
            if ins.opcode == OP_MINIMAP and len(ins.args) == MINIMAP_ARGS and text and text[0].startswith(b"mr"):
                found.setdefault(text[0].decode("latin-1").removesuffix("_mn"), tuple(ins.args[3:7]))
    return found


def chest_positions(rom: Rom) -> dict[int, dict[str, tuple[int, int]]]:
    """N° de coffre → {carte : (x, z)} : centre de sa boîte, dans le repère des positions du jeu."""
    positions: dict[int, dict[str, tuple[int, int]]] = {}
    scripts = rom.raw_pack("{lang}/mr_mbld")
    for number, data in rom.raw_pack("mrobj").items():
        if number not in scripts:
            continue
        objects = read_map_objects(data)
        for box, link in chest_links(parse(scripts[number])[0]):
            chest = objects.get(link.args[1])
            if chest is not None:
                positions.setdefault(chest, {})[map_code(number)] = (box.args[1], box.args[3])
    return positions


def content_box(image: Image.Image) -> tuple[int, int, int, int]:
    """Cadre utile d'une mini-carte : sans la bordure unie (couleur du coin haut gauche)."""
    border = Image.new("RGB", image.size, image.getpixel((0, 0)))
    return ImageChops.difference(image, border).getbbox() or (0, 0, *image.size)


def pins(rom: Rom, check: Path | None) -> None:
    images, found = minimaps(rom), frames(rom)
    maps, chests = {}, {}
    for number, places in sorted(chest_positions(rom).items()):
        for code, (x, z) in sorted(places.items()):
            if code not in images or code not in found:
                print(f"coffre {number} ({code}) : {'pas de mini-carte' if code not in images else 'pas de repère'}")
                continue
            ox, oz, sx, sz = found[code]
            maps[code] = {"minimap": code, "crop": list(content_box(images[code]))}
            chests.setdefault(str(number), {})[code] = [round(ox + x * sx / 2 ** 24, 1), round(oz + z * sz / 2 ** 24, 1)]
    PINS.write_text(json.dumps({"maps": dict(sorted(maps.items())), "chests": chests}, indent=1) + "\n",
                    encoding="utf-8")
    print(f"{PINS} : {len(chests)} coffres sur {len(maps)} cartes")
    outside = [(n, m) for n, places in chests.items() for m, (px, py) in places.items()
               if not (maps[m]["crop"][0] <= px <= maps[m]["crop"][2] and maps[m]["crop"][1] <= py <= maps[m]["crop"][3])]
    print(f"points hors du cadre : {outside}")
    if check:
        check.mkdir(parents=True, exist_ok=True)
        for code in maps:
            image = images[code].resize((images[code].width * 2, images[code].height * 2), Image.NEAREST)
            draw = ImageDraw.Draw(image)
            for number, places in chests.items():
                if code in places:
                    px, py = (2 * v for v in places[code])
                    draw.ellipse((px - 7, py - 7, px + 7, py + 7), outline=(255, 0, 0), width=3)
                    draw.text((px + 9, py - 7), number, fill=(255, 0, 0))
            image.save(check / f"{code}.png")


def main(argv: list[str]) -> None:
    if argv[:1] == ["render"] and len(argv) == 2:
        out = Path(argv[1])
        out.mkdir(parents=True, exist_ok=True)
        found = minimaps(load(ROM_NAME))
        for name, image in found.items():
            image.save(out / f"{name}.png")
        print(f"{len(found)} mini-cartes dans {out}")
    elif argv[:1] == ["pins"]:
        check = Path(argv[2]) if argv[1:2] == ["--check"] and len(argv) == 3 else None
        pins(load(ROM_NAME), check)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
