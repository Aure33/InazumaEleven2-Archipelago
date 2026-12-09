from BaseClasses import ItemClassification

from .. import ram
from ..client import Snapshot, done_locations, friendly_done
from ..items import PROGRESSIVE_CHAPTER
from ..locations import CHAOS, FRIENDLY_CHECKS, PREMIUM_TEAMS, POST_GAME, friendly_name, FRIENDLY_IDS, FRIENDLY_TEAMS, LOCATION_NAME_TO_ID, included_friendlies
from . import InazumaEleven2TestBase


def route(node: int, wins: int, grade: int) -> bytes:
    records = bytearray(ram.ROUTE_RECORDS_SIZE)
    records[2 * node:2 * node + 2] = (wins << 5 | grade).to_bytes(2, "little")
    return bytes(records)


def friendly_locations(test: InazumaEleven2TestBase) -> set[str]:
    return {location.name for location in test.multiworld.get_locations(test.player)} & set(FRIENDLY_CHECKS)


STORY_FRIENDLIES = {name for name, check in FRIENDLY_CHECKS.items() if not check.extra and not check.premium}
EXTRA_ROUTE = {name for name, check in FRIENDLY_CHECKS.items() if not check.premium}


class TestFriendlyData(InazumaEleven2TestBase):
    run_default_tests = False

    def test_ids_are_unique_and_places_fit_the_records(self) -> None:
        self.assertEqual(len(LOCATION_NAME_TO_ID), len(set(LOCATION_NAME_TO_ID.values())))
        self.assertEqual(len(FRIENDLY_IDS), 3 * (len(FRIENDLY_TEAMS) + len(PREMIUM_TEAMS)))
        self.assertEqual(len(FRIENDLY_TEAMS), 23)
        self.assertEqual(len(FRIENDLY_TEAMS), len({match.node for match in FRIENDLY_TEAMS.values()}))
        for match in (*FRIENDLY_TEAMS.values(), *PREMIUM_TEAMS.values()):
            self.assertLess(2 * match.node + 1, ram.ROUTE_RECORDS_SIZE)
        self.assertEqual(len(PREMIUM_TEAMS), len({match.node for match in PREMIUM_TEAMS.values()}))

    def test_included(self) -> None:
        self.assertFalse(included_friendlies(10, False, 2))
        self.assertEqual(len(included_friendlies(10, True, 0)), 12)
        self.assertEqual(len(included_friendlies(10, True, 2)), 36)
        self.assertEqual(len(included_friendlies(10, True, 0, True)), 23)
        self.assertEqual(len(included_friendlies(10, True, 2, True)), 69)
        self.assertEqual(len(included_friendlies(9, True, 0, True)), 20)  # Genesis, Kirkwood and Zeus wait for chapter 10
        self.assertEqual(set(included_friendlies(3, True, 1)),
                         {f"Friendly Match - {team}{grade}" for team in ("Occult", "Secret Service")
                          for grade in ("", " (Grade A)")})
        self.assertFalse(included_friendlies(2, True, 2))

    def test_client_reads_wins_and_grades(self) -> None:
        win, grade_a, grade_s = (FRIENDLY_CHECKS[f"Friendly Match - Occult{suffix}"]
                                 for suffix in ("", " (Grade A)", " (Grade S)"))
        # 44 is the value the game wrote for a first win 5-0: 1 win, grade S (research/decisions.md, C82).
        self.assertEqual(int.from_bytes(route(5, 1, 12)[10:12], "little"), 44)
        for grade, expected in ((0, [True, False, False]), (4, [True, False, False]), (8, [True, True, False]),
                                (12, [True, True, True])):
            self.assertEqual([friendly_done(route(5, 1, grade), check) for check in (win, grade_a, grade_s)], expected)
        self.assertFalse(friendly_done(route(5, 0, 12), win))
        self.assertFalse(friendly_done(route(7, 1, 12), win))

    def test_done_locations(self) -> None:
        snapshot = Snapshot(b"mr99i03\0", 70149, bytes(124), bytes(1024), {}, 0, route=route(7, 2, 8))
        self.assertEqual(done_locations(snapshot, set(FRIENDLY_IDS.values())),
                         {FRIENDLY_IDS["Friendly Match - Secret Service"],
                          FRIENDLY_IDS["Friendly Match - Secret Service (Grade A)"]})


class TestFriendlyExtraTeams(InazumaEleven2TestBase):
    options = {"friendly_matches": True, "friendly_match_grades": "a_and_s", "friendly_match_extra_teams": True}

    def test_every_team_is_a_location_and_holds_nothing_needed(self) -> None:
        self.assertEqual(friendly_locations(self), EXTRA_ROUTE)
        self.assertEqual(self.world.fill_slot_data()["friendly_extra_teams"], 1)
        needed = self.world.create_item(PROGRESSIVE_CHAPTER)
        for name, check in FRIENDLY_CHECKS.items():
            if check.extra:
                self.assertFalse(self.world.get_location(name).item_rule(needed), name)

    def test_a_team_waits_for_its_chapter(self) -> None:
        self.assertFalse(self.can_reach_location("Friendly Match - Kirkwood"))
        self.collect_by_name([PROGRESSIVE_CHAPTER] * 8)
        self.assertFalse(self.can_reach_location("Friendly Match - Kirkwood"))
        self.collect_by_name([PROGRESSIVE_CHAPTER] + [f"Level {level} card key" for level in range(1, 5)])
        self.assertTrue(self.can_reach_location("Friendly Match - Kirkwood"))


