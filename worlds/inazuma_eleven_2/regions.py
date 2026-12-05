from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Region

if TYPE_CHECKING:
    from . import InazumaEleven2World

CHAPTER_1 = "Chapter 1"


def create_and_connect_regions(world: InazumaEleven2World) -> None:
    menu = Region(world.origin_region_name, world.player, world.multiworld)
    chapter = Region(CHAPTER_1, world.player, world.multiworld)
    world.multiworld.regions += [menu, chapter]
    menu.connect(chapter)
