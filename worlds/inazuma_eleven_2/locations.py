from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from BaseClasses import ItemClassification, Location

from .items import CARD_KEYS, GAME_NAME, InazumaEleven2Item
from .location_data import CHESTS, SHOPS, ChestData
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
FRIENDLY_ID_BASE = 8_000
"""A friendly match win's location ID is FRIENDLY_ID_BASE + the team's place on the Extra Competition Route; its grade
locations are 100 (grade A) and 200 (grade S) further."""
SHOP_ID_BASE = 12_000
"""A shop good's location ID is SHOP_ID_BASE + 10 * its shop number + its rank, cheapest first."""
LAST_CHAPTER = 10
POST_GAME = LAST_CHAPTER + 1
"""The part after the end of the story: only the goal "premium_route" goes there (research/decisions.md, D45)."""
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


class FriendlyMatch(NamedTuple):
    node: int
    """Place of the team on the Extra Competition Route: the game keeps its record at ram.ROUTE_RECORDS + 2 * node."""
    chapter: int
    """The chapter after the one where the story first puts the team on the route."""
    extra: bool = False
    """A team the story does not put on the route: its captain has to be beaten on a map first (C93)."""
    premium: bool = False
    """A team of the Premium Competition Routes 3 and 4, offered after the end of the story (C94, C95)."""


FRIENDLY_TEAMS: dict[str, FriendlyMatch] = {
    "Occult": FriendlyMatch(5, 3),
    "Secret Service": FriendlyMatch(7, 3),
    "Alpine": FriendlyMatch(12, 4),
    "Gemini Storm": FriendlyMatch(3, 5),
    "Cloister": FriendlyMatch(13, 5),
    "Royal Academy Redux": FriendlyMatch(20, 6),
    "Triple C": FriendlyMatch(14, 7),
    "Epsilon": FriendlyMatch(21, 7),
    "Fauxshore": FriendlyMatch(15, 8),
    "Mary Times": FriendlyMatch(16, 9),
    "Advanced Epsilon": FriendlyMatch(22, 9),
    "Genesis": FriendlyMatch(23, 10),
    # Met outside the story (C93, research/matchs_amicaux.md): the captain is beaten on his map, then each team needs
    # the one before it on its branch. A team is counted for the chapter after the later of its map's chapter and the
    # previous team's (Royal Academy's captain only accepts from chapter 6).
    "Umbrella": FriendlyMatch(2, 3, True),
    "Inazuma Kids FC": FriendlyMatch(1, 3, True),
    "Street Sally's": FriendlyMatch(6, 3, True),
    "Wild": FriendlyMatch(4, 3, True),
    "Brainwashing": FriendlyMatch(8, 4, True),
    "Otaku": FriendlyMatch(9, 4, True),
    "Royal Academy": FriendlyMatch(10, 7, True),
    "Shuriken": FriendlyMatch(11, 7, True),
    "Farm": FriendlyMatch(17, 8, True),
    "Kirkwood": FriendlyMatch(18, 10, True),
    "Zeus": FriendlyMatch(19, 10, True),
}
"""The 12 teams of the first route that every story brings (research/decisions.md, C82), then the 11 others. A team
also needs a win against the one before it on its branch: every such team comes earlier."""


class FriendlyCheck(NamedTuple):
    team: str
    node: int
    chapter: int
    grade: int
    """Least grade value the game must keep for this team: 0 for a plain win."""
    extra: bool = False
    premium: bool = False


FRIENDLY_GRADES = (("", 0, 0), (" (Grade A)", 8, 100), (" (Grade S)", 12, 200))
"""(end of the location name, least grade value, ID offset), in the order of the option's choices (C82)."""


ROUTE_STRIDE = 42
"""Records per route in the game's memory: 84 bytes, so route k's place n is the record 42 * k + n (C95)."""
PREMIUM_ROUTE_3 = (
    "Neo Royal", "Masked Men B", "Team Canon / Team Blaze", "Alius A", "Front & Back Kings A", "Advanced Occult",
    "Little Team", "Team Inazuma A", "Benchers 1", "The Card", "Raimon Subs A", "Gods And Aliens", None,
    "Old Kirkwood", "FF Regional Pick B", "Benchers 2", "Inazuma 08", None, "Robot Guards",
    "Prominence / Diamond Dust", "Chaos")
