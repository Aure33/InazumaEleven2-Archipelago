"""The patch file of a slot (.apie2) and the setting that points to the player's ROM.

The world does not change the game: the patch only copies the player's own ROM (after checking it is a supported
release) so that opening the patch file starts BizHawk with that ROM and the connector Lua script, and the BizHawk
Client, like the other BizHawk games (worlds/_bizhawk/context.py, _run_game).
"""
from __future__ import annotations

import settings
from worlds.Files import APProcedurePatch

from . import ram
from .items import GAME_NAME

PATCH_FILE_ENDING = ".apie2"


def check_header(rom: bytes) -> None:
    """Raise if `rom` is not a supported release: BEEP, BEBP, BEEF or BEBF, revision 0.

    The cartridge header has the same layout as its copy in memory that the client reads (ram.ROM_HEADER_COPY).
    """
    if (rom[:len(ram.TITLE)] != ram.TITLE or bytes(rom[0x0C:0x10]) not in ram.RELEASES
            or rom[0x10:0x12] != ram.MAKER or rom[ram.REVISION_OFFSET] != 0):
        raise ValueError("This is not a supported Inazuma Eleven 2 ROM: use the European release of Firestorm or "
                         "Blizzard, English (game code BEEP or BEBP) or French (BEEF or BEBF), revision 0.")


class InazumaEleven2Settings(settings.Group):
    class RomFile(settings.UserFilePath):
        """File name of your Inazuma Eleven 2 ROM (Firestorm or Blizzard, European release, English or French)"""
        description = "Inazuma Eleven 2 ROM File"
        copy_to = "Inazuma Eleven 2 (Europe).nds"

        @classmethod
        def validate(cls, path: str) -> None:
            with open(path, "rb") as file:
                check_header(file.read(0x20))

    rom_file: RomFile = RomFile(RomFile.copy_to)


class InazumaEleven2ProcedurePatch(APProcedurePatch):
    game = GAME_NAME
    hash = None  # four releases are accepted: the ROM is checked by its header
    patch_file_ending = PATCH_FILE_ENDING
    result_file_ending = ".nds"
    procedure = []  # nothing to change: the result is the player's ROM

    @classmethod
    def get_source_data(cls) -> bytes:
        with open(settings.get_settings().inazuma_eleven_2_settings.rom_file, "rb") as file:
            rom = file.read()
        check_header(rom)
        return rom
