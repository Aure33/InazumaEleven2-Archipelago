"""Option shop_checks (research/decisions.md, C100 and D47).

A shop draws its list from the table of the items, which is always in memory: while Mark is in a shop's room, the client
writes there, in place of the name of each good still to check, what buying it will send. A purchase is a good added to
the bag while Prestige Points are spent; the client takes one copy back (the others stay) and sends the check.
"""
from __future__ import annotations

from . import ram
from .chest_text import plain
from .location_data import SHOPS

ORIGINAL_NAMES: dict[bool, dict[int, bytes]] = {
    french: {item: names[0 if french else 1] for shop in SHOPS for item, _, *names in shop.goods}
    for french in (False, True)
}
"""French release? -> item number -> its name in the game."""
PRICES: dict[int, int] = {item: price for shop in SHOPS for item, price, _, _ in shop.goods}


def name_field(name: bytes) -> bytes:
    return name[:ram.ITEM_NAME_SIZE - 1].ljust(ram.ITEM_NAME_SIZE, b"\0")


def offer_name(item: str, player: str) -> bytes:
    """The name a good takes: the item of the check and its player, ours too, so that an item of this game does not
    read like a normal good. The list is narrow: points lose the word "Points"."""
    return name_field(f"{plain(item).removesuffix(' Points')} ({plain(player)})".encode("ascii"))


def bought(price: int, spent: int, added: int) -> bool:
    """Whether a good was bought between two readings, from the points spent and the quantity added."""
    return 0 < price <= spent and added > 0
