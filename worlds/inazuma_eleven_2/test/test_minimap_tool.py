import json
import struct
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from .. import minimap_tool
from ..minimap_tool import ToolError, add_minimaps, decode, lz10, map_code


class MinimapToolTest(unittest.TestCase):
    def test_map_code(self) -> None:
        self.assertEqual(map_code(4707), "mr01b07")
        self.assertEqual(map_code(0), "mr00000")

    def test_lz10_literals_and_copy(self) -> None:
        # 8 literals "abcdefgh", then one block with a copy of 4 bytes at distance 8 (length 4 -> nibble 1)
        data = bytes([0x10, 12, 0, 0, 0x00]) + b"abcdefgh" + bytes([0x80, 0x10, 0x07])
        self.assertEqual(lz10(data), b"abcdefghabcd")

    def test_lz10_rejects_other_formats(self) -> None:
        with self.assertRaises(ToolError):
            lz10(b"\x00\x01\x00\x00")

    def test_decode_tiles_and_mirror(self) -> None:
        palette = struct.pack("<2H", 0, 0x7FFF)  # black, white
        grid = struct.pack("<4H", 0, 0 | 1 << 10, 0, 0)  # 2 x 2 cells, the second one mirrored
        tile = bytes([0x10] * 32)  # pixels alternate: even x = colour 0, odd x = colour 1
        header = struct.pack("<I", 3) + struct.pack("<6I", 28, 4, 32, 8, 40, 32)
        raw = header + palette + grid + tile
        image = decode(raw)
        self.assertEqual(image.size, (16, 16))
        self.assertEqual(image.getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(image.getpixel((1, 0)), (255, 255, 255))
        self.assertEqual(image.getpixel((8, 0)), (255, 255, 255))  # mirrored

    def test_wrong_files_are_refused(self) -> None:
        with TemporaryDirectory() as folder:
            rom, pack = Path(folder, "a.nds"), Path(folder, "pack.zip")
            rom.write_bytes(b"\0" * 0x400)
            with zipfile.ZipFile(pack, "w") as archive:
                archive.writestr("manifest.json", json.dumps({}))
            with self.assertRaises(ToolError):
                add_minimaps(rom, pack, Path(folder, "out.zip"))
            rom.write_bytes(b"\0" * 0x0C + b"BEEP" + b"\0" * 0x400)
            with self.assertRaises(ToolError):  # a pack without minimap slots
                add_minimaps(rom, pack, Path(folder, "out.zip"))
        self.assertTrue(hasattr(minimap_tool, "launch"))
