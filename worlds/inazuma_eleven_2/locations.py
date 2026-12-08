from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from BaseClasses import ItemClassification, Location

from .items import CARD_KEYS, GAME_NAME, InazumaEleven2Item
from .location_data import CHESTS, ChestData
from .regions import chapter_region

if TYPE_CHECKING:
    from . import InazumaEleven2World

CHEST_ID_BASE = 1_000
"""A chest's location ID is CHEST_ID_BASE + its chest number (its bit in the opened-chest table)."""
CHAPTER_ID_BASE = 3_000
"""A chapter completion's location ID is CHAPTER_ID_BASE + the chapter."""
MATCH_ID_BASE = 5_000
"""A story match's location ID is MATCH_ID_BASE + its number in the game's match table."""
GIFT_ID_BASE = 6_000
"""A story gift's location ID is GIFT_ID_BASE + the number of the item given."""
CHALLENGE_ID_BASE = 7_000
"""A challenge wins tier's location ID is CHALLENGE_ID_BASE + the number of wins."""
LAST_CHAPTER = 10
INSTITUTE_CHAPTER = 9
"""The story goes through the four security doors of the Alius Academy institute in this chapter."""


class StoryMatch(NamedTuple):
    number: int
    """Entry of the game's match table."""
    chapter: int
    story_step: int
    """The location is done once the story step reaches this value (read in the game scripts)."""


STORY_MATCHES: dict[str, StoryMatch] = {
    "Raimon Gate Challenge": StoryMatch(35, 1, 10780),
    "Raimon Club Room Challenge": StoryMatch(36, 1, 11000),
    "Gemini Storm Match": StoryMatch(1, 1, 11300),
    "Secret Service Match": StoryMatch(5, 2, 20550),
    "Gemini Storm Match (Chapter 2)": StoryMatch(17, 2, 21150),
    "Alpine Match": StoryMatch(6, 3, 31100),
    "Agents Challenge (Chapter 3)": StoryMatch(37, 3, 31500),
    "Gemini Storm Match (Chapter 3)": StoryMatch(18, 3, 40000),
    "Delinquents Challenge": StoryMatch(38, 4, 40300),
    "Cloister Match": StoryMatch(7, 4, 40500),
    "Epsilon Match": StoryMatch(22, 4, 50000),
    "Agents Challenge (Chapter 5)": StoryMatch(39, 5, 50600),
    "Agents Challenge (Chapter 5, Again)": StoryMatch(40, 5, 51000),
    "Royal Academy Redux Match": StoryMatch(8, 5, 60000),
    "Triple C Match": StoryMatch(12, 6, 61000),
    "Epsilon Match (Chapter 6)": StoryMatch(19, 6, 70000),
    "Fauxshore Match": StoryMatch(9, 7, 70500),
    "Genesis Match": StoryMatch(3, 7, 70900),
    "Mary Times Match": StoryMatch(10, 8, 80500),
    "Advanced Epsilon Match": StoryMatch(4, 8, 90000),
    "Zeus Match": StoryMatch(33, 9, 90700),
    "Robot Guards Match": StoryMatch(13, 9, 92430),
    "Genesis Match (Chapter 9)": StoryMatch(23, 9, 100000),
    "Agents Challenge (Chapter 10)": StoryMatch(42, 10, 101000),
    "??? Challenge (Chapter 10)": StoryMatch(27, 10, 101200),
}
"""The final match against the Dark Emperors is the goal of the whole story, not a location."""


class StoryGift(NamedTuple):
    item: int
    """Item number (its inventory slot)."""
    chapter: int
    story_step: int
    """The scene gives the item, then sets the story step to this value (read in the game scripts)."""
    shuffled: bool
    """The item goes to the item pool and the client takes the gift back; otherwise the player keeps this quest item
    (the story may need it) and the pool gets filler."""


