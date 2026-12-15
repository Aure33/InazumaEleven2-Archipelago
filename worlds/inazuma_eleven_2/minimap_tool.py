"""Add the game's minimaps to the PopTracker pack, from the player's own ROM.

The pack on GitHub shows grey boxes where the maps go: the maps are images of the game, so they cannot be distributed.
This tool reads them from the player's ROM (Firestorm or Blizzard, English or French) and pastes them on the pack's
boards. The ROM is only read. Nothing from it is kept anywhere but in the pack the player gets.

Run it from the Archipelago Launcher ("Inazuma Eleven 2 PopTracker maps") or by hand:
    python minimap_tool.py <ROM .nds> <pack .zip> [<new pack .zip>]
It needs Pillow only (Archipelago has it). The pack says where each map goes in images/maps/minimap_slots.json.
"""
from __future__ import annotations

import io
import json
import struct
import sys
import zipfile
from pathlib import Path

from PIL import Image

GAME_CODES = {b"BEEP": "Firestorm (English)", b"BEBP": "Blizzard (English)", b"BEEF": "Firestorm (French)",
              b"BEBF": "Blizzard (French)"}
"""The four ROMs the world knows (header game code at 0x0C). Their minimaps are the same."""
SLOTS_FILE = "images/maps/minimap_slots.json"
PACK_ENTRIES = 0x30  # the .pkh header, then 12 bytes per entry: number, offset, size
PACK_PADDING = 0xFFFFFFFF
BASE36 = "0123456789abcdefghijklmnopqrstuvwxyz"


class ToolError(Exception):
    """Something the player can fix: a wrong file."""


class Rom:
    """The files of a Nintendo DS ROM, by path (file name table and file allocation table of the header)."""

    def __init__(self, path: Path) -> None:
        self.path = path
        with path.open("rb") as file:
            self.header = file.read(0x200)
            if len(self.header) < 0x200 or self.header[0x0C:0x10] not in GAME_CODES:
                raise ToolError(f"{path.name} is not an Inazuma Eleven 2 ROM (Firestorm or Blizzard, English or French).")
            self.name_table_at, name_table_size, self.alloc_at, alloc_size = struct.unpack_from("<4I", self.header, 0x40)
            file.seek(self.name_table_at)
            self.names = file.read(name_table_size)
            file.seek(self.alloc_at)
            self.alloc = file.read(alloc_size)

    @property
    def version(self) -> str:
        return GAME_CODES[self.header[0x0C:0x10]]

    def folder(self, directory: int) -> tuple[dict[str, int], dict[str, int]]:
        """(files → file id, sub-folders → folder id) of one folder."""
        at, first, _ = struct.unpack_from("<IHH", self.names, 8 * (directory & 0xFFF))
        files, folders = {}, {}
        while (length := self.names[at]) != 0:
            at += 1
            name = self.names[at:at + (length & 0x7F)].decode("latin-1")
            at += length & 0x7F
            if length & 0x80:
                folders[name] = struct.unpack_from("<H", self.names, at)[0]
                at += 2
            else:
                files[name] = first
                first += 1
        return files, folders

    def read(self, path: str) -> bytes | None:
        """The file at `path` ("data_iz/map2d/en/map2d.pkb"), or None if the ROM has no such file."""
        parts = path.split("/")
        directory = 0xF000
        for part in parts[:-1]:
            directory = self.folder(directory)[1].get(part)
            if directory is None:
                return None
        file_id = self.folder(directory)[0].get(parts[-1])
        if file_id is None:
            return None
        start, end = struct.unpack_from("<2I", self.alloc, 8 * file_id)
        with self.path.open("rb") as file:
            file.seek(start)
            return file.read(end - start)


def lz10(data: bytes) -> bytes:
    """Nintendo LZ10 decompression (the type 0x10 of the BIOS)."""
    if not data or data[0] != 0x10:
        raise ToolError("An entry of the ROM is not in the expected format.")
    size = int.from_bytes(data[1:4], "little")
    out = bytearray()
    at = 4
    while len(out) < size:
        flags = data[at]
        at += 1
        for bit in range(8):
            if len(out) >= size:
                break
            if flags & (0x80 >> bit):
                length = (data[at] >> 4) + 3
                distance = ((data[at] & 15) << 8 | data[at + 1]) + 1
                at += 2
                for _ in range(length):
                    out.append(out[-distance])
            else:
                out.append(data[at])
                at += 1
    return bytes(out[:size])


def map_code(number: int) -> str:
    """The number of a map in a pack → its code: 4707 → "mr01b07"."""
    prefix, room = divmod(number, 100)
    area, letter = divmod(prefix, 36)
    return f"mr{area:02d}{BASE36[letter]}{room:02d}"


