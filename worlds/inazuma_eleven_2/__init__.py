from typing import Any

from BaseClasses import Tutorial
from Options import PerGameCommonOptions
from worlds.AutoWorld import WebWorld, World

from . import items, locations, regions, rules


class InazumaEleven2WebWorld(WebWorld):
    game = items.GAME_NAME
    theme = "grass"
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Inazuma Eleven 2 for Archipelago.",
            "English",
            "setup_en.md",
            "setup/en",
            ["Aure33"],
        ),
    ]


class InazumaEleven2World(World):
    """
    Inazuma Eleven 2 is a football RPG for the Nintendo DS, in two versions, Firestorm and Blizzard. Raimon Jr High has
    been destroyed by aliens who challenge the world to football matches: Mark Evans travels across Japan to build a
    team that can beat them.
    """

    game = items.GAME_NAME
    web = InazumaEleven2WebWorld()
    options_dataclass = PerGameCommonOptions

    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_groups = items.ITEM_NAME_GROUPS
    location_name_groups = locations.LOCATION_NAME_GROUPS

    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self, locations.original_contents())

    def create_item(self, name: str) -> items.InazumaEleven2Item:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.FILLER_ITEM

    def fill_slot_data(self) -> dict[str, Any]:
        # The client sends the goal when the story step reaches this value.
        return {"goal_story_step": locations.GOAL_STORY_STEP}
