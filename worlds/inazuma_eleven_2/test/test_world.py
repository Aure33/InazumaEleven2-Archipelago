from collections import Counter

from BaseClasses import ItemClassification

from ..items import CARD_KEYS, ITEM_NAME_TO_ID, classification
from ..location_data import CHESTS, ITEMS, POINTS
from ..locations import (CHALLENGES, CHAPTER_ENDS, GIFT_ITEM_NAMES, STORY_CHALLENGES, STORY_GIFTS, included_challenges,
                         included_gifts, GOAL_EVENT, LOCATION_NAME_TO_ID, MISSABLE_CHESTS, STORY_MATCHES,
                         INSTITUTE_MAPS, VANISHING_CHESTS, VICTORY, included_chapter_ends, included_chests,
                         included_matches, included_shop_goods, revisitable, FRIENDLY_CHECKS, SHOP_GOODS)
from . import InazumaEleven2TestBase


class WorldContents:
    """Checks shared by the goal chapters (mixed into a test base)."""

    def check_locations_and_pool(self) -> None:
        goal = self.world.options.goal_chapter.value
        names = {location.name for location in self.multiworld.get_locations(self.player) if location.address}
        expected = ({data.name for data in included_chests(goal)} | set(included_matches(goal))
                    | set(included_chapter_ends(goal))
                    | set(included_challenges(goal, self.world.options.challenge_wins.value))
                    | set(included_gifts(goal))
                    | set(included_shop_goods(goal, self.world.options.shop_checks.value)))
        self.assertEqual(expected, names)
        pool = Counter(item.name for item in self.multiworld.itempool if item.player == self.player)
        self.assertEqual(len(names), sum(pool.values()))
        self.assertGreaterEqual(pool, Counter(data.fire[0] for data in included_chests(goal)))
        for gift in included_gifts(goal).values():
            self.assertEqual(int(gift.shuffled), pool[GIFT_ITEM_NAMES.get(gift.item, "")], gift)
        for key in {key for data in included_chests(goal) for key in data.keys}:
            self.assertEqual(1, pool[key], key)


class TestWholeStory(WorldContents, InazumaEleven2TestBase):
    def test_contents(self) -> None:
        self.check_locations_and_pool()
        for key in CARD_KEYS:
            self.assertEqual(1, len([i for i in self.multiworld.itempool if i.name == key]), key)

    def test_goal_step(self) -> None:
        self.assertEqual(110_000, self.world.fill_slot_data()["goal_story_step"])

    def test_after_the_institute_needs_every_card(self) -> None:
        locations = ["Genesis Match (Chapter 9)", "Chapter 9 Completed", "Agents Challenge (Chapter 10)"]
        for card in CARD_KEYS:
            self.assertAccessDependency(locations, [[card]], only_check_listed=True)

    def test_robot_guards_need_the_first_two_cards(self) -> None:
        # The crystal room is on the 2nd floor, behind the doors 1 and 2 only (C69).
        for card in CARD_KEYS[:2]:
            self.assertAccessDependency(["Robot Guards Match"], [[card]], only_check_listed=True)
        self.collect_all_but(list(CARD_KEYS[2:]))
        self.assertTrue(self.can_reach_location("Robot Guards Match"))
        self.assertFalse(self.can_reach_location("Genesis Match (Chapter 9)"))

    def test_places_the_player_may_not_come_back_to_hold_nothing_needed(self) -> None:
        card = self.world.create_item("Level 1 card key")
        for data in included_chests(10):
            location = self.multiworld.get_location(data.name, self.player)
            if not revisitable(data):
                self.assertFalse(location.item_rule(card), data.name)

    def test_regions_outside_tokyo_can_hold_what_is_needed(self) -> None:
        card = self.world.create_item("Level 1 card key")
        nara = next(data for data in included_chests(10) if data.map.startswith("mr09"))
        self.assertTrue(self.multiworld.get_location(nara.name, self.player).item_rule(card))

    def test_the_institute_holds_nothing_needed_after_chapter_9(self) -> None:
        card = self.world.create_item("Level 1 card key")
        institute = [data for data in included_chests(10) if data.map.startswith(INSTITUTE_MAPS)]
        self.assertTrue(institute)
        for data in institute:
            self.assertFalse(self.multiworld.get_location(data.name, self.player).item_rule(card), data.name)

    def test_raimon_chests_that_vanish_hold_nothing_needed(self) -> None:
        card = self.world.create_item("Level 1 card key")
        for data in included_chests(10):
            if data.number in VANISHING_CHESTS:
                self.assertFalse(self.multiworld.get_location(data.name, self.player).item_rule(card), data.name)

    def test_missable_chests_are_not_locations(self) -> None:
        self.assertEqual(set(), MISSABLE_CHESTS & {data.number for data in included_chests(10)})

    def test_no_chest_needs_the_key_it_holds(self) -> None:
        for data in included_chests(10):
            self.assertNotIn(data.fire[0], data.keys, data.name)


