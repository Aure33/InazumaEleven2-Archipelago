from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

from BaseClasses import Region

if TYPE_CHECKING:
    from . import InazumaEleven2World


def chapter_region(chapter: int) -> str:
    return f"Chapter {chapter}"


def create_and_connect_regions(world: InazumaEleven2World) -> None:
    # The story is a straight line of chapters: each region holds what can first be reached in that chapter.
    menu = Region(world.origin_region_name, world.player, world.multiworld)
    chapters = [Region(chapter_region(chapter), world.player, world.multiworld)
                for chapter in range(1, world.options.goal_chapter.value + 1)]
    world.multiworld.regions += [menu, *chapters]
    menu.connect(chapters[0])
    for previous, chapter in pairwise(chapters):
        previous.connect(chapter)
