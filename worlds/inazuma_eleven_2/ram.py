"""Memory addresses, as offsets in BizHawk's "Main RAM" domain (DS address = 0x02000000 + offset).

The constants are those of the English releases, Firestorm (BEEP) and Blizzard (BEBP), which share every address; each
was checked in game (research/ram_map.md). The French releases (BEEF, BEBF) have the same data 0x620 bytes higher
(research/decisions.md, C35; checked in game on both).
"""
from typing import NamedTuple

MAIN_RAM = "Main RAM"

EXP_GAIN_CODE = (0x07E9E4, 0x083D8C)
"""ARM9 code, same place in the four releases (not shifted like the data): the two `mov r5, r2` that take the experience
gained (research/decisions.md, C96). The first is in the function that adds it to a player, the second in the one that
gives it to the other version of the same character."""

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

MATCH_PHASE = 0x0CA255
"""u8: 1 while a match or a challenge is being played, from its kick-off screen (Run away / Start) to the closing of its
result screen, 0 otherwise. Not 0x0CA27D (used before #85): that byte is the opposing team's form (2 if it leads by 3
goals or more, 0 if it trails by 3 or more, 1 otherwise), written at each goal (research/decisions.md, C97, C98)."""
MATCH_START_HALF = 0x0E8308
"""u16, the half the match being played starts in: word 6 of its games.dat record, copied at 0x0E82FC when the match is
set up (research/decisions.md, C76). 1, or 2 for the second part of a match that a scene splits at half time; the copy
stays after the match."""
MATCH_GOALS = 0x0C9DE8
"""2 u8, goals scored by us and by them: the score the result is decided on (C41)."""
SCORE_SHOWN = 0x0F9A58
"""2 u8, the score on the screen (us, them), and a copy 8 bytes later."""
SCORE_SHOWN_COPY = SCORE_SHOWN + 8
MATCH_TIME = 0x0C9D60
"""2 u32, the match clock in 1/30 s, counted from the kick-off of the match: past the end of the half being played, the
half ends; past the end of a challenge, the challenge is lost (C41, C51)."""
CHALLENGE_WINS = 0x0CA284
"""u32, saved: challenges (mini-matches) won, the story's challenges included (research/decisions.md, C53). A real match
changes none of the challenge counters (C41)."""
CHALLENGE_LOSSES = CHALLENGE_WINS + 4
"""u32, saved: challenges lost. Played and fled are the u32 at -8 and +4 (C51)."""
ROUTE_RECORDS = 0x0CA76C
"""u16 per place of the first competition route ("Extra Competition Route"), saved: wins in the high bits (value >> 5),
best grade in the 5 low bits (4 = B, 8 = A, 12 = S; research/decisions.md, C82). Place n at ROUTE_RECORDS + 2 * n.
The 4 Premium routes follow, 84 bytes (42 places) each: route k's place n at ROUTE_RECORDS + 84 * k + 2 * n (C95)."""
ROUTE_RECORDS_SIZE = 420
"""The 5 routes."""
SCENE_MODE = 0x0DFC08
"""u32, the scene to go to, read by the scene manager in its step 5 (SCENE_STEP): 1 = back to the title screen."""
SCENE_BUSY = 0x0DFC20
"""u32, 1 while the scene manager plays an event scene (dialogue, cutscene, match event)."""
SCENE_STEP = 0x0DFC34
"""u32, step of the scene manager, 0 when no scene runs. Writing SCENE_MODE 1 then step 5 sends the game back to the
title screen; never during a scene, which freezes the game (Inazuma Eleven 1, C71)."""

ITEM_TABLE_POINTER = 0x0E8D20
"""u32, the DS address of the table of the items (research/decisions.md, C100): the records of the game's items, 48 bytes
each, item n at the pointer + 48 * n. A shop draws the name and the price of its goods from it when its list opens."""
ITEM_RECORD_SIZE = 48
ITEM_NAME_SIZE = 32
"""Name of an item, at the start of its record."""
ITEM_PRICE = 36
"""u16 of a record: its price in a shop."""
CHAOS_UNLOCK = 0x0D3B59
"""u8, saved: the Chaos players wait at the Royal Academy Gate when it is 2. The match against Prominence (Diamond Dust
in Blizzard) after the story sets 1; in the game, only the title screen's Connect menu (DS wireless) makes it 2
(research/decisions.md, C103)."""

DS_MAIN_RAM = 0x02000000
DS_MAIN_RAM_SIZE = 0x400000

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
    match_phase: int
    match_start_half: int
    match_goals: int
    score_shown: int
    score_shown_copy: int
    match_time: int
    challenge_losses: int
    scene_mode: int
    scene_busy: int
    scene_step: int
    challenge_wins: int
    route_records: int
    characters: int
    item_table_pointer: int
    chaos_unlock: int


CHARACTERS = 0x187324
"""Characters of the current map: X, Y, Z (s32) at the start of each record, the first being the one the player
controls during the story (research/decisions.md, C99)."""
CHARACTER_SIZE = 0xD4
CHARACTER_COUNT = 16


class ChestText(NamedTuple):
    """The reward messages (research/decisions.md, C99): ARM9 data, whose places differ between English and French."""
    pointers: int
    """Six pointers in a row: manual, formation card, battle card, prestige points, friendship points, item."""
    originals: tuple[int, ...]
    buffer: int
    """A long Nintendo Wi-Fi Connection message (service discontinued), reused for our text."""
    buffer_size: int


CHEST_TEXTS = {
    False: ChestText(0x0B57D0, (0x020B3510, 0x020B397C, 0x020B37C4, 0x020B378C, 0x020B389C, 0x020B311C), 0x0B569C, 171),
    True: ChestText(0x0B5DEC, (0x020B3AB0, 0x020B4BC8, 0x020B4A18, 0x020B3DC8, 0x020B3900, 0x020B3290), 0x0B5CA0, 194),
}
"""French release? -> its reward messages. The two Firestorm and Blizzard releases of a language share them."""


class Release(NamedTuple):
    at: Addresses
    blizzard: bool
    """True for Blizzard, whose chests differ in a few places."""
    french: bool = False


ENGLISH = Addresses(INVENTORY, PRESTIGE_POINTS, FRIENDSHIP_POINTS, OPENED_CHESTS, RECEIVED_ITEMS_COUNTER, STORY_STEP,
                    CURRENT_MAP, MATCH_PHASE, MATCH_START_HALF, MATCH_GOALS, SCORE_SHOWN, SCORE_SHOWN_COPY, MATCH_TIME,
                    CHALLENGE_LOSSES, SCENE_MODE, SCENE_BUSY, SCENE_STEP, CHALLENGE_WINS, ROUTE_RECORDS, CHARACTERS,
                    ITEM_TABLE_POINTER, CHAOS_UNLOCK)
FRENCH_SHIFT = 0x620
FRENCH = Addresses(*(address + FRENCH_SHIFT for address in ENGLISH))
RELEASES = {
    b"BEEP": Release(ENGLISH, False),
    b"BEBP": Release(ENGLISH, True),
    b"BEEF": Release(FRENCH, False, True),
    b"BEBF": Release(FRENCH, True, True),
}
"""Game code (header copy +0x0C) -> that release."""