PREMIUM_ROUTE_4 = (
    "Inazuma Veterans", "Super Otaku", "Glasses B", "Strange Guys A", "New Wild", "New Brainwashing", "New Otaku",
    "New Royal Academy", "Cutesy B", "Benchers 6", "Team Inazuma B", "Young Inazuma", None, "New Shuriken", "New Farm",
    "New Kirkwood", "New Zeus")
PREMIUM_TEAMS: dict[str, FriendlyMatch] = {
    name: FriendlyMatch(ROUTE_STRIDE * route + place, POST_GAME, premium=True)
    for route, names in ((3, PREMIUM_ROUTE_3), (4, PREMIUM_ROUTE_4))
    for place, name in enumerate(names, 1) if name}
"""The 19 teams of Premium Route 3 and the 16 of Route 4, by the place the game gives them on the route (the places
without a name are the prizes). Names are the Firestorm ones, then Blizzard's where they differ (C94). Route 3 has 3
branches: places 1-4 then 9-12, places 5-8 then 14-17, and 19-21 (Robot Guards, Prominence / Diamond Dust, Chaos)."""
CHAOS = "Chaos"
"""The last team of Premium Route 3's middle branch: beating it is the goal "premium_route" (D45)."""


def friendly_name(team: str, suffix: str = "") -> str:
    return f"{'Premium' if team in PREMIUM_TEAMS else 'Friendly'} Match - {team}{suffix}"


PREMIUM_ID_BASE = 10_000
"""A Premium team's location ID is PREMIUM_ID_BASE + the grade's offset + its record number less 126 (Route 3 place 1)."""
FRIENDLY_CHECKS: dict[str, FriendlyCheck] = {
    friendly_name(team, suffix): FriendlyCheck(team, match.node, match.chapter, grade, match.extra, match.premium)
    for team, match in {**FRIENDLY_TEAMS, **PREMIUM_TEAMS}.items() for suffix, grade, _ in FRIENDLY_GRADES}
FRIENDLY_IDS: dict[str, int] = {
    friendly_name(team, suffix): (PREMIUM_ID_BASE + offset + match.node - 3 * ROUTE_STRIDE if match.premium
                                  else FRIENDLY_ID_BASE + offset + match.node)
    for team, match in {**FRIENDLY_TEAMS, **PREMIUM_TEAMS}.items() for suffix, _, offset in FRIENDLY_GRADES}


def included_friendlies(goal_chapter: int, matches: bool, grades: int, extra: bool = False) -> dict[str, FriendlyCheck]:
    """The friendly match locations: those of the Extra route only with the matches (`extra` adds the teams the story
    does not put on the route); the Premium ones only when the goal is after the story. `grades` is the option's value
    (0 to 2)."""
    allowed = {grade for _, grade, _ in FRIENDLY_GRADES[:grades + 1]}
    return {name: check for name, check in FRIENDLY_CHECKS.items()
            if check.chapter <= goal_chapter and check.grade in allowed
            and (check.premium or (matches and (extra or not check.extra)))}


def friendly_holds_nothing_needed(check: FriendlyCheck) -> bool:
    """Grade S takes skill, and the teams met outside the story take exploring: nobody should wait after them. The
    route stays offered on the bus up to the final match (research/decisions.md, C85)."""
    return check.extra or check.premium or check.grade == FRIENDLY_GRADES[-1][1]


class ShopGood(NamedTuple):
    shop: int
    map: str
    chapter: int
    rank: int
    """0 for the cheapest good of its shop: the option shop_checks keeps the ranks below its value."""
    item: int
    price: int


# Option shop_checks (research/decisions.md, C100): buying a good the first time sends a check.
SHOP_GOODS: dict[str, ShopGood] = {
    f"{shop.name} - Buy {names[1].decode()}": ShopGood(shop.number, shop.map, shop.chapter, rank, item, price)
    for shop in SHOPS for rank, (item, price, *names) in enumerate(shop.goods)
}


def shop_location_id(good: ShopGood) -> int:
    return SHOP_ID_BASE + 10 * good.shop + good.rank


def included_shop_goods(goal_chapter: int, checks: int) -> dict[str, ShopGood]:
    """Option shop_checks: that many goods of each shop that opens before the goal."""
    return {name: good for name, good in SHOP_GOODS.items() if good.rank < checks and good.chapter <= goal_chapter}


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