class TestChapterOne(WorldContents, InazumaEleven2TestBase):
    options = {"goal_chapter": 1}

    def test_contents(self) -> None:
        self.check_locations_and_pool()
        self.assertEqual({}, included_chapter_ends(1))
        self.assertEqual(20_000, self.world.fill_slot_data()["goal_story_step"])

    def test_warehouse_chests_need_the_key(self) -> None:
        locked = [data.name for data in included_chests(1) if data.keys]
        self.assertEqual(2, len(locked))
        self.assertAccessDependency(locked, [["Secret warehouse key"]], only_check_listed=True)


class TestChapterNine(InazumaEleven2TestBase):
    options = {"goal_chapter": 9}

    def test_goal_needs_every_card(self) -> None:
        self.collect_all_but([CARD_KEYS[0], VICTORY])
        self.assertFalse(self.can_reach_location(GOAL_EVENT))
        self.collect_by_name(CARD_KEYS[0])
        self.assertTrue(self.can_reach_location(GOAL_EVENT))

    def test_the_institute_can_hold_what_is_needed(self) -> None:
        # The story ends in chapter 9, while the institute is still on the world map.
        card = self.world.create_item("Level 1 card key")
        for data in included_chests(9):
            if data.map.startswith(INSTITUTE_MAPS):
                self.assertTrue(self.multiworld.get_location(data.name, self.player).item_rule(card), data.name)


class TestChallenges(WorldContents, InazumaEleven2TestBase):
    options = {"challenge_wins": 10, "goal_chapter": 2}

    def test_contents(self) -> None:
        self.check_locations_and_pool()
        self.assertEqual(10, self.world.fill_slot_data()["challenge_wins"])
        for name in CHALLENGES:
            self.assertEqual("Chapter 2", self.world.get_location(name).parent_region.name)


class TestChallengesWithChapterOneGoal(WorldContents, InazumaEleven2TestBase):
    options = {"challenge_wins": 5, "goal_chapter": 1}

    def test_no_challenge_before_chapter_two(self) -> None:
        self.check_locations_and_pool()
        self.assertEqual(0, self.world.fill_slot_data()["challenge_wins"])


class TestData(InazumaEleven2TestBase):
    run_default_tests = False

    def test_ids_are_unique(self) -> None:
        for table in (ITEM_NAME_TO_ID, LOCATION_NAME_TO_ID):
            self.assertEqual(len(table), len(set(table.values())))
        self.assertEqual(len(LOCATION_NAME_TO_ID),
                         len(CHESTS) + len(STORY_MATCHES) + len(CHAPTER_ENDS) + len(CHALLENGES) + len(STORY_GIFTS)
                         + len(FRIENDLY_CHECKS) + len(SHOP_GOODS))

    def test_gifts_belong_to_their_chapter(self) -> None:
        for name, gift in STORY_GIFTS.items():
            self.assertTrue(gift.chapter * 10_000 < gift.story_step <= (gift.chapter + 1) * 10_000, name)
            if gift.shuffled:
                self.assertEqual(ITEM_NAME_TO_ID[GIFT_ITEM_NAMES[gift.item]], gift.item, name)

    def test_story_challenges_are_story_matches(self) -> None:
        numbers = {match.number for match in STORY_MATCHES.values()}
        self.assertLessEqual(STORY_CHALLENGES, numbers)

    def test_story_steps_belong_to_their_chapter(self) -> None:
        for name, match in STORY_MATCHES.items():
            self.assertTrue(match.chapter * 10_000 < match.story_step <= (match.chapter + 1) * 10_000, name)

    def test_every_chest_content_is_an_item(self) -> None:
        for data in CHESTS:
            for name, quantity in (data.fire, data.blizzard):
                self.assertIn(name, ITEM_NAME_TO_ID, data.name)
                self.assertGreater(quantity, 0, data.name)

    def test_keys_and_card_keys_are_progression(self) -> None:
        keys = [name for name, (_, kind) in ITEMS.items() if kind == "key"]
        self.assertEqual(6, len(keys))
        for name in keys:
            self.assertEqual(ItemClassification.progression, classification(name))
        for name in POINTS:
            self.assertEqual(ItemClassification.filler, classification(name))
