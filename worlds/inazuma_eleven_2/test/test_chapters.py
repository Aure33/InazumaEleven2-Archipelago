import unittest

from ..chapters import QUIET_STEPS, held_step, items_needed, reachable_chapter, step_to_write
from ..items import PROGRESSIVE_CHAPTER, PROGRESSIVE_CHAPTER_ID
from ..client import STORY_STEPS, Snapshot, received_writes
from ..locations import CHALLENGES, STORY_GIFTS
from . import InazumaEleven2TestBase


class TestHolding(unittest.TestCase):
    def test_held_at_the_start_of_a_chapter_without_its_item(self) -> None:
        self.assertEqual((30149, 3, True), step_to_write(30150, 1, 10))
        self.assertIsNone(step_to_write(30150, 2, 10))

    def test_released_when_the_item_arrives(self) -> None:
        self.assertIsNone(step_to_write(30149, 1, 10))
        self.assertEqual((30150, 3, False), step_to_write(30149, 2, 10))

    def test_never_rewound_and_nothing_after_the_goal(self) -> None:
        self.assertIsNone(step_to_write(30170, 0, 10))
        self.assertIsNone(step_to_write(30150, 0, 2))

    def test_holding_hides_no_location_already_done(self) -> None:
        for chapter in QUIET_STEPS:
            self.assertGreaterEqual(held_step(chapter), chapter * 10_000)
            for step in STORY_STEPS.values():
                self.assertEqual(held_step(chapter) >= step, QUIET_STEPS[chapter] >= step, (chapter, step))
        self.assertTrue(STORY_GIFTS)

    def test_tracker_chapter_follows_the_items(self) -> None:
        self.assertEqual(3, reachable_chapter(4, 2))
        self.assertEqual(4, reachable_chapter(4, 9))

    def test_the_item_writes_nothing_in_the_game(self) -> None:
        snapshot = Snapshot(b"mr99i03\0", 20129, bytes(124), bytes(1024),
                            {"Prestige Points": 0, "Friendship Points": 0}, 0)
        self.assertEqual(({}, {}), received_writes(snapshot, [PROGRESSIVE_CHAPTER_ID]))


class TestProgressiveWorld(InazumaEleven2TestBase):
    options = {"challenge_wins": 10}

    def test_one_item_per_chapter_after_the_first(self) -> None:
        pool = [item for item in self.multiworld.itempool if item.name == PROGRESSIVE_CHAPTER]
        self.assertEqual(items_needed(10), len(pool))
        self.assertTrue(all(item.advancement for item in pool))
        self.assertEqual(1, self.world.fill_slot_data()["progressive_chapters"])

    def test_each_chapter_needs_its_items(self) -> None:
        self.collect_all_but([PROGRESSIVE_CHAPTER])
        chapters = [item for item in self.multiworld.itempool if item.name == PROGRESSIVE_CHAPTER]
        self.assertFalse(self.can_reach_location("Secret Service Match"))
        self.collect(chapters[:1])
        self.assertTrue(self.can_reach_location("Secret Service Match"))
        self.assertFalse(self.can_reach_location("Alpine Match"))
        self.collect(chapters[1:])
        self.assertTrue(self.can_reach_location("??? Challenge (Chapter 10)"))

    def test_challenge_tiers_hold_nothing_needed(self) -> None:
        item = self.world.create_item(PROGRESSIVE_CHAPTER)
        for name in CHALLENGES:
            self.assertFalse(self.multiworld.get_location(name, self.player).item_rule(item), name)


class TestStoryNeverHeld(InazumaEleven2TestBase):
    options = {"progressive_chapters": False}

    def test_no_item_and_chapters_open(self) -> None:
        self.assertNotIn(PROGRESSIVE_CHAPTER, [item.name for item in self.multiworld.itempool])
        self.assertTrue(self.can_reach_location("Secret Service Match"))
        self.assertEqual(0, self.world.fill_slot_data()["progressive_chapters"])
