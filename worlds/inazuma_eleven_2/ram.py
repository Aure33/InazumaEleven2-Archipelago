"""Memory addresses, as offsets in BizHawk's "Main RAM" domain (DS address = 0x02000000 + offset).

The constants are those of the English releases, Firestorm (BEEP) and Blizzard (BEBP), which share every address; each
was checked in game (research/ram_map.md). The French releases (BEEF, BEBF) have the same data 0x620 bytes higher
(research/decisions.md, C35; checked in game on both).
"""
from typing import NamedTuple

MAIN_RAM = "Main RAM"

ROM_HEADER_COPY = 0x3FFE00
"""Copy of the cartridge header made at boot (DS address 0x027FFE00): title, then game code at +0x0C."""
TITLE = b"INAZUMA11\0\0\0"
"""Title in the header copy (12 bytes), followed by the game code (4 bytes) and the maker code "01" (Nintendo)."""
MAKER = b"01"
REVISION_OFFSET = 0x1E
"""Revision byte in the header copy: 0 for the supported releases."""

INVENTORY = 0x0C9E10
INVENTORY_SIZE = 1024
"""Quantity of item n at INVENTORY + n (1 byte), for every kind of item."""
PRESTIGE_POINTS = 0x0CA224
"""u32, "Prestige" in the menu, the shop currency."""
FRIENDSHIP_POINTS = 0x0CA228
"""u32, "Friendship" in the menu."""
OPENED_CHESTS = 0x0DFC44
"""1 bit per chest: chest n at OPENED_CHESTS + n // 8, bit n % 8."""
OPENED_CHESTS_SIZE = 124
"""Chests 0-991; the last 4 bytes of the 128-byte table belong to no placed chest."""
RECEIVED_ITEMS_COUNTER = 0x0DFCC0
"""u32, those last 4 bytes: saved with the game and used by no chest. Zeroed by a new game."""
STORY_STEP = 0x0DB8B0
"""u32, story progress (script variable 65541): chapter * 10000 + step."""
CURRENT_MAP = 0x0D3AC8
"""8 bytes of text, the code of the current map (mr01b04...); empty on the title screen."""

POINTS_CAP = 999_999
ITEM_CAP = 99


class Addresses(NamedTuple):
    """The addresses that differ between releases."""
    inventory: int
    prestige_points: int
    friendship_points: int
    opened_chests: int
    received_items_counter: int
    story_step: int
    current_map: int


class Release(NamedTuple):
    at: Addresses
    blizzard: bool
    """True for Blizzard, whose chests differ in a few places."""


ENGLISH = Addresses(INVENTORY, PRESTIGE_POINTS, FRIENDSHIP_POINTS, OPENED_CHESTS, RECEIVED_ITEMS_COUNTER, STORY_STEP,
                    CURRENT_MAP)
FRENCH_SHIFT = 0x620
FRENCH = Addresses(*(address + FRENCH_SHIFT for address in ENGLISH))
RELEASES = {
    b"BEEP": Release(ENGLISH, False),
    b"BEBP": Release(ENGLISH, True),
    b"BEEF": Release(FRENCH, False),
    b"BEBF": Release(FRENCH, True),
}
"""Game code (header copy +0x0C) -> that release."""