class TestFriendlyExtraTeamsNeedTheMatches(InazumaEleven2TestBase):
    options = {"friendly_match_extra_teams": True}

    def test_nothing_without_the_matches(self) -> None:
        self.assertFalse(friendly_locations(self))
        self.assertEqual(self.world.fill_slot_data()["friendly_extra_teams"], 0)


class TestFriendlyExtraTeamsOff(InazumaEleven2TestBase):
    options = {"friendly_matches": True}

    def test_only_the_story_teams(self) -> None:
        self.assertEqual(len(friendly_locations(self)), 12)


class TestFriendlyOff(InazumaEleven2TestBase):
    options = {"friendly_match_grades": "a_and_s"}

    def test_no_location_without_the_matches(self) -> None:
        self.assertFalse(friendly_locations(self))
        self.assertEqual(self.world.fill_slot_data()["friendly_match_grades"], 0)


class TestFriendlyGrades(InazumaEleven2TestBase):
    options = {"friendly_matches": True, "friendly_match_grades": "a_and_s"}

    def test_locations_and_slot_data(self) -> None:
        self.assertEqual(friendly_locations(self), STORY_FRIENDLIES)
        slot_data = self.world.fill_slot_data()
        self.assertEqual((slot_data["friendly_matches"], slot_data["friendly_match_grades"]), (1, 2))

    def test_nothing_needed_behind_grade_s(self) -> None:
        needed = self.world.create_item(PROGRESSIVE_CHAPTER)
        self.assertEqual(needed.classification, ItemClassification.progression)
        for name in STORY_FRIENDLIES:
            allowed = FRIENDLY_CHECKS[name].grade < 12
            self.assertEqual(self.world.get_location(name).item_rule(needed), allowed, name)

    def test_a_team_waits_for_its_chapter(self) -> None:
        self.assertFalse(self.can_reach_location("Friendly Match - Alpine"))
        self.collect_by_name([PROGRESSIVE_CHAPTER])
        self.assertTrue(self.can_reach_location("Friendly Match - Alpine"))


class TestPremiumRouteGoal(InazumaEleven2TestBase):
    options = {"goal": "premium_route", "friendly_match_grades": "a_and_s"}

    def test_the_whole_story_then_the_premium_teams(self) -> None:
        premium = {name for name, check in FRIENDLY_CHECKS.items() if check.premium}
        self.assertEqual(len(PREMIUM_TEAMS), 35)
        self.assertEqual(len(premium), 105)
        self.assertEqual(friendly_locations(self), premium)  # the Extra route's teams need the option Friendly Matches
        data = self.world.fill_slot_data()
        self.assertEqual((data["goal_chapter"], data["goal_premium_route"], data["goal_story_step"]), (POST_GAME, 1, 0))
        self.assertEqual(data["friendly_match_grades"], 2)
        names = {location.name for location in self.multiworld.get_locations(self.player) if location.address}
        self.assertIn("Chapter 10 Completed", names)

    def test_nothing_needed_is_placed_in_a_premium_match(self) -> None:
        needed = self.world.create_item(PROGRESSIVE_CHAPTER)
        for name, check in FRIENDLY_CHECKS.items():
            if check.premium:
                self.assertFalse(self.world.get_location(name).item_rule(needed), name)

    def test_the_premium_matches_come_after_the_story(self) -> None:
        chaos = friendly_name(CHAOS)
        self.assertFalse(self.can_reach_location(chaos))
        self.collect_by_name([f"Level {level} card key" for level in range(1, 5)])
        self.collect([self.world.create_item(PROGRESSIVE_CHAPTER) for _ in range(8)])
        self.assertFalse(self.can_reach_location(chaos))
        self.collect(self.world.create_item(PROGRESSIVE_CHAPTER))
        self.assertTrue(self.can_reach_location(chaos))

    def test_the_goal_is_to_beat_chaos(self) -> None:
        chaos = FRIENDLY_CHECKS[friendly_name(CHAOS)]
        self.assertEqual(chaos.node, 126 + 21)
        self.assertEqual(FRIENDLY_IDS[friendly_name(CHAOS)], 10_021)
        self.assertEqual(FRIENDLY_IDS[friendly_name("New Zeus", " (Grade S)")], 10_000 + 200 + 42 + 17)
        self.assertFalse(friendly_done(route(chaos.node, 0, 0), chaos))
        self.assertTrue(friendly_done(route(chaos.node, 1, 4), chaos))


class TestPremiumGoalWithTheMatches(InazumaEleven2TestBase):
    options = {"goal": "premium_route", "friendly_matches": True}

    def test_both_routes_are_locations(self) -> None:
        self.assertEqual(friendly_locations(self), {name for name, check in FRIENDLY_CHECKS.items()
                                                    if not check.grade and not check.extra})
