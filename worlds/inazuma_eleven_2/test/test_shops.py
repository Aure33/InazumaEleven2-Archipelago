import asyncio
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock

from .. import ram
from ..client import SHOP_LOCATIONS, InazumaEleven2Client, Snapshot, done_locations
from ..location_data import SHOPS
from ..locations import (CHAPTER_ENDS, LOCATION_NAME_TO_ID, SHOP_GOODS, SHOP_ID_BASE, STORY_MATCHES,
                         included_shop_goods)
from ..shops import ORIGINAL_NAMES, PRICES, bought, name_field, offer_name
from . import InazumaEleven2TestBase


def shop_locations(test: InazumaEleven2TestBase) -> set[str]:
    return {location.name for location in test.multiworld.get_locations(test.player)} & set(SHOP_GOODS)


class TestShopData(InazumaEleven2TestBase):
    run_default_tests = False

    def test_ids_and_names_are_unique(self) -> None:
        self.assertEqual(len(LOCATION_NAME_TO_ID), len(set(LOCATION_NAME_TO_ID.values())))
        self.assertEqual(len(SHOP_GOODS), sum(len(shop.goods) for shop in SHOPS))
        self.assertEqual(len(SHOP_LOCATIONS), len(SHOP_GOODS))
        self.assertTrue(all(location >= SHOP_ID_BASE for location in SHOP_LOCATIONS))

    def test_the_25_shops_with_a_counter_hold_up_to_8_goods_cheapest_first(self) -> None:
        self.assertEqual(len(SHOPS), 25)
        for shop in SHOPS:
            self.assertTrue(1 <= len(shop.goods) <= 8, shop.name)
            prices = [price for _, price, _, _ in shop.goods]
            self.assertEqual(prices, sorted(prices), shop.name)

    def test_keys_and_goods_that_come_later_are_not_sold_here(self) -> None:
        station = next(shop for shop in SHOPS if shop.number == 4)
        self.assertEqual({b"Milk", b"Mineral water", b"Rice ball", b"Cookie bar"},
                         {english for _, _, _, english in station.goods})

    def test_included(self) -> None:
        self.assertFalse(included_shop_goods(10, 0))
        self.assertEqual(len(included_shop_goods(10, 8)), len(SHOP_GOODS))
        self.assertEqual(len(included_shop_goods(10, 1)), len(SHOPS))
        self.assertEqual({good.shop for good in included_shop_goods(1, 8).values()}, {1, 2, 3, 4})

    def test_names_fit_the_table_and_have_a_price(self) -> None:
        for french in (False, True):
            self.assertEqual(set(PRICES), set(ORIGINAL_NAMES[french]))
            for name in ORIGINAL_NAMES[french].values():
                self.assertLess(len(name), ram.ITEM_NAME_SIZE)
        self.assertEqual(ram.ITEM_NAME_SIZE, len(name_field(b"x" * 100)))
        self.assertEqual(b"Sword (Friend)", offer_name("Sword", "Friend").rstrip(b"\0"))

    def test_a_purchase_adds_the_good_and_spends_its_price(self) -> None:
        self.assertTrue(bought(10, 10, 1))
        self.assertTrue(bought(10, 30, 3))
        self.assertFalse(bought(10, 0, 1))  # received from another player, nothing spent
        self.assertFalse(bought(10, 10, 0))  # points spent elsewhere
        self.assertFalse(bought(25, 10, 1))

    def test_nothing_in_the_save_says_a_good_was_bought(self) -> None:
        snapshot = Snapshot(b"mr09i02\0", 20300, bytes(124), bytes(1024), {}, 0)
        self.assertFalse(done_locations(snapshot, set(SHOP_LOCATIONS)))


class TestShopsOff(InazumaEleven2TestBase):
    def test_no_location_by_default(self) -> None:
        self.assertFalse(shop_locations(self))
        self.assertEqual(0, self.world.fill_slot_data()["shop_checks"])


class TestShopChecks(InazumaEleven2TestBase):
    options = {"shop_checks": 3}

    def test_locations_and_slot_data(self) -> None:
        self.assertEqual(shop_locations(self), set(included_shop_goods(10, 3)))
        self.assertEqual(3, self.world.fill_slot_data()["shop_checks"])

    def test_nothing_needed_to_go_on_is_in_a_shop(self) -> None:
        for name in shop_locations(self):
            item = self.world.create_item("Level 1 card key")
            self.assertFalse(self.multiworld.get_location(name, self.player).can_fill(self.multiworld.state, item, False))


class TestShopsBeforeTheGoal(InazumaEleven2TestBase):
    options = {"shop_checks": 8, "goal_chapter": 2}

    def test_only_the_shops_that_open_before_the_goal(self) -> None:
        self.assertEqual(shop_locations(self), set(included_shop_goods(2, 8)))
        self.assertTrue({good.chapter for name, good in SHOP_GOODS.items() if name in shop_locations(self)} <= {1, 2})


class TestOfferName(TestCase):
    def test_points_are_short_enough_for_the_list(self) -> None:
        self.assertEqual(b"35 Friendship (Mark)", offer_name("35 Friendship Points", "Mark").rstrip(b"\0"))


class TestScout(TestCase):
    def test_every_location_of_the_slot(self) -> None:
        """Matches and chapters too: the message of a check needs what they hold."""
        ids = {LOCATION_NAME_TO_ID[name] for name in (*STORY_MATCHES, *CHAPTER_ENDS)} | set(SHOP_LOCATIONS)
        ctx = SimpleNamespace(server_locations=ids, locations_info={}, send_msgs=AsyncMock())
        asyncio.run(InazumaEleven2Client().scout(ctx))
        self.assertEqual(sorted(ids), ctx.send_msgs.await_args.args[0][0]["locations"])

    def test_once_per_connection_and_again_after_a_reconnection(self) -> None:
        client = InazumaEleven2Client()
        ctx = SimpleNamespace(server_locations=set(SHOP_LOCATIONS), locations_info={}, send_msgs=AsyncMock())
        asyncio.run(client.scout(ctx))
        asyncio.run(client.scout(ctx))
        self.assertEqual(1, ctx.send_msgs.await_count)
        ctx.locations_info = {}  # what the context does on a disconnection
        asyncio.run(client.scout(ctx))
        self.assertEqual(2, ctx.send_msgs.await_count)
