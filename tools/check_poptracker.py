"""Check that the built PopTracker pack has the same locations, ids and logic as the world (issue #15).

For each goal chapter, the world is generated with 0, 3 and 10 challenge wins tiers (and friendly matches off, with
grade A, with grades A and S), and the locations the pack shows
are compared with the world's. With 10 tiers, for each of the 64 sets of keys and card keys and each story chapter up to
the goal (with the Progressive Chapter items that open it), the locations the world can reach are compared with the ones
the pack shows as available, with the story chapter set to that chapter (PopTracker
rules: any rule of the list, each rule a comma-separated list of codes that are all needed, "code:n" a count of at least
n). Also checked: the location ids of scripts/mapping.lua and the item codes.
Run after tools/build_poptracker.py, with the Python of the Archipelago clone:
    ~/Coding/ArchipelagoRom/Archipelago/.venv/bin/python tools/check_poptracker.py
"""
from __future__ import annotations

import itertools
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ARCHIPELAGO = Path(os.environ.get("ARCHIPELAGO", Path.home() / "Coding/ArchipelagoRom/Archipelago"))
PACK = REPO / "build/poptracker/inazuma_eleven_2"
sys.path.insert(0, str(ARCHIPELAGO))
os.chdir(ARCHIPELAGO)

from BaseClasses import CollectionState
from test.general import setup_multiworld

from worlds.inazuma_eleven_2 import InazumaEleven2World
from worlds.inazuma_eleven_2.items import ITEM_NAME_TO_ID, PROGRESSION_ITEMS, PROGRESSIVE_CHAPTER
from worlds.inazuma_eleven_2.locations import LOCATION_NAME_TO_ID

Counts = dict[str, int]


def rule_met(rule: str, counts: Counts) -> bool:
    for code in filter(None, rule.split(",")):
        name, _, need = code.partition(":")
        if counts.get(name, 0) < int(need or 1):
            return False
    return True


def rules_met(rules: list[str], counts: Counts) -> bool:
    return not rules or any(rule_met(rule, counts) for rule in rules)


def pack_locations() -> dict[str, dict]:
    found: dict[str, dict] = {}

    def walk(entries: list[dict]) -> None:
        for entry in entries:
            if "sections" in entry:
                found[entry["name"]] = entry
            walk(entry.get("children", []))

    walk(json.loads((PACK / "locations/locations.json").read_text()))
    return found


def mappings() -> tuple[dict[int, str], dict[int, str]]:
    lua = (PACK / "scripts/mapping.lua").read_text()
    items_part, locations_part = lua.split("LOCATION_MAPPING", 1)
    items = {int(n): code for n, code in re.findall(r'\[(\d+)\] = "([^"]+)"', items_part)}
    locations = {int(n): path for n, path in re.findall(r'\[(\d+)\] = "@(.+)/[^/"]+"', locations_part)}
    return items, locations


def main() -> int:
    errors: list[str] = []
    locations = pack_locations()
    item_mapping, location_mapping = mappings()
    if set(item_mapping) != {ITEM_NAME_TO_ID[name] for name in PROGRESSION_ITEMS}:
        errors.append(f"ITEM_MAPPING: {sorted(item_mapping)}")
    code_of = {name: item_mapping[ITEM_NAME_TO_ID[name]] for name in PROGRESSION_ITEMS}
    for location_id, name in location_mapping.items():
        if LOCATION_NAME_TO_ID.get(name) != location_id:
            errors.append(f"LOCATION_MAPPING: {location_id} -> {name}")
        if name not in locations:
            errors.append(f"not in locations.json: {name}")
    if set(location_mapping.values()) != set(locations):
        errors.append(f"in locations.json, not mapped: {sorted(set(locations) - set(location_mapping.values()))}")

    checked = 0
    for goal, tiers in itertools.product(range(1, 12), (0, 3, 10)):  # goal 11: the Premium routes
        grades = {0: 0, 3: 1, 10: 2}[tiers]  # friendly matches: off, with grade A, with grades A and S
        shops = {0: 0, 3: 3, 10: 8}[tiers]  # goods per shop
        world_options = {"goal_chapter": min(goal, 10), "goal": "premium_route" if goal == 11 else "chapter",
                         "challenge_wins": tiers, "friendly_matches": tiers > 0,
                         "friendly_match_grades": grades, "friendly_match_extra_teams": tiers == 10,
                         "shop_checks": shops}
        multiworld = setup_multiworld(InazumaEleven2World, options=world_options)
        world_names = {location.name for location in multiworld.get_locations(1) if location.address is not None}
        slot_data = multiworld.worlds[1].fill_slot_data()
        base = {"goalch": goal, "chapter": min(goal, 10), "challenges": slot_data["challenge_wins"],
                "friendly": slot_data["friendly_matches"], "grades": slot_data["friendly_match_grades"],
                "extra": slot_data["friendly_extra_teams"], "premium": slot_data["goal_premium_route"],
                "shops": slot_data["shop_checks"]}
        shown = {name for name, entry in locations.items() if rules_met(entry.get("visibility_rules", []), base)}
        if shown != world_names:
            errors.append(f"goal {goal}, {tiers} tiers: shown, not in the world: {sorted(shown - world_names)}; "
                          f"in the world, hidden: {sorted(world_names - shown)}")
        if tiers != 10:
            continue  # the logic once, with every location
        for chapter, size in itertools.product(range(1, min(goal, 10) + 1), range(len(PROGRESSION_ITEMS) + 1)):
            for keys in itertools.combinations(sorted(PROGRESSION_ITEMS), size):
                state = CollectionState(multiworld)
                for name in keys + (PROGRESSIVE_CHAPTER,) * (chapter - 1):
                    state.collect(multiworld.worlds[1].create_item(name), prevent_sweep=True)
                reached = {location.name for location in multiworld.get_reachable_locations(state, 1)
                           if location.address is not None}
                counts = base | {"chapter": chapter} | {code_of[name]: 1 for name in keys}
                available = {name for name in shown if rules_met(locations[name].get("access_rules", []), counts)}
                if reached != available:
                    errors.append(f"goal {goal}, chapter {chapter}, keys {keys}: world only "
                                  f"{sorted(reached - available)}; pack only {sorted(available - reached)}")
                checked += 1
    for error in errors[:20]:
        print(error)
    print(f"{len(locations)} pack locations, {checked} key sets x chapters x goals compared, {len(errors)} difference(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
