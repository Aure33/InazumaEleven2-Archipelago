"""BizHawk client: sends the checks read in the game's memory and gives the received items. The game is not changed.

A chest still gives its original item and the client takes it back right after; received items are added to the bag (or
to the points), and how many were given is kept in the save, at ram.RECEIVED_ITEMS_COUNTER, so a reload never gives
them twice.
"""
from __future__ import annotations

import logging
import re
from collections.abc import Collection, Iterable
from typing import TYPE_CHECKING, NamedTuple

from NetUtils import ClientStatus
import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from . import ram
from .chapters import reachable_chapter, step_to_write
from .death import DeathTracker, lose_writes, match_state, points_left, reset_writes
from .chest_text import WORDS, chest_in_reach, message, player_position, pointer_bytes
from .experience import exp_word, needs_patch
from .items import GAME_NAME, ITEM_NAME_TO_ID, PROGRESSION_ITEMS, PROGRESSIVE_CHAPTER_ID
from .location_data import CHESTS, ITEMS, POINTS
from .locations import (CHAOS, CHALLENGE_ID_BASE, CHALLENGES, CHAPTER_ENDS, CHEST_ID_BASE, FRIENDLY_CHECKS, FRIENDLY_IDS,
                        LAST_CHAPTER, LOCATION_NAME_TO_ID, SHOP_GOODS, STORY_GIFTS, STORY_MATCHES, FriendlyCheck,
                        StoryGift, chapter_end_step, friendly_name, shop_location_id, story_challenges)
from .options import DeathLinkPenalty
from .rom import PATCH_FILE_ENDING
from .shops import ORIGINAL_NAMES, PRICES, bought, name_field, offer_name

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

logger = logging.getLogger("Client")

# The current map is 8 bytes: a map code and its final zero, or the start of "globalmap" (the map of Japan).
MAP_CODE = re.compile(rb"mr\d\d[a-z]\d\d\0|globalma")
ITEM_NAMES = {ap_id: name for name, ap_id in ITEM_NAME_TO_ID.items()}
POINTS_BY_ID = {ITEM_NAME_TO_ID[name]: (kind, amount) for name, (kind, amount) in POINTS.items()}
STORY_STEPS = {
    **{LOCATION_NAME_TO_ID[name]: match.story_step for name, match in STORY_MATCHES.items()},
    **{LOCATION_NAME_TO_ID[name]: chapter_end_step(chapter) for name, chapter in CHAPTER_ENDS.items()},
    **{LOCATION_NAME_TO_ID[name]: gift.story_step for name, gift in STORY_GIFTS.items()},
}
"""Story match, chapter completion or story gift location -> the story step that shows it done."""
SHUFFLED_GIFTS = {LOCATION_NAME_TO_ID[name]: gift for name, gift in STORY_GIFTS.items() if gift.shuffled}
"""Story gift location -> the gift, for the gifts whose item is in the pool: the client takes them back."""
KEY_IDS = {ITEM_NAME_TO_ID[name] for name in PROGRESSION_ITEMS}


class Contents(NamedTuple):
    """What a chest gives: `quantity` of inventory slot `item`, or `quantity` points of kind `points`."""
    item: int
    points: str
    quantity: int


def chest_contents(item_name: str, quantity: int) -> Contents:
    if item_name in POINTS:
        kind, amount = POINTS[item_name]
        return Contents(0, kind, amount)
    return Contents(ITEMS[item_name][0], "", quantity)


SHOP_LOCATIONS = {shop_location_id(good): good for good in SHOP_GOODS.values()}
"""Shop good location -> the good."""
FIRESTORM_CHESTS = {data.number: chest_contents(*data.fire) for data in CHESTS}
BLIZZARD_CHESTS = {data.number: chest_contents(*data.blizzard) for data in CHESTS}
"""Chest number -> what it gives in the original game, which the client takes back."""


class Snapshot(NamedTuple):
    map_code: bytes
    story_step: int
    chests: bytes
    inventory: bytes
    points: dict[str, int]
    counter: int
    challenge_wins: int = 0
    """The game's counter of challenges won, story challenges included."""
    route: bytes = bytes(ram.ROUTE_RECORDS_SIZE)
    """Wins and best grade per place of the Extra Competition Route."""


