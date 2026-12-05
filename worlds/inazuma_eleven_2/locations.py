from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from BaseClasses import ItemClassification, Location

from .items import GAME_NAME, InazumaEleven2Item
from .location_data import CHESTS, ChestData
from .regions import CHAPTER_1

if TYPE_CHECKING:
    from . import InazumaEleven2World

CHEST_ID_BASE = 1_000
"""A chest's location ID is CHEST_ID_BASE + its chest number (its bit in the opened-chest table)."""
MATCH_ID_BASE = 5_000
"""A story match's location ID is MATCH_ID_BASE + its number in the game's match table."""


class StoryMatch(NamedTuple):
    number: int
    """Entry of the game's match table."""
    story_step: int
    """The location is done once the story step reaches this value."""


# Chapter 1 matches. The story sets the step after the match.
STORY_MATCHES: dict[str, StoryMatch] = {
    "Raimon Gate Challenge": StoryMatch(35, 10780),
    "Raimon Club Room Challenge": StoryMatch(36, 11000),
    "Gemini Storm Match": StoryMatch(1, 11300),
}

GOAL_STORY_STEP = 20_000
"""Story step reached at the end of chapter 1."""

LOCATION_NAME_TO_ID: dict[str, int] = {
    **{data.name: CHEST_ID_BASE + data.number for data in CHESTS},
    **{name: MATCH_ID_BASE + match.number for name, match in STORY_MATCHES.items()},
}

LOCATION_NAME_GROUPS: dict[str, set[str]] = {
    "Chests": {data.name for data in CHESTS},
    "Story Matches": set(STORY_MATCHES),
}

VICTORY = "Victory"


class InazumaEleven2Location(Location):
    game = GAME_NAME


def included_chests() -> list[ChestData]:
    """The chests of chapter 1: this version of the world stops there."""
    return [data for data in CHESTS if data.chapter == 1]


def original_contents() -> list[str]:
    """What the original game gives at the included locations (Firestorm contents), plus the keys their chests need."""
    contents = [data.fire[0] for data in included_chests()]
    keys = dict.fromkeys(key for data in included_chests() for key in data.keys)
    return contents + [key for key in keys if key not in contents]


def create_all_locations(world: InazumaEleven2World) -> None:
    chapter = world.get_region(CHAPTER_1)
    names = [data.name for data in included_chests()] + list(STORY_MATCHES)
    chapter.add_locations({name: LOCATION_NAME_TO_ID[name] for name in names}, InazumaEleven2Location)
    goal = InazumaEleven2Location(world.player, "End of Chapter 1", None, chapter)
    goal.place_locked_item(InazumaEleven2Item(VICTORY, ItemClassification.progression, None, world.player))
    chapter.locations.append(goal)