STORY_GIFTS: dict[str, StoryGift] = {
    "Deer Crackers Gift": StoryGift(88, 2, 20400, False),
    "Megaton Head Gift": StoryGift(743, 4, 40500, True),
    "Cloister Strip Gift": StoryGift(92, 4, 50000, False),
    "Secret Scrapbook Gift": StoryGift(94, 7, 70600, False),
    "Promise Pendant Gift": StoryGift(265, 8, 90000, True),
}
"""Items given by story scenes (research/decisions.md, C55). Moonsault (chapter 1) depends on the order of the recruits
and is sold in a shop, Inazuma Drop is sold too: not locations (C49, D36)."""
GIFT_ITEM_NAMES = {743: "Megaton Head", 265: "Promise pendant"}
"""Names in the item pool of the shuffled gifts."""

STORY_CHALLENGES = frozenset({35, 36, 37, 38, 39, 40, 42})
"""Story matches that are challenges (mini-matches): their match table entries have the challenge layout, like the
random ones (research/decisions.md, C53). The game counts them in its challenges won (checked for 35 and 36). The
challenge 41 (Dora & Friends) has a scene but nothing starts it: the story goes on without it (C64)."""
CHALLENGE_WIN_TIERS = (1, 3, 5, 10, 15, 20, 25, 30, 40, 50)
CHALLENGE_CHAPTER = 2
"""Random challenges (met while walking around) start in chapter 2 (C51)."""


def challenge_name(wins: int) -> str:
    return f"Win {wins} Challenge{'s' if wins > 1 else ''}"


CHALLENGES: dict[str, int] = {challenge_name(wins): wins for wins in CHALLENGE_WIN_TIERS}


def story_challenges(story_step: int) -> int:
    """Story challenges that the game's counter holds once the story step has reached `story_step`: the step moves on
    when the challenge is won. A story challenge lost that the story lets pass would cost one challenge more."""
    return sum(1 for match in STORY_MATCHES.values()
               if match.number in STORY_CHALLENGES and story_step >= match.story_step)


MISSABLE_CHESTS = frozenset({294})
"""Chests that are not locations: Umbrella's map changes during chapter 1 and this one is not on the new map."""
VANISHING_CHESTS = frozenset({1, 2, 3, 4, 5, 11, 12, 13, 14, 41})
"""Chests of Raimon's yard, club room and bunker: from the story step 90300 (chapter 9) the school's gate leads to the
new school, whose map does not hold them."""

AFTER_THE_INSTITUTE_DOORS = {"Robot Guards Match": 2, "Genesis Match (Chapter 9)": 4}
"""Story matches of chapter 9 reached through the institute's security doors, with the number of doors on the way:
door k needs the card key of level k (research/decisions.md, C67, C69)."""


def chapter_name(chapter: int) -> str:
    return f"Chapter {chapter} Completed"


CHAPTER_ENDS: dict[str, int] = {chapter_name(chapter): chapter for chapter in range(1, LAST_CHAPTER)}


def chapter_end_step(chapter: int) -> int:
    """Story step reached at the end of a chapter. The end of the story (chapter 10) is the step 110000."""
    return (chapter + 1) * 10_000


LOCATION_NAME_TO_ID: dict[str, int] = {
    **{data.name: CHEST_ID_BASE + data.number for data in CHESTS},
    **{name: CHAPTER_ID_BASE + chapter for name, chapter in CHAPTER_ENDS.items()},
    **{name: MATCH_ID_BASE + match.number for name, match in STORY_MATCHES.items()},
    **{name: CHALLENGE_ID_BASE + wins for name, wins in CHALLENGES.items()},
    **{name: GIFT_ID_BASE + gift.item for name, gift in STORY_GIFTS.items()},
}

LOCATION_NAME_GROUPS: dict[str, set[str]] = {
    "Chests": {data.name for data in CHESTS},
    "Story Matches": set(STORY_MATCHES),
    "Chapters": set(CHAPTER_ENDS),
    "Challenges": set(CHALLENGES),
    "Story Gifts": set(STORY_GIFTS),
}

VICTORY = "Victory"
GOAL_EVENT = "End of the Goal Chapter"


class InazumaEleven2Location(Location):
    game = GAME_NAME


ONE_VISIT_MAPS = frozenset({"mr12b05"})
"""Maps the player cannot come back to. Royal Academy Redux (Ehime) is reached only from the docks map the world map
leads to between the story steps 51100 and 60000; later the docks are another map, with the same chests and no way to
it (research/decisions.md, C74)."""
INSTITUTE_MAPS = "mr16i"
"""Map codes of the institute (Alius Academy HQ): chapter 10 takes it off the world map (C75)."""


