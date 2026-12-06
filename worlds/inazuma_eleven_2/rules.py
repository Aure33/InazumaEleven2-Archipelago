from __future__ import annotations

from typing import TYPE_CHECKING

from rule_builder.rules import Has, HasAll

from .items import CARD_KEYS
from .locations import (AFTER_THE_INSTITUTE_DOORS, GOAL_EVENT, INSTITUTE_CHAPTER, VICTORY, chapter_name,
                        included_chests)
from .regions import chapter_region

if TYPE_CHECKING:
    from . import InazumaEleven2World


def set_all_rules(world: InazumaEleven2World) -> None:
    goal = world.options.goal_chapter.value
    # A chest behind a locked door or a security door needs its keys: the game checks the bag.
    for data in included_chests(goal):
        if data.keys:
            world.set_rule(world.get_location(data.name), HasAll(*data.keys))
    # The story itself goes through the institute's four security doors: what comes after them needs every card.
    cards = HasAll(*CARD_KEYS)
    if goal >= INSTITUTE_CHAPTER:
        for name, doors in AFTER_THE_INSTITUTE_DOORS.items():
            world.set_rule(world.get_location(name), HasAll(*CARD_KEYS[:doors]))
        if goal == INSTITUTE_CHAPTER:
            world.set_rule(world.get_location(GOAL_EVENT), cards)
        else:
            world.set_rule(world.get_location(chapter_name(INSTITUTE_CHAPTER)), cards)
            world.set_rule(world.get_entrance(f"{chapter_region(INSTITUTE_CHAPTER)} -> "
                                              f"{chapter_region(INSTITUTE_CHAPTER + 1)}"), cards)
    world.set_completion_rule(Has(VICTORY))