def release_of(header: bytes) -> ram.Release | None:
    """The release whose header copy this is, or None for another game or an unsupported release."""
    if header[:len(ram.TITLE)] != ram.TITLE or header[0x10:0x12] != ram.MAKER or header[ram.REVISION_OFFSET] != 0:
        return None
    return ram.RELEASES.get(bytes(header[0x0C:0x10]))


def points_addresses(at: ram.Addresses) -> dict[str, int]:
    return {"Prestige Points": at.prestige_points, "Friendship Points": at.friendship_points}


def in_game(map_code: bytes) -> bool:
    """A save is loaded and the player is on a map: the map code is empty on the title screen."""
    return MAP_CODE.fullmatch(map_code) is not None


def chest_opened(chests: bytes, number: int) -> bool:
    return 0 <= number < len(chests) * 8 and chests[number // 8] >> (number % 8) & 1 == 1


CHALLENGE_IDS = {CHALLENGE_ID_BASE + wins for wins in CHALLENGES.values()}


def random_challenges_won(snapshot: Snapshot) -> int:
    """Challenges won, less the story's (research/decisions.md, D35): read from the save, nothing is lost while the
    client is closed."""
    return max(0, snapshot.challenge_wins - story_challenges(snapshot.story_step))


FRIENDLY_BY_ID = {FRIENDLY_IDS[name]: check for name, check in FRIENDLY_CHECKS.items()}


def friendly_done(route: bytes, check: FriendlyCheck) -> bool:
    """At least one win against the team, with the grade the location asks for."""
    record = int.from_bytes(route[2 * check.node:2 * check.node + 2], "little")
    return record >> 5 >= 1 and record & 31 >= check.grade


def done_locations(snapshot: Snapshot, location_ids: Collection[int]) -> set[int]:
    """Locations among `location_ids` that the game shows as done: chest opened, story step reached, challenges won, or
    friendly match won."""
    wins = random_challenges_won(snapshot)
    return {location_id for location_id in location_ids
            if (snapshot.story_step >= STORY_STEPS[location_id] if location_id in STORY_STEPS
                else wins >= location_id - CHALLENGE_ID_BASE if location_id in CHALLENGE_IDS
                else friendly_done(snapshot.route, FRIENDLY_BY_ID[location_id]) if location_id in FRIENDLY_BY_ID
                else False if location_id in SHOP_LOCATIONS  # nothing in the save says a good was bought: check_shop
                else chest_opened(snapshot.chests, location_id - CHEST_ID_BASE))}


def gift_take_backs(floors: dict[int, int], snapshot: Snapshot,
                    gifts: Iterable[StoryGift]) -> tuple[dict[int, int], dict[int, int]]:
    """(new floors, inventory slot -> quantity to write) for the story gifts to take back (research/decisions.md,
    D36). Before its story step, the floor of a gift is the least quantity of its item seen in the bag; the scene
    gives the item and then sets the step: seeing the step reached, one item is taken back if the bag holds more than
    the floor. A gift given while the client was closed is not seen: the player keeps it."""
    floors = dict(floors)
    writes = {}
    for gift in gifts:
        quantity = snapshot.inventory[gift.item]
        if snapshot.story_step < gift.story_step:
            floors[gift.item] = min(floors.get(gift.item, quantity), quantity)
        elif gift.item in floors and quantity > floors.pop(gift.item):
            writes[gift.item] = quantity - 1
    return floors, writes


def newly_opened(before: bytes, after: bytes, numbers: Iterable[int]) -> list[int]:
    return [number for number in numbers if chest_opened(after, number) and not chest_opened(before, number)]


def given_amount(contents: Contents, before: Snapshot, after: Snapshot) -> int:
    """How much of `contents` the game added between two readings."""
    if contents.points:
        return after.points[contents.points] - before.points[contents.points]
    return after.inventory[contents.item] - before.inventory[contents.item]


def received_writes(snapshot: Snapshot, received_ids: list[int]) -> tuple[dict[int, int], dict[str, int]]:
    """(inventory slot -> new quantity, points kind -> new total) once every item after the first `counter` received is
    added."""
    quantities: dict[int, int] = {}
    points: dict[str, int] = {}
    for ap_id in received_ids[snapshot.counter:]:
        if ap_id in POINTS_BY_ID:
            kind, amount = POINTS_BY_ID[ap_id]
            points[kind] = min(points.get(kind, snapshot.points[kind]) + amount, ram.POINTS_CAP)
        elif ap_id == PROGRESSIVE_CHAPTER_ID:
            continue  # nothing in the game: hold_chapters counts them
        elif 0 < ap_id < len(snapshot.inventory):
            quantities[ap_id] = min(quantities.get(ap_id, snapshot.inventory[ap_id]) + 1, ram.ITEM_CAP)
        else:
            logger.warning(f"Received an unknown item ID {ap_id}, skipped")
    return quantities, points


def key_quantities(inventory: bytes, received_ids: list[int]) -> dict[int, int]:
    """Keys whose quantity in the bag differs from the number received: inventory slot -> the quantity to write. The
    doors check the bag, so a key bought in a shop or given by the game is taken back."""
    return {key: received_ids.count(key) for key in sorted(KEY_IDS) if inventory[key] != received_ids.count(key)}


def chapter_items(ctx: BizHawkClientContext) -> int:
    return sum(1 for network_item in ctx.items_received if network_item.item == PROGRESSIVE_CHAPTER_ID)


def tracker_keys(team: int, slot: int) -> dict[str, str]:
    """Data storage keys read by the PopTracker pack: the current map code (to open its tab) and story chapter (what
    is reachable now)."""
    return {"map": f"inazuma_eleven_2_map_{team}_{slot}", "chapter": f"inazuma_eleven_2_chapter_{team}_{slot}"}


def chapter_of(story_step: int) -> int:
    """The chapter of a story step (chapter × 10000 + step), the after-game counted as the last one."""
    return max(1, min(LAST_CHAPTER, story_step // 10_000))


class InazumaEleven2Client(BizHawkClient):
    game = GAME_NAME
    system = "NDS"
    patch_suffix = PATCH_FILE_ENDING

    def __init__(self) -> None:
        super().__init__()
        self.at = ram.ENGLISH
        """Addresses of the release being played (validate_rom)."""
        self.chest_contents = FIRESTORM_CHESTS
        self.previous: Snapshot | None = None
        self.pending: list[int] = []
        """Chests opened on this map whose original item has not been taken back yet."""
        self.gift_floors: dict[int, int] = {}
        """Item of a story gift not given yet -> the least quantity seen in the bag (gift_take_backs)."""
        self.sent_to_tracker: dict[str, str | int] = {}
        """Data storage key -> the value last sent for the tracker."""
        self.death = DeathTracker()
        self.previous_death_link = 0.0
        self.french = False
        self.chest_text_seen: tuple | None = None
        """What the chest message was last chosen from: nothing is changed while the player stands still."""
        self.scouted: dict | None = None
        """The context's scouted items when they were asked for: a disconnection replaces that dictionary."""
        self.renamed: set[int] = set()
        """Items of the table whose name may not be the game's own (set_shop_names)."""

    async def validate_rom(self, ctx: BizHawkClientContext) -> bool:
        try:
            header = (await bizhawk.read(ctx.bizhawk_ctx, [(ram.ROM_HEADER_COPY, 0x20, ram.MAIN_RAM)]))[0]
        except bizhawk.RequestFailedError:
            return False
        release = release_of(header)
        if release is None:
            return False
        self.at = release.at
        self.french = release.french
        self.chest_text_seen = None
        self.renamed = set(ORIGINAL_NAMES[release.french])  # unknown: the first pass looks at every shop item
        self.chest_contents = BLIZZARD_CHESTS if release.blizzard else FIRESTORM_CHESTS
        self.previous, self.pending, self.sent_to_tracker = None, [], {}
        self.death = DeathTracker()  # a new game: nothing seen yet
        ctx.game = self.game
        ctx.items_handling = 0b111  # every item comes from the server, own world included (chests are taken back)
        ctx.want_slot_data = True
        ctx.watcher_timeout = 0.5
        return True

    async def read_snapshot(self, ctx: BizHawkClientContext) -> Snapshot:
        map_code, step, chests, inventory, points, counter, wins, route = await bizhawk.read(ctx.bizhawk_ctx, [
            (self.at.current_map, 8, ram.MAIN_RAM),
            (self.at.story_step, 4, ram.MAIN_RAM),
            (self.at.opened_chests, ram.OPENED_CHESTS_SIZE, ram.MAIN_RAM),
            (self.at.inventory, ram.INVENTORY_SIZE, ram.MAIN_RAM),
            (self.at.prestige_points, 8, ram.MAIN_RAM),
            (self.at.received_items_counter, 4, ram.MAIN_RAM),
            (self.at.challenge_wins, 4, ram.MAIN_RAM),
            (self.at.route_records, ram.ROUTE_RECORDS_SIZE, ram.MAIN_RAM),
        ])
        return Snapshot(map_code, int.from_bytes(step, "little"), chests, inventory,
                        {"Prestige Points": int.from_bytes(points[:4], "little"),
                         "Friendship Points": int.from_bytes(points[4:], "little")},
                        int.from_bytes(counter, "little"), int.from_bytes(wins, "little"), route)

    async def game_watcher(self, ctx: BizHawkClientContext) -> None:
        if ctx.server is None or ctx.server.socket.closed or ctx.slot is None:
            return
        try:
            await self.set_exp_multiplier(ctx)
            snapshot = await self.read_snapshot(ctx)
            if not in_game(snapshot.map_code):
                self.previous, self.pending, self.gift_floors = None, [], {}
                self.death.on_title_screen()
                return

            await self.send_to_tracker(ctx, snapshot)
            await self.scout(ctx)
            await self.set_chest_text(ctx, snapshot)
            if (ctx.slot_data or {}).get("shop_checks"):
                snapshot = await self.check_shop(ctx, snapshot)
                await self.set_shop_names(ctx, snapshot)

            new_checks = done_locations(snapshot, ctx.server_locations) - ctx.locations_checked
            if new_checks:
                ctx.locations_checked |= new_checks
                await ctx.check_locations(new_checks)
                await self.tell_found_items(ctx, new_checks)

            snapshot = await self.take_back_original_items(ctx, snapshot)
            snapshot = await self.take_back_gifts(ctx, snapshot)
            if (ctx.slot_data or {}).get("goal_premium_route"):
                await self.open_chaos(ctx, snapshot)

            goal_step = (ctx.slot_data or {}).get("goal_story_step", 0)
            beaten_chaos = ((ctx.slot_data or {}).get("goal_premium_route")
                            and friendly_done(snapshot.route, FRIENDLY_CHECKS[friendly_name(CHAOS)]))
            if not ctx.finished_game and (beaten_chaos or goal_step and snapshot.story_step >= goal_step):
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                ctx.finished_game = True

            snapshot = await self.give_items(ctx, snapshot)
            snapshot = await self.enforce_keys(ctx, snapshot)
            # A seed generated before the option has no value: the story is not held.
            if (ctx.slot_data or {}).get("progressive_chapters"):
                snapshot = await self.hold_chapters(ctx, snapshot)
            self.previous = await self.handle_death_link(ctx, snapshot)
        except bizhawk.RequestFailedError:
            pass

    async def set_exp_multiplier(self, ctx: BizHawkClientContext) -> None:
        """Option exp_multiplier (experience.py). Checked at every pass: a reboot puts the original code back. A seed
        without the option gets the original, in case another seed was played since the last reboot."""
        percent = (ctx.slot_data or {}).get("exp_multiplier", 100)
        found = await bizhawk.read(ctx.bizhawk_ctx, [(address, 4, ram.MAIN_RAM) for address in ram.EXP_GAIN_CODE])
        stale = [(address, current) for address, current in zip(ram.EXP_GAIN_CODE, found)
                 if needs_patch(current, percent)]
        if not stale:
            return
        if await bizhawk.guarded_write(ctx.bizhawk_ctx,
                                       [(address, exp_word(percent), ram.MAIN_RAM) for address, _ in stale],
                                       [(address, current, ram.MAIN_RAM) for address, current in stale]):
            logger.info(f"Experience from matches and challenges: x{percent / 100:g}.")

    async def scout(self, ctx: BizHawkClientContext) -> None:
        """Ask once per connection what the chests and shop goods of the slot hold, to say it in the game (no hint is
        made)."""
        locations = sorted(location for location in ctx.server_locations
                           if location - CHEST_ID_BASE in self.chest_contents or location in SHOP_LOCATIONS)
        if self.scouted is not ctx.locations_info and locations:
            await ctx.send_msgs([{"cmd": "LocationScouts", "create_as_hint": 0, "locations": locations}])
            self.scouted = ctx.locations_info

    def open_goods(self, ctx: BizHawkClientContext, map_code: bytes) -> dict[int, int]:
        """Item number -> location, for the goods still to check in the shop of this room."""
        room = map_code[:7].decode()
        done = ctx.checked_locations | ctx.locations_checked
        return {good.item: location for location, good in SHOP_LOCATIONS.items()
                if good.map == room and location in ctx.server_locations and location not in done}

    async def check_shop(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """Send the check of a good bought since the last pass in this room, and take one copy back (shops.py)."""
        before = self.previous
        if before is None or before.map_code != snapshot.map_code:
            return snapshot
        spent = before.points["Prestige Points"] - snapshot.points["Prestige Points"]
        inventory = bytearray(snapshot.inventory)
        for item, location in self.open_goods(ctx, snapshot.map_code).items():
            if not bought(PRICES[item], spent, inventory[item] - before.inventory[item]):
                continue
            slot = self.at.inventory + item
            if not await bizhawk.guarded_write(ctx.bizhawk_ctx,
                                               [(slot, bytes((inventory[item] - 1,)), ram.MAIN_RAM)],
                                               [(slot, bytes((inventory[item],)), ram.MAIN_RAM)]):
                continue
            inventory[item] -= 1
            ctx.locations_checked.add(location)
            await ctx.check_locations({location})
            await self.tell_found_items(ctx, {location})
        return snapshot._replace(inventory=bytes(inventory))

    async def set_shop_names(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> None:
        """In a shop's room, name each good still to check after what it sends; elsewhere, give back its own name."""
        offers = self.open_goods(ctx, snapshot.map_code)
        wanted = self.renamed | set(offers)
        if not wanted:
            return
        table = int.from_bytes((await bizhawk.read(
            ctx.bizhawk_ctx, [(self.at.item_table_pointer, 4, ram.MAIN_RAM)]))[0], "little") - ram.DS_MAIN_RAM
        if not 0 <= table < ram.DS_MAIN_RAM_SIZE - ram.ITEM_RECORD_SIZE * ram.INVENTORY_SIZE:
            return  # the table is not made yet
        originals = ORIGINAL_NAMES[self.french]
        records = await bizhawk.read(ctx.bizhawk_ctx, [
            (table + ram.ITEM_RECORD_SIZE * item, ram.ITEM_RECORD_SIZE, ram.MAIN_RAM) for item in sorted(wanted)])
        writes = []
        for item, record in zip(sorted(wanted), records):
            if int.from_bytes(record[ram.ITEM_PRICE:ram.ITEM_PRICE + 2], "little") != PRICES[item]:
                return  # not the table we know
            found = ctx.locations_info.get(offers.get(item, 0))
            if found is None:
                name = name_field(originals[item])
            else:
                name = offer_name(ctx.item_names.lookup_in_slot(found.item, found.player),
                                  ctx.player_names[found.player])
            if record[:ram.ITEM_NAME_SIZE] != name:
                writes.append((table + ram.ITEM_RECORD_SIZE * item, name, ram.MAIN_RAM))
        if writes:
            await bizhawk.write(ctx.bizhawk_ctx, writes)
        self.renamed = {item for item in sorted(wanted) if item in offers}

    async def set_chest_text(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> None:
        """Near a closed chest, the game's reward messages say what the chest really holds (chest_text.py)."""
        chests = {location - CHEST_ID_BASE for location in ctx.server_locations
                  if location - CHEST_ID_BASE in self.chest_contents}
        release = ram.CHEST_TEXTS[self.french]
        characters, pointers = await bizhawk.read(ctx.bizhawk_ctx, [
            (self.at.characters, ram.CHARACTER_SIZE * ram.CHARACTER_COUNT, ram.MAIN_RAM),
            (release.pointers, 4 * len(release.originals), ram.MAIN_RAM)])
        ours, originals = pointer_bytes(release, True), pointer_bytes(release, False)
        if pointers not in (ours, originals):  # not the code we know
            return
        position = player_position(characters)
        # The message is made when the chest opens: while the player stands still, it is left as it is.
        seen = (snapshot.map_code, position, len(ctx.locations_info))
        if seen == self.chest_text_seen:
            return
        number = chest_in_reach(snapshot.map_code[:7].decode(), position, snapshot.chests,
                                chapter_of(snapshot.story_step), chests)
        found = None if number is None else ctx.locations_info.get(CHEST_ID_BASE + number)
        if found is None:
            writes = [(release.pointers, originals, ram.MAIN_RAM)] if pointers != originals else []
        else:
            other = None if ctx.slot_concerns_self(found.player) else ctx.player_names[found.player]
            text = message(WORDS[self.french], ctx.item_names.lookup_in_slot(found.item, found.player), other,
                           release.buffer_size)
            writes = [(release.buffer, text, ram.MAIN_RAM), (release.pointers, ours, ram.MAIN_RAM)]
        if writes and not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes,
                                                      [(release.pointers, pointers, ram.MAIN_RAM)]):
            return
        self.chest_text_seen = seen

    async def open_chaos(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> None:
        """Goal premium_route: after the match against Prominence / Diamond Dust, the game waits for a DS wireless
        connection before the Chaos players show up. The client stands in for it (ram.CHAOS_UNLOCK)."""
        waiting, ready = bytes([1]), bytes([2])
        guards = [(self.at.current_map, snapshot.map_code, ram.MAIN_RAM), (self.at.chaos_unlock, waiting, ram.MAIN_RAM)]
        if await bizhawk.guarded_write(ctx.bizhawk_ctx, [(self.at.chaos_unlock, ready, ram.MAIN_RAM)], guards):
            logger.info("Chaos is waiting at the Royal Academy Gate (enter the map again if you are on it).")

    async def hold_chapters(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """Option progressive_chapters (chapters.py): hold the story at the start of a chapter, release it once its
        item is received. Never while a scene runs."""
        change = step_to_write(snapshot.story_step, chapter_items(ctx), (ctx.slot_data or {}).get("goal_chapter", 0))
        if change is None:
            return snapshot
        story_step, chapter, locked = change
        idle = bytes(4)
        guards = [(self.at.current_map, snapshot.map_code, ram.MAIN_RAM),
                  (self.at.story_step, snapshot.story_step.to_bytes(4, "little"), ram.MAIN_RAM),
                  (self.at.scene_busy, idle, ram.MAIN_RAM), (self.at.scene_step, idle, ram.MAIN_RAM)]
        writes = [(self.at.story_step, story_step.to_bytes(4, "little"), ram.MAIN_RAM)]
        if not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, guards):
            return snapshot  # a scene is running: try again at the next pass
        # Short: BizHawk cuts what is wider than its window.
        message = f"Chapter {chapter} locked: find the item" if locked else f"Chapter {chapter} open: back to the bus"
        logger.info(f"Chapter {chapter} waits for a Progressive Chapter item." if locked else
                    f"Chapter {chapter} is open: talk to leave in the Inazuma Bus.")
        await bizhawk.display_message(ctx.bizhawk_ctx, message)
        return snapshot._replace(story_step=story_step)

    def death_link_on(self, ctx: BizHawkClientContext) -> bool:
        return bool((ctx.slot_data or {}).get("death_link"))

    async def send_death(self, ctx: BizHawkClientContext) -> None:
        await ctx.send_death(f"{ctx.player_names[ctx.slot]} lost a match.")
        self.previous_death_link = ctx.last_death_link

    async def handle_death_link(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """Option death_link (death.py): send a death for a defeat, apply a received one."""
        if not self.death_link_on(ctx):
            return snapshot
        # A seed generated without the option has no value: points, the default.
        points_penalty = (ctx.slot_data or {}).get("death_link_penalty",
                                                   DeathLinkPenalty.option_points) == DeathLinkPenalty.option_points
        if "DeathLink" not in ctx.tags:
            await ctx.update_death_link(True)
            self.previous_death_link = ctx.last_death_link
        if self.previous_death_link != ctx.last_death_link:
            self.previous_death_link = ctx.last_death_link
            self.death.receive()
            outside = "you lose 20% of your points" if points_penalty else "you go back to your last save"
            logger.info(f"DeathLink: you lose the match being played, or else {outside}.")
        at = self.at
        phase, goals, clock, losses, busy, step, half = await bizhawk.read(ctx.bizhawk_ctx, [
            (at.match_phase, 1, ram.MAIN_RAM), (at.match_goals, 2, ram.MAIN_RAM), (at.match_time, 4, ram.MAIN_RAM),
            (at.challenge_losses, 4, ram.MAIN_RAM), (at.scene_busy, 4, ram.MAIN_RAM),
            (at.scene_step, 4, ram.MAIN_RAM), (at.match_start_half, 2, ram.MAIN_RAM)])
        state = match_state(phase, goals, clock, snapshot.story_step, losses, busy + step, half)
        send, action = self.death.in_game(state, points_penalty)
        if send:
            await self.send_death(ctx)
        if action is None:
            return snapshot
        if action == "points":
            return await self.take_points(ctx, snapshot)
        writes = lose_writes(at, state) if action == "lose" else reset_writes(at)
        guards = [(at.current_map, snapshot.map_code, ram.MAIN_RAM), (at.match_phase, phase, ram.MAIN_RAM)]
        if action == "reset":  # a scene may have started since the reading
            guards += [(at.scene_busy, busy, ram.MAIN_RAM), (at.scene_step, step, ram.MAIN_RAM)]
        written = await bizhawk.guarded_write(
            ctx.bizhawk_ctx, [(address, data, ram.MAIN_RAM) for address, data in writes], guards)
        if action == "reset" and written:
            await bizhawk.display_message(ctx.bizhawk_ctx, "DeathLink: back to your last save")
        elif action == "reset":
            self.death.receive()  # the game moved on before the write: try again at the next pass
        return snapshot

    async def take_points(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """The points penalty of a received death: 20% of each kind, said in BizHawk."""
        left = {kind: points_left(total) for kind, total in snapshot.points.items()}
        lost = {kind: snapshot.points[kind] - left[kind] for kind in left}
        addresses = points_addresses(self.at)
        guards = [(self.at.current_map, snapshot.map_code, ram.MAIN_RAM)]
        guards += [(addresses[kind], total.to_bytes(4, "little"), ram.MAIN_RAM)
                   for kind, total in snapshot.points.items()]
        writes = [(addresses[kind], total.to_bytes(4, "little"), ram.MAIN_RAM) for kind, total in left.items()]
        if not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, guards):
            self.death.receive()  # the points changed before the write: try again at the next pass
            return snapshot
        # Short: BizHawk cuts what is wider than its window.
        message = "DeathLink: " + ", ".join(f"-{amount} {kind.removesuffix(' Points')}" for kind, amount in lost.items())
        logger.info(message)
        await bizhawk.display_message(ctx.bizhawk_ctx, message)
        return snapshot._replace(points=left)

    async def send_to_tracker(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> None:
        """Store the current map and chapter in the server's data storage when they change, for the PopTracker pack."""
        values = {"map": snapshot.map_code.rstrip(b"\0").decode("ascii"), "chapter": chapter_of(snapshot.story_step)}
        if (ctx.slot_data or {}).get("progressive_chapters"):
            values["chapter"] = reachable_chapter(values["chapter"], chapter_items(ctx))
        keys = tracker_keys(ctx.team, ctx.slot)
        for name, value in values.items():
            if self.sent_to_tracker.get(keys[name]) != value:
                await ctx.send_msgs([{"cmd": "Set", "key": keys[name], "default": value, "want_reply": False,
                                      "operations": [{"operation": "replace", "value": value}]}])
                self.sent_to_tracker[keys[name]] = value

    async def tell_found_items(self, ctx: BizHawkClientContext, location_ids: set[int]) -> None:
        """Say in BizHawk what each new check held and for whom: the game itself shows its original item."""
        if not ctx.locations_info:
            await ctx.send_msgs([{"cmd": "LocationScouts", "locations": sorted(ctx.server_locations),
                                  "create_as_hint": 0}])
            return
        for location_id in sorted(location_ids):
            item = ctx.locations_info.get(location_id)
            if item is None:
                continue
            name = ctx.item_names.lookup_in_slot(item.item, item.player)
            if item.player == ctx.slot:
                await bizhawk.display_message(ctx.bizhawk_ctx, f"Found your {name}")
            else:
                await bizhawk.display_message(ctx.bizhawk_ctx, f"Sent {name} to {ctx.player_names[item.player]}")

    async def take_back_original_items(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """A chest of this seed still gives its original item: remove it once the game has added it. Chests opened
        while the client was away keep their item (nothing tells them apart from the player's own items)."""
        previous = self.previous
        if previous is None or previous.map_code != snapshot.map_code:
            self.pending = []
            return snapshot
        watched = [location_id - CHEST_ID_BASE for location_id in ctx.server_locations
                   if location_id - CHEST_ID_BASE in self.chest_contents]
        self.pending += newly_opened(previous.chests, snapshot.chests, watched)
        inventory = bytearray(snapshot.inventory)
        points = dict(snapshot.points)
        taken: list[int] = []
        for number in self.pending:
            contents = self.chest_contents[number]
            if given_amount(contents, previous, snapshot) < contents.quantity:
                continue  # not given yet (the item comes when the message closes)
            if contents.points:
                points[contents.points] -= contents.quantity
            else:
                inventory[contents.item] -= contents.quantity
            taken.append(number)
        if not taken:
            return snapshot
        writes, guards = [], [(self.at.current_map, snapshot.map_code, ram.MAIN_RAM)]
        addresses = points_addresses(self.at)
        for kind, total in points.items():
            if total != snapshot.points[kind]:
                writes.append((addresses[kind], total.to_bytes(4, "little"), ram.MAIN_RAM))
                guards.append((addresses[kind], snapshot.points[kind].to_bytes(4, "little"), ram.MAIN_RAM))
        for slot in {self.chest_contents[n].item for n in taken if not self.chest_contents[n].points}:
            writes.append((self.at.inventory + slot, [inventory[slot]], ram.MAIN_RAM))
            guards.append((self.at.inventory + slot, [snapshot.inventory[slot]], ram.MAIN_RAM))
        if not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, guards):
            return snapshot
        self.pending = [number for number in self.pending if number not in taken]
        return snapshot._replace(inventory=bytes(inventory), points=points)

    async def take_back_gifts(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        gifts = [gift for location_id, gift in SHUFFLED_GIFTS.items() if location_id in ctx.server_locations]
        floors, writes = gift_take_backs(self.gift_floors, snapshot, gifts)
        if writes:
            guards = [(self.at.inventory + slot, [snapshot.inventory[slot]], ram.MAIN_RAM) for slot in writes]
            guards.append((self.at.current_map, snapshot.map_code, ram.MAIN_RAM))
            changes = [(self.at.inventory + slot, [quantity], ram.MAIN_RAM) for slot, quantity in writes.items()]
            if not await bizhawk.guarded_write(ctx.bizhawk_ctx, changes, guards):
                return snapshot  # the bag changed: try again at the next pass, with the same floors
            inventory = bytearray(snapshot.inventory)
            for slot, quantity in writes.items():
                inventory[slot] = quantity
            snapshot = snapshot._replace(inventory=bytes(inventory))
        self.gift_floors = floors
        return snapshot

    async def give_items(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """Add every item received since the last time and store how many were given in the save."""
        received = [network_item.item for network_item in ctx.items_received]
        if snapshot.counter >= len(received):
            return snapshot
        quantities, points = received_writes(snapshot, received)
        writes = [(self.at.inventory + slot, [quantity], ram.MAIN_RAM) for slot, quantity in quantities.items()]
        guards = [(self.at.inventory + slot, [snapshot.inventory[slot]], ram.MAIN_RAM) for slot in quantities]
        addresses = points_addresses(self.at)
        for kind, total in points.items():
            writes.append((addresses[kind], total.to_bytes(4, "little"), ram.MAIN_RAM))
            guards.append((addresses[kind], snapshot.points[kind].to_bytes(4, "little"), ram.MAIN_RAM))
        writes.append((self.at.received_items_counter, len(received).to_bytes(4, "little"), ram.MAIN_RAM))
        guards += [(self.at.received_items_counter, snapshot.counter.to_bytes(4, "little"), ram.MAIN_RAM),
                   (self.at.current_map, snapshot.map_code, ram.MAIN_RAM)]
        if not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, guards):
            return snapshot
        for ap_id in received[snapshot.counter:]:
            await bizhawk.display_message(ctx.bizhawk_ctx, f"Received {ITEM_NAMES.get(ap_id, ap_id)}")
        inventory = bytearray(snapshot.inventory)
        for slot, quantity in quantities.items():
            inventory[slot] = quantity
        return snapshot._replace(inventory=bytes(inventory), points={**snapshot.points, **points},
                                 counter=len(received))

    async def enforce_keys(self, ctx: BizHawkClientContext, snapshot: Snapshot) -> Snapshot:
        """Keep each key's quantity equal to the number received, once every received item has been given."""
        received = [network_item.item for network_item in ctx.items_received]
        if snapshot.counter != len(received):
            return snapshot
        keys = key_quantities(snapshot.inventory, received)
        if not keys:
            return snapshot
        writes = [(self.at.inventory + slot, [quantity], ram.MAIN_RAM) for slot, quantity in keys.items()]
        guards = [(self.at.inventory + slot, [snapshot.inventory[slot]], ram.MAIN_RAM) for slot in keys]
        guards.append((self.at.current_map, snapshot.map_code, ram.MAIN_RAM))
        if not await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, guards):
            return snapshot
        inventory = bytearray(snapshot.inventory)
        for slot, quantity in keys.items():
            inventory[slot] = quantity
        return snapshot._replace(inventory=bytes(inventory))
