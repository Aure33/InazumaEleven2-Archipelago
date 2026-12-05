from __future__ import annotations

from typing import TYPE_CHECKING

from rule_builder.rules import Has, HasAll

from .locations import VICTORY, included_chests

if TYPE_CHECKING:
    from . import InazumaEleven2World


def set_all_rules(world: InazumaEleven2World) -> None:
    # A chest behind a locked door needs its key: the door checks the bag.
    for data in included_chests():
        if data.keys:
            world.set_rule(world.get_location(data.name), HasAll(*data.keys))
    world.set_completion_rule(Has(VICTORY))
