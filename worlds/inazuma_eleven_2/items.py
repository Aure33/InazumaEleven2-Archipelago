from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from .location_data import ITEMS, POINTS

if TYPE_CHECKING:
    from . import InazumaEleven2World

GAME_NAME = "Inazuma Eleven 2"

POINTS_ID_BASE = {"Friendship Points": 10_000, "Prestige Points": 20_000}
"""A points item's ID is its base + the amount it adds (game items use their own number, 1-1023)."""

# Keys of the locked doors and card keys of the Alius Academy institute: the game checks them in the bag.
PROGRESSION_ITEMS = frozenset(name for name, (_, kind) in ITEMS.items() if kind == "key")
CARD_KEYS = tuple(f"Level {level} card key" for level in range(1, 5))
USEFUL_KINDS = frozenset({"manual", "kit", "boots", "gloves", "bracelet", "pendant", "formation"})
FILLER_ITEM = "Mineral water"
PROGRESSIVE_CHAPTER = "Progressive Chapter"
PROGRESSIVE_CHAPTER_ID = 40_000
"""Nothing in the game: the client counts them (chapters.py)."""

ITEM_NAME_TO_ID: dict[str, int] = {
    **{name: number for name, (number, _) in ITEMS.items()},
    **{name: POINTS_ID_BASE[kind] + amount for name, (kind, amount) in POINTS.items()},
    PROGRESSIVE_CHAPTER: PROGRESSIVE_CHAPTER_ID,
}

ITEM_NAME_GROUPS: dict[str, set[str]] = {"Keys": set(PROGRESSION_ITEMS), "Points": set(POINTS)}
for _name, (_, _kind) in ITEMS.items():
    if _kind != "key":
        ITEM_NAME_GROUPS.setdefault(_kind.capitalize(), set()).add(_name)


class InazumaEleven2Item(Item):
    game = GAME_NAME


def classification(name: str) -> ItemClassification:
    if name in PROGRESSION_ITEMS or name == PROGRESSIVE_CHAPTER:
        return ItemClassification.progression
    if name in ITEMS and ITEMS[name][1] in USEFUL_KINDS:
        return ItemClassification.useful
    return ItemClassification.filler


def create_item(world: InazumaEleven2World, name: str) -> InazumaEleven2Item:
    return InazumaEleven2Item(name, classification(name), ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: InazumaEleven2World, contents: list[str]) -> None:
    """Put `contents` in the pool, topped up with filler to fill every location."""
    itempool = [world.create_item(name) for name in contents]
    missing = len(world.multiworld.get_unfilled_locations(world.player)) - len(itempool)
    itempool += [world.create_filler() for _ in range(missing)]
    world.multiworld.itempool += itempool
