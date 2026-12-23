import os
from typing import Any, ClassVar

from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, Type, components

from . import client as client  # importing the module registers the BizHawk client
from . import chapters, items, locations, regions, rules
from .options import InazumaEleven2Options
from .rom import InazumaEleven2ProcedurePatch, InazumaEleven2Settings


def launch_minimap_tool() -> None:
    from .minimap_tool import launch
    launch()


components.append(Component(
    "Inazuma Eleven 2 PopTracker maps", func=launch_minimap_tool, component_type=Type.TOOL,
    description="Adds the game's maps to the PopTracker pack of a dev build, from your own ROM."))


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
    options_dataclass = InazumaEleven2Options
    options: InazumaEleven2Options
    settings_key = "inazuma_eleven_2_settings"
    settings: ClassVar[InazumaEleven2Settings]

    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_groups = items.ITEM_NAME_GROUPS
    location_name_groups = locations.LOCATION_NAME_GROUPS

    goal_chapter: int
    """The chapter whose region holds the goal: the Goal Chapter option, or the part after the story (11)."""

    def generate_early(self) -> None:
        premium = self.options.goal == self.options.goal.option_premium_route
        self.goal_chapter = locations.POST_GAME if premium else self.options.goal_chapter.value

    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        goal = self.goal_chapter
        contents = locations.original_contents(goal)
        if self.options.progressive_chapters:
            contents += [items.PROGRESSIVE_CHAPTER] * chapters.items_needed(goal)
        items.create_all_items(self, contents)

    def create_item(self, name: str) -> items.InazumaEleven2Item:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.FILLER_ITEM

    def generate_output(self, output_directory: str) -> None:
        # The patch holds no change to the game: opening it starts BizHawk with the ROM and the BizHawk Client.
        patch = InazumaEleven2ProcedurePatch(player=self.player, player_name=self.player_name)
        patch.write(os.path.join(output_directory,
                                 f"{self.multiworld.get_out_file_name_base(self.player)}{patch.patch_file_ending}"))

    def fill_slot_data(self) -> dict[str, Any]:
        # The client sends the goal when the story step reaches goal_story_step; the tracker pack reads goal_chapter.
        goal = self.goal_chapter
        premium = goal == locations.POST_GAME
        # DeathLink: a defeat is a death; a received death loses the match, or else applies the penalty.
        # The client holds each new chapter until its Progressive Chapter item is received (chapters.py).
        return {"goal_chapter": goal, "goal_story_step": 0 if premium else locations.chapter_end_step(goal),
                "goal_premium_route": int(premium),
                "progressive_chapters": self.options.progressive_chapters.value,
                "challenge_wins": len(locations.included_challenges(goal, self.options.challenge_wins.value)),
                "friendly_matches": self.options.friendly_matches.value,
                "friendly_match_grades": (self.options.friendly_match_grades.value
                                          if self.options.friendly_matches or premium else 0),
                "friendly_extra_teams": int(bool(self.options.friendly_matches and self.options.friendly_match_extra_teams)),
                # Experience in percent: the client patches the game's gain instruction (experience.py).
                "exp_multiplier": self.options.exp_multiplier.value,
                # Goods per shop that are checks (shops.py); the PopTracker pack shows those.
                "shop_checks": self.options.shop_checks.value,
                "death_link": self.options.death_link.value,
                "death_link_penalty": self.options.death_link_penalty.value}
