"""Option exp_multiplier (research/decisions.md, C96): the game's experience routine copies the gain with one
instruction (`mov r5, r2`), in two places. The client replaces it in memory with one that also multiplies, and the game
then gives the experience, the levels and the stats itself. The ROM is not modified; a reboot puts the original back.
"""
from __future__ import annotations

import struct

EXP_WORDS: dict[int, int] = {
    100: 0xE1A05002,  # mov r5, r2 (the game's own instruction)
    125: 0xE0825122,  # add r5, r2, r2, lsr #2
    150: 0xE08250A2,  # add r5, r2, r2, lsr #1
    200: 0xE1A05082,  # lsl r5, r2, #1
    300: 0xE0825082,  # add r5, r2, r2, lsl #1
    400: 0xE1A05102,  # lsl r5, r2, #2
    500: 0xE0825102,  # add r5, r2, r2, lsl #2
}
"""Experience in percent -> ARM instruction."""


def exp_word(percent: int) -> bytes:
    return struct.pack("<I", EXP_WORDS[percent])


def needs_patch(current: bytes, percent: int) -> bool:
    """Is `current` one of our instructions (the original included) but not the wanted one? Anything else is left
    alone: the memory does not hold the code we know."""
    return current != exp_word(percent) and current in {exp_word(known) for known in EXP_WORDS}
