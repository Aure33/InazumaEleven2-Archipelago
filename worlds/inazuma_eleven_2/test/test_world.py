from collections import Counter

from BaseClasses import ItemClassification

from ..items import ITEM_NAME_TO_ID, classification
from ..location_data import CHESTS, ITEMS, POINTS
from ..locations import LOCATION_NAME_TO_ID, STORY_MATCHES, included_chests
from . import InazumaEleven2TestBase


class TestChapterOne(InazumaEleven2TestBase):
    def test_locations_are_the_chapter_one_chests_and_matches(self) -> None:
        names = {location.name for location in self.multiworld.get_locations(self.player) if location.address}
        self.assertEqual({data.name for data in included_chests()} | set(STORY_MATCHES), names)

    def test_pool_holds_the_original_items(self) -> None:
        pool = Counter(item.name for item in self.multiworld.itempool if item.player == self.player)
        self.assertGreaterEqual(pool, Counter(data.fire[0] for data in included_chests()))
        self.assertEqual(1, pool["Secret warehouse key"])

    def test_warehouse_chests_need_the_key(self) -> None:
        locked = [data.name for data in included_chests() if data.keys]
        self.assertEqual(2, len(locked))
        self.assertAccessDependency(locked, [["Secret warehouse key"]], only_check_listed=True)


class TestData(InazumaEleven2TestBase):
    run_default_tests = False

    def test_ids_are_unique(self) -> None:
        for table in (ITEM_NAME_TO_ID, LOCATION_NAME_TO_ID):
            self.assertEqual(len(table), len(set(table.values())))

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
