import struct
import unittest

from .. import ram
from ..client import (BLIZZARD_CHESTS, FIRESTORM_CHESTS, Contents, Snapshot, chapter_of, done_locations,
                      gift_take_backs, given_amount,
                      in_game, key_quantities, newly_opened, received_writes, release_of, tracker_keys)
from ..chest_text import WORDS, chest_in_reach, message, player_position
from ..experience import EXP_WORDS, exp_word, needs_patch
from ..items import ITEM_NAME_TO_ID
from ..location_data import CHEST_POSITIONS, CHESTS
from ..locations import CHEST_ID_BASE, LOCATION_NAME_TO_ID, STORY_GIFTS
from ..options import ExpMultiplier
from ..rom import check_header


def snapshot(**changes) -> Snapshot:
    base = Snapshot(b"mr02b05\0", 10500, bytes(ram.OPENED_CHESTS_SIZE), bytes(ram.INVENTORY_SIZE),
                    {"Prestige Points": 0, "Friendship Points": 0}, 0)
    return base._replace(**changes)


def with_chest(number: int) -> bytes:
    chests = bytearray(ram.OPENED_CHESTS_SIZE)
    chests[number // 8] |= 1 << (number % 8)
    return bytes(chests)


def header(code: bytes) -> bytes:
    data = bytearray(0x20)
    data[:12] = ram.TITLE
    data[0x0C:0x10] = code
    data[0x10:0x12] = ram.MAKER
    return bytes(data)


class TestRelease(unittest.TestCase):
    def test_four_releases(self) -> None:
        for code, blizzard, shift in ((b"BEEP", False, 0), (b"BEBP", True, 0), (b"BEEF", False, 0x620),
                                      (b"BEBF", True, 0x620)):
            release = release_of(header(code))
            self.assertEqual(blizzard, release.blizzard, code)
            self.assertEqual(ram.INVENTORY + shift, release.at.inventory, code)
            check_header(header(code))

    def test_other_games_are_refused(self) -> None:
        self.assertIsNone(release_of(header(b"YEEP")))  # the first Inazuma Eleven
        with self.assertRaises(ValueError):
            check_header(header(b"YEEP"))


class TestTracker(unittest.TestCase):
    def test_chapter_from_the_story_step(self) -> None:
        self.assertEqual([1, 1, 2, 10, 10], [chapter_of(step) for step in (0, 19999, 20000, 100000, 110000)])

    def test_keys_are_per_slot(self) -> None:
        self.assertNotEqual(tracker_keys(0, 1)["map"], tracker_keys(0, 2)["map"])


class TestChestText(unittest.TestCase):
    def test_the_player_is_the_first_character(self) -> None:
        table = struct.pack("<3i", 5, 6, 7) + bytes(ram.CHARACTER_SIZE - 12)
        self.assertEqual((5, 7), player_position(table))

    def test_the_nearest_closed_chest_of_the_map(self) -> None:
        chest = CHESTS[0]
        x, z = CHEST_POSITIONS[chest.number][chest.map]
        closed = bytes(ram.OPENED_CHESTS_SIZE)
        wanted = {chest.number}
        self.assertEqual(chest.number, chest_in_reach(chest.map, (x, z + 3000), closed, 11, wanted))
        self.assertIsNone(chest_in_reach(chest.map, (x, z + 30_000), closed, 11, wanted))
        self.assertIsNone(chest_in_reach(chest.map, (x, z), with_chest(chest.number), 11, wanted))
        self.assertIsNone(chest_in_reach(chest.map, (x, z), closed, chest.chapter - 1, wanted))
        self.assertIsNone(chest_in_reach("mr99x99", (x, z), closed, 11, wanted))

    def test_the_message_fits_its_room(self) -> None:
        self.assertEqual(b"Item found:\nGym key!\0", message(WORDS[False], "Gym key", None, 171))
        self.assertEqual(b"Item found:\nSenzu Bean\nfor Goku!\0", message(WORDS[False], "Senzu Bean", "Goku", 171))
        self.assertEqual(b"Vous obtenez:\nShield\npour Goku!\0", message(WORDS[True], "Shield", "Goku", 194))
        long = message(WORDS[False], "A very long item name that goes on and on % \u00e9 forever " * 3, "Name" * 20, 171)
        self.assertLessEqual(len(long), 171)
        self.assertNotIn(b"%", long)
        self.assertTrue(all(len(line) <= 31 for line in long.rstrip(b"\0").split(b"\n")))

    def test_every_chest_has_a_position_and_every_language_a_message(self) -> None:
        self.assertEqual([], [data.name for data in CHESTS if data.map not in CHEST_POSITIONS.get(data.number, {})])
        self.assertEqual({False, True}, set(ram.CHEST_TEXTS))
        self.assertEqual({False, True}, set(WORDS))
        self.assertEqual({False, True}, {release.french for release in ram.RELEASES.values()})


class TestExperience(unittest.TestCase):
    def test_every_choice_has_its_instruction(self) -> None:
        self.assertEqual(set(ExpMultiplier.name_lookup), set(EXP_WORDS))

    def test_only_known_code_is_replaced(self) -> None:
        self.assertTrue(needs_patch(exp_word(100), 150))
        self.assertTrue(needs_patch(exp_word(500), 100))  # another seed was played: back to the game's own
        self.assertFalse(needs_patch(exp_word(150), 150))
        self.assertFalse(needs_patch(exp_word(100), 100))
        self.assertFalse(needs_patch(bytes(4), 150))


class TestReading(unittest.TestCase):
    def test_title_screen_is_not_in_game(self) -> None:
        self.assertTrue(in_game(b"mr02b05\0"))
        self.assertTrue(in_game(b"globalma"))
        self.assertFalse(in_game(bytes(8)))

    def test_opened_chest_is_a_check(self) -> None:
        location = CHEST_ID_BASE + 131
        self.assertEqual({location}, done_locations(snapshot(chests=with_chest(131)), {location, CHEST_ID_BASE + 132}))

    def test_matches_follow_the_story_step(self) -> None:
        gate = LOCATION_NAME_TO_ID["Raimon Gate Challenge"]
        self.assertEqual(set(), done_locations(snapshot(story_step=10700), {gate}))
        self.assertEqual({gate}, done_locations(snapshot(story_step=10780), {gate}))

    def test_challenge_tiers_leave_out_the_story_challenges(self) -> None:
        one, three = LOCATION_NAME_TO_ID["Win 1 Challenge"], LOCATION_NAME_TO_ID["Win 3 Challenges"]
        # Chapter 2: the gate and club room challenges of chapter 1 are in the counter (C53).
        self.assertEqual(set(), done_locations(snapshot(story_step=20500, challenge_wins=2), {one, three}))
        self.assertEqual({one}, done_locations(snapshot(story_step=20500, challenge_wins=3), {one, three}))
        # Chapter 5, both Agents challenges won: 2 + 1 + 1 + 2 = 6 story challenges.
        self.assertEqual({one, three}, done_locations(snapshot(story_step=51000, challenge_wins=9), {one, three}))
        self.assertEqual({one}, done_locations(snapshot(story_step=51000, challenge_wins=8), {one, three}))
        # Chapter 9, seen in game: 8 wins = 6 story challenges (35 to 40, not 41) + a random one + a robot (C64).
        self.assertEqual({one}, done_locations(snapshot(story_step=90100, challenge_wins=8), {one, three}))
        # A story challenge being played (step not reached yet) is not counted as random.
        self.assertEqual(set(), done_locations(snapshot(story_step=10950, challenge_wins=1), {one}))

    def test_gifts_follow_the_story_step(self) -> None:
        gift = LOCATION_NAME_TO_ID["Megaton Head Gift"]
        self.assertEqual(set(), done_locations(snapshot(story_step=40400), {gift}))
        self.assertEqual({gift}, done_locations(snapshot(story_step=40500), {gift}))

    def test_chapter_completions_follow_the_story_step(self) -> None:
        first = LOCATION_NAME_TO_ID["Chapter 1 Completed"]
        self.assertEqual(set(), done_locations(snapshot(story_step=19999), {first}))
        self.assertEqual({first}, done_locations(snapshot(story_step=20000), {first}))

    def test_keys_stay_equal_to_the_number_received(self) -> None:
        card, warehouse = ITEM_NAME_TO_ID["Level 1 card key"], ITEM_NAME_TO_ID["Secret warehouse key"]
        inventory = bytearray(ram.INVENTORY_SIZE)
        inventory[warehouse] = 1  # bought in the shop, not received
        self.assertEqual({card: 1, warehouse: 0}, key_quantities(bytes(inventory), [card]))
        inventory[warehouse], inventory[card] = 0, 1
        self.assertEqual({}, key_quantities(bytes(inventory), [card]))

    def test_chest_contents_depend_on_the_version(self) -> None:
        self.assertEqual(Contents(750, "", 1), FIRESTORM_CHESTS[252])
        self.assertEqual(Contents(737, "", 1), BLIZZARD_CHESTS[252])
        self.assertEqual(Contents(0, "Prestige Points", 25), FIRESTORM_CHESTS[5])


class TestWriting(unittest.TestCase):
    def test_taking_back_waits_for_the_item(self) -> None:
        before = snapshot()
        after = snapshot(chests=with_chest(131))
        self.assertEqual([131], newly_opened(before.chests, after.chests, [131, 132]))
        contents = FIRESTORM_CHESTS[131]
        self.assertEqual(0, given_amount(contents, before, after))
        inventory = bytearray(ram.INVENTORY_SIZE)
        inventory[contents.item] = 1
        self.assertEqual(1, given_amount(contents, before, snapshot(inventory=bytes(inventory))))

    def test_gift_taken_back_when_the_step_is_seen_reached(self) -> None:
        gift = STORY_GIFTS["Megaton Head Gift"]
        bag = bytearray(ram.INVENTORY_SIZE)
        bag[743] = 1  # one received from the multiworld
        floors, writes = gift_take_backs({}, snapshot(story_step=40400, inventory=bytes(bag)), [gift])
        self.assertEqual(({743: 1}, {}), (floors, writes))
        bag[743] = 0  # used: the floor follows
        floors, writes = gift_take_backs(floors, snapshot(story_step=40400, inventory=bytes(bag)), [gift])
        self.assertEqual({743: 0}, floors)
        bag[743] = 1  # the scene gives it, then sets the step
        floors, writes = gift_take_backs(floors, snapshot(story_step=40400, inventory=bytes(bag)), [gift])
        floors, writes = gift_take_backs(floors, snapshot(story_step=40500, inventory=bytes(bag)), [gift])
        self.assertEqual(({}, {743: 0}), (floors, writes))
        # Later: nothing more is taken.
        self.assertEqual(({}, {}), gift_take_backs(floors, snapshot(story_step=40600, inventory=bytes(bag)), [gift]))

    def test_gift_given_while_the_client_was_closed_is_kept(self) -> None:
        gift = STORY_GIFTS["Promise Pendant Gift"]
        bag = bytearray(ram.INVENTORY_SIZE)
        bag[265] = 1
        self.assertEqual(({}, {}), gift_take_backs({}, snapshot(story_step=90000, inventory=bytes(bag)), [gift]))

    def test_received_items_since_the_counter(self) -> None:
        milk = ITEM_NAME_TO_ID["Milk"]
        points = ITEM_NAME_TO_ID["25 Prestige Points"]
        quantities, totals = received_writes(snapshot(counter=1), [milk, milk, points, milk])
        self.assertEqual({milk: 2}, quantities)
        self.assertEqual({"Prestige Points": 25}, totals)

    def test_caps(self) -> None:
        milk = ITEM_NAME_TO_ID["Milk"]
        inventory = bytearray(ram.INVENTORY_SIZE)
        inventory[milk] = ram.ITEM_CAP
        self.assertEqual({milk: ram.ITEM_CAP}, received_writes(snapshot(inventory=bytes(inventory)), [milk])[0])