def decode(raw: bytes) -> Image.Image:
    """A minimap: a 16-colour BGR555 palette, a grid of tiles (tile in bits 0-9, mirrors in bits 10 and 11), 8 x 8 tiles."""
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


def read_minimaps(rom: Rom) -> dict[str, Image.Image]:
    """The minimaps of the ROM, by map code."""
    for language in ("en", "fr"):
        header = rom.read(f"data_iz/map2d/{language}/map2d.pkh")
        body = rom.read(f"data_iz/map2d/{language}/map2d.pkb")
        if header and body:
            break
    else:
        raise ToolError(f"{rom.path.name} has no minimaps: is it an unmodified ROM?")
    found = {}
    for k in range((len(header) - PACK_ENTRIES) // 12):
        number, offset, size = struct.unpack_from("<III", header, PACK_ENTRIES + k * 12)
        if not size or number == PACK_PADDING:
            continue
        try:
            found[map_code(number)] = decode(lz10(body[offset:offset + size]))
        except (struct.error, IndexError, ValueError, ToolError):  # entries of another kind (shared images)
            continue
    return found


def add_minimaps(rom_path: Path, pack_path: Path, out_path: Path) -> int:
    """Write `out_path`: the pack with the minimaps of the ROM on its boards. Returns how many maps were placed."""
    rom = Rom(rom_path)
    try:
        archive = zipfile.ZipFile(pack_path)
    except (zipfile.BadZipFile, OSError) as error:
        raise ToolError(f"{pack_path.name} is not a zip file.") from error
    with archive:
        names = archive.namelist()
        roots = {name[:-len(SLOTS_FILE)] for name in names if name.endswith(SLOTS_FILE)}
        if len(roots) != 1:
            raise ToolError(f"{pack_path.name} is not the PopTracker pack of Inazuma Eleven 2 (or it is too old: "
                            "download the pack of the latest release).")
        root = roots.pop()
        slots = json.loads(archive.read(root + SLOTS_FILE))["slots"]
        minimaps = read_minimaps(rom)
        boards: dict[str, Image.Image] = {}
        placed = 0
        for slot in slots:
            board = boards.get(slot["board"])
            if board is None:
                board = boards[slot["board"]] = Image.open(io.BytesIO(archive.read(f"{root}images/maps/{slot['board']}.png"))
                                                           ).convert("RGB")
            image = minimaps.get(slot["minimap"])
            if image is None:
                continue
            image = image.crop(tuple(slot["crop"])).resize(tuple(slot["size"]),
                                                           Image.NEAREST if slot["nearest"] else Image.LANCZOS)
            board.paste(image, tuple(slot["at"]))
            placed += 1
        if not placed:
            raise ToolError("No map could be placed: the ROM does not match the pack.")
        replaced = {f"{root}images/maps/{name}.png" for name in boards}
        temporary = out_path.with_name(out_path.name + ".part")
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as out:
            for info in archive.infolist():
                if info.filename not in replaced:
                    out.writestr(info, archive.read(info.filename))
            for name, board in boards.items():
                data = io.BytesIO()
                board.save(data, "PNG")
                out.writestr(f"{root}images/maps/{name}.png", data.getvalue())
    temporary.replace(out_path)
    return placed


def launch() -> None:
    """The Launcher button: pick the ROM, pick the pack, write the pack with the maps next to it."""
    from Utils import messagebox, open_filename

    rom = open_filename("Select your Inazuma Eleven 2 ROM (only read, never changed)", (("Nintendo DS ROM", (".nds",)),))
    if not rom:
        return
    pack = open_filename("Select the PopTracker pack (inazuma_eleven_2_poptracker.zip)", (("Pack", (".zip",)),))
    if not pack:
        return
    pack_path = Path(pack)
    out_path = pack_path.with_name(pack_path.stem + "_maps.zip")
    try:
        placed = add_minimaps(Path(rom), pack_path, out_path)
    except ToolError as error:
        messagebox("Inazuma Eleven 2 PopTracker maps", str(error), error=True)
        return
    messagebox("Inazuma Eleven 2 PopTracker maps",
               f"Done: {placed} maps added.\n\nNew pack: {out_path}\n\nPut it in the PopTracker packs folder "
               "(instead of the pack without maps) and reopen PopTracker.")


def main(argv: list[str]) -> None:
    if len(argv) not in (2, 3):
        print(__doc__)
        return
    pack = Path(argv[1])
    out = Path(argv[2]) if len(argv) == 3 else pack.with_name(pack.stem + "_maps.zip")
    try:
        print(f"{add_minimaps(Path(argv[0]), pack, out)} maps added: {out}")
    except ToolError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main(sys.argv[1:])