def revisitable(data: ChestData) -> bool:
    """Whether the player can come back to this chest in every later chapter. The regions stay on the Japan map and
    their maps do not change with the story (C73)."""
    return data.map not in ONE_VISIT_MAPS


def included_chests(goal_chapter: int) -> list[ChestData]:
    """The chests up to the goal chapter (the ones that only appear after the end are left out, and the missable ones)."""
    return [data for data in CHESTS if data.chapter <= goal_chapter and data.number not in MISSABLE_CHESTS]


def holds_nothing_needed(data: ChestData, goal_chapter: int) -> bool:
    """A chest the player may no longer reach when its content is needed: no progression goes there."""
    return (not revisitable(data)
            or (goal_chapter >= INSTITUTE_CHAPTER and data.number in VANISHING_CHESTS)
            or (goal_chapter > INSTITUTE_CHAPTER and data.map.startswith(INSTITUTE_MAPS)))


def included_matches(goal_chapter: int) -> dict[str, StoryMatch]:
    return {name: match for name, match in STORY_MATCHES.items() if match.chapter <= goal_chapter}


def included_chapter_ends(goal_chapter: int) -> dict[str, int]:
    """The chapters ended before the goal."""
    return {name: chapter for name, chapter in CHAPTER_ENDS.items() if chapter < goal_chapter}


def included_gifts(goal_chapter: int) -> dict[str, StoryGift]:
    return {name: gift for name, gift in STORY_GIFTS.items() if gift.chapter <= goal_chapter}


def included_challenges(goal_chapter: int, tiers: int) -> dict[str, int]:
    """The first `tiers` challenge wins tiers, when the goal comes after the start of chapter 2."""
    if goal_chapter < CHALLENGE_CHAPTER:
        return {}
    return dict(list(CHALLENGES.items())[:tiers])


def original_contents(goal_chapter: int) -> list[str]:
    """What the original game gives at the included chests (Firestorm contents) and the shuffled story gifts, plus the
    keys needed that none of them holds (bought in a shop, or with no known source)."""
    chests = included_chests(goal_chapter)
    contents = [data.fire[0] for data in chests]
    contents += [GIFT_ITEM_NAMES[gift.item] for gift in included_gifts(goal_chapter).values() if gift.shuffled]
    needed = dict.fromkeys(key for data in chests for key in data.keys)
    if goal_chapter >= INSTITUTE_CHAPTER:
        needed.update(dict.fromkeys(CARD_KEYS))
    return contents + [key for key in needed if key not in contents]


def create_all_locations(world: InazumaEleven2World) -> None:
    goal = world.options.goal_chapter.value
    for data in included_chests(goal):
        location = InazumaEleven2Location(world.player, data.name, LOCATION_NAME_TO_ID[data.name],
                                          world.get_region(chapter_region(data.chapter)))
        if holds_nothing_needed(data, goal):
            location.item_rule = lambda item: not item.advancement
        location.parent_region.locations.append(location)
    for name, match in included_matches(goal).items():
        world.get_region(chapter_region(match.chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
    for name, gift in included_gifts(goal).items():
        world.get_region(chapter_region(gift.chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
    if challenges := included_challenges(goal, world.options.challenge_wins.value):
        world.get_region(chapter_region(CHALLENGE_CHAPTER)).add_locations(
            {name: LOCATION_NAME_TO_ID[name] for name in challenges}, InazumaEleven2Location)
        # As in Inazuma Eleven 1: random challenges are not checked while a later chapter waits, so nothing needed
        # to go on may be there.
        if world.options.progressive_chapters and goal > CHALLENGE_CHAPTER:
            for name in challenges:
                world.get_location(name).item_rule = lambda item: not item.advancement
    for name, chapter in included_chapter_ends(goal).items():
        world.get_region(chapter_region(chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
    region = world.get_region(chapter_region(goal))
    event = InazumaEleven2Location(world.player, GOAL_EVENT, None, region)
    event.place_locked_item(InazumaEleven2Item(VICTORY, ItemClassification.progression, None, world.player))
    region.locations.append(event)