CHAPTER_ENDS: dict[str, int] = {chapter_name(chapter): chapter for chapter in range(1, POST_GAME)}


def chapter_end_step(chapter: int) -> int:
    """Story step reached at the end of a chapter. The end of the story (chapter 10) is the step 110000."""
    return (chapter + 1) * 10_000


LOCATION_NAME_TO_ID: dict[str, int] = {
    **{data.name: CHEST_ID_BASE + data.number for data in CHESTS},
    **{name: CHAPTER_ID_BASE + chapter for name, chapter in CHAPTER_ENDS.items()},
    **{name: MATCH_ID_BASE + match.number for name, match in STORY_MATCHES.items()},
    **{name: CHALLENGE_ID_BASE + wins for name, wins in CHALLENGES.items()},
    **{name: GIFT_ID_BASE + gift.item for name, gift in STORY_GIFTS.items()},
    **FRIENDLY_IDS,
    **{name: shop_location_id(good) for name, good in SHOP_GOODS.items()},
}

LOCATION_NAME_GROUPS: dict[str, set[str]] = {
    "Chests": {data.name for data in CHESTS},
    "Story Matches": set(STORY_MATCHES),
    "Chapters": set(CHAPTER_ENDS),
    "Challenges": set(CHALLENGES),
    "Story Gifts": set(STORY_GIFTS),
    "Friendly Matches": {name for name, check in FRIENDLY_CHECKS.items() if not check.grade and not check.premium},
    "Friendly Match Grades": {name for name, check in FRIENDLY_CHECKS.items() if check.grade and not check.premium},
    "Premium Matches": {name for name, check in FRIENDLY_CHECKS.items() if not check.grade and check.premium},
    "Premium Match Grades": {name for name, check in FRIENDLY_CHECKS.items() if check.grade and check.premium},
    "Shops": set(SHOP_GOODS),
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
    return [data for data in CHESTS
            if data.chapter <= min(goal_chapter, LAST_CHAPTER) and data.number not in MISSABLE_CHESTS]


def holds_nothing_needed(data: ChestData, goal_chapter: int) -> bool:
    """A chest the player may no longer reach when its content is needed: no progression goes there."""
    return (not revisitable(data)
            or (goal_chapter >= INSTITUTE_CHAPTER and data.number in VANISHING_CHESTS)
            or (goal_chapter > INSTITUTE_CHAPTER and data.map.startswith(INSTITUTE_MAPS)))


def included_matches(goal_chapter: int) -> dict[str, StoryMatch]:
    return {name: match for name, match in STORY_MATCHES.items() if match.chapter <= min(goal_chapter, LAST_CHAPTER)}


def included_chapter_ends(goal_chapter: int) -> dict[str, int]:
    """The chapters ended before the goal."""
    return {name: chapter for name, chapter in CHAPTER_ENDS.items() if chapter < goal_chapter}


def included_gifts(goal_chapter: int) -> dict[str, StoryGift]:
    return {name: gift for name, gift in STORY_GIFTS.items() if gift.chapter <= min(goal_chapter, LAST_CHAPTER)}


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
    goal = world.goal_chapter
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
    friendlies = included_friendlies(goal, bool(world.options.friendly_matches),
                                     world.options.friendly_match_grades.value,
                                     bool(world.options.friendly_match_extra_teams))
    for name, check in friendlies.items():
        world.get_region(chapter_region(check.chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
        if friendly_holds_nothing_needed(check):
            world.get_location(name).item_rule = lambda item: not item.advancement
    for name, good in included_shop_goods(goal, world.options.shop_checks.value).items():
        world.get_region(chapter_region(good.chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
        world.get_location(name).item_rule = lambda item: not item.advancement  # a purchase costs points to earn first
    for name, chapter in included_chapter_ends(goal).items():
        world.get_region(chapter_region(chapter)).add_locations(
            {name: LOCATION_NAME_TO_ID[name]}, InazumaEleven2Location)
    region = world.get_region(chapter_region(goal))
    event = InazumaEleven2Location(world.player, GOAL_EVENT, None, region)
    event.place_locked_item(InazumaEleven2Item(VICTORY, ItemClassification.progression, None, world.player))
    region.locations.append(event)
