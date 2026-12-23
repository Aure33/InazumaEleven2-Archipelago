"""Build the PopTracker pack of the world from its own data, so the two never diverge (issue #15).

The pack shows every map that holds a chest as a card: its minimap from the game (top screen) with a pin on each chest,
where it stands (tools/poptracker_pins.json, made from the ROM by `research/scripts/minimap.py pins`), and a Story tab
with the matches and the end of each chapter. The minimaps come from the ROM: extract them first (they never go
into the repository):
    IE2_ROM=fire_en research/.venv/bin/python research/scripts/minimap.py render build/tracker_assets/minimaps
Then run with the Python of the Archipelago clone (it imports the world):
    ~/Coding/ArchipelagoRom/Archipelago/.venv/bin/python tools/build_poptracker.py [--deploy <PopTracker packs folder>]
Output: build/poptracker/inazuma_eleven_2/ and build/poptracker/inazuma_eleven_2.zip. Without the minimaps the cards
get a grey box of the same size instead, with the pins at the same places (the pack still works); with
--require-minimaps, a missing minimap is an error (tools/release_pack.sh, for the pack of a stable release).

Logic: the same as rules.py, location by location (door keys and security cards), plus the story chapter the player has
reached (with progressive_chapters, the client never reports a chapter beyond the Progressive Chapter items received).
Autotracking uses the Archipelago connection of PopTracker: received items and checked locations come from the server,
slot_data gives the goal chapter (later locations are hidden), and the client stores the current map and chapter in the
server's data storage (client.tracker_keys): the pack sets the chapter and opens the tab of the area.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ARCHIPELAGO = Path(os.environ.get("ARCHIPELAGO", Path.home() / "Coding/ArchipelagoRom/Archipelago"))
sys.path.insert(0, str(ARCHIPELAGO))

from PIL import Image, ImageDraw, ImageFont

from worlds.inazuma_eleven_2.chapters import items_needed
from worlds.inazuma_eleven_2.client import tracker_keys
from worlds.inazuma_eleven_2.items import (
    CARD_KEYS,
    GAME_NAME,
    ITEM_NAME_TO_ID,
    PROGRESSION_ITEMS,
    PROGRESSIVE_CHAPTER,
    PROGRESSIVE_CHAPTER_ID,
)
from worlds.inazuma_eleven_2.location_data import SHOPS, ChestData
from worlds.inazuma_eleven_2.locations import (
    AFTER_THE_INSTITUTE_DOORS,
    CHALLENGE_CHAPTER,
    CHALLENGES,
    CHAPTER_ENDS,
    FRIENDLY_CHECKS,
    FRIENDLY_GRADES,
    FRIENDLY_TEAMS,
    INSTITUTE_CHAPTER,
    LAST_CHAPTER,
    LOCATION_NAME_TO_ID,
    POST_GAME,
    PREMIUM_TEAMS,
    ROUTE_STRIDE,
    SHOP_GOODS,
    STORY_GIFTS,
    STORY_MATCHES,
    included_chests,
)

OUT = REPO / "build/poptracker/inazuma_eleven_2"
MINIMAPS = REPO / "build/tracker_assets/minimaps"
PINS = json.loads((REPO / "tools/poptracker_pins.json").read_text())
"""Per map: the minimap it shows and its useful frame (pixels); per chest and map: its pixel on that minimap."""
VERSION = json.loads((REPO / "worlds/inazuma_eleven_2/archipelago.json").read_text())["world_version"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FRIENDLY_PER_ROW = 9
BACKGROUND, GOLD, WHITE = (24, 24, 30), (245, 215, 120), (235, 235, 235)

# Keys (progression, rules.py): PopTracker code, colour of the generated icon, short label.
KEYS = {"Secret warehouse key": ("warehouse", (150, 100, 60), "WH"),
        "Lighthouse room key": ("lighthouse", (230, 140, 40), "LH"),
        "Level 1 card key": ("card1", (60, 140, 220), "C1"), "Level 2 card key": ("card2", (120, 190, 60), "C2"),
        "Level 3 card key": ("card3", (200, 70, 60), "C3"), "Level 4 card key": ("card4", (170, 80, 190), "C4")}
assert set(KEYS) == PROGRESSION_ITEMS, "every key of the world needs an icon here"

# One tab per area, chosen by the start of the map code (the same prefixes open the tab when following the player).
BOARDS = (("Inazuma Town", ("mr01", "mr02")), ("Raimon", ("mr07",)), ("Other Schools", ("mr03", "mr04", "mr05",
          "mr06", "mr08")), ("Nara", ("mr09",)), ("Hokkaido", ("mr10",)), ("Kyoto", ("mr11",)), ("Ehime", ("mr12",)),
          ("Osaka", ("mr13",)), ("Fukuoka", ("mr14",)), ("Okinawa", ("mr15",)), ("Fuji Forest", ("mr16b",)),
          ("Institute", ("mr16i",)))
COLUMNS, CARD_W, THUMB_W, THUMB_H, TITLE_H, GAP = 4, 360, 340, 260, 28, 14
PIN = 18
STORY_COLUMNS, STORY_W, STORY_H = 2, 420, 244
SHOP_W, SHOP_H, SHOP_PINS_X = 790, 64, 440
PREMIUM_BRANCHES = (("Route 3, branch 1", 3, (1, 2, 3, 4, 9, 10, 11, 12)), ("Route 3, branch 2", 3, (19, 20, 21)),
                    ("Route 3, branch 3", 3, (5, 6, 7, 8, 14, 15, 16, 17)),
                    ("Route 4, branch 1", 4, (1, 2, 3, 4, 9, 10, 11, 12)),
                    ("Route 4, branch 2", 4, (5, 6, 7, 8, 14, 15, 16, 17)))
"""The branches of the Premium routes by place (research/matchs_amicaux.md): one line of the Premium board each."""
PREMIUM_LABEL_W, PREMIUM_CELL_W, PREMIUM_H = 200, 140, 96


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default()


def place_of(data: ChestData) -> str:
    return data.name.split(" - ", 1)[0]


def thumbnail(map_code: str) -> tuple[Image.Image, tuple[int, int], float]:
    """The room's minimap cut to its useful frame and scaled to fit the card (a grey box of the same size without the
    extracted images), with the frame's corner and the scale, to put the pins on it."""
    info = PINS["maps"][map_code]
    left, top, right, bottom = info["crop"]
    scale = min(THUMB_W / (right - left), THUMB_H / (bottom - top), 2)
    size = (max(1, round((right - left) * scale)), max(1, round((bottom - top) * scale)))
    path = MINIMAPS / f"{info['minimap']}.png"
    if path.exists():
        image = Image.open(path).convert("RGB").crop((left, top, right, bottom))
        image = image.resize(size, Image.NEAREST if scale >= 1 else Image.LANCZOS)
    else:
        image = Image.new("RGB", size, (60, 60, 70))
        draw = ImageDraw.Draw(image)
        for i, line in enumerate(("Map not included", "(game image)")):
            draw.text((size[0] // 2, size[1] // 2 + (i * 2 - 1) * 9), line, font=font(13), fill=WHITE, anchor="mm")
    return image, (left, top), scale


def spread(points: dict[str, tuple[float, float]], bounds: tuple[int, int, int, int]) -> dict[str, tuple[int, int]]:
    """Push apart the pins of chests that stand side by side, so each one can be clicked; keep them in the card."""
    spots = {name: [x, y] for name, (x, y) in points.items()}
    for _ in range(60):
        moved = False
        for a, b in itertools.combinations(sorted(spots), 2):
            (ax, ay), (bx, by) = spots[a], spots[b]
            dx, dy = bx - ax, by - ay
            distance = math.hypot(dx, dy)
            if distance < PIN + 2:
                if distance < 0.01:
                    dx, dy, distance = 1.0, 0.0, 1.0
                push = (PIN + 2 - distance) / 2
                spots[a] = [ax - dx / distance * push, ay - dy / distance * push]
                spots[b] = [bx + dx / distance * push, by + dy / distance * push]
                moved = True
        for spot in spots.values():
            spot[0] = min(max(spot[0], bounds[0] + PIN / 2), bounds[2] - PIN / 2)
            spot[1] = min(max(spot[1], bounds[1] + PIN / 2), bounds[3] - PIN / 2)
        if not moved:
            break
    return {name: (round(x), round(y)) for name, (x, y) in spots.items()}


def board_of(map_code: str) -> str:
    return next(title for title, prefixes in BOARDS if map_code.startswith(prefixes))


def map_id(title: str) -> str:
    return title.lower().replace(" ", "_")


SLOTS: list[dict] = []
"""Where each minimap goes on a board (written to images/maps/minimap_slots.json): the tool of the apworld
(worlds/inazuma_eleven_2/minimap_tool.py) pastes the player's own minimaps there."""


def build_board(title: str, rooms: dict[str, list[ChestData]]) -> tuple[Image.Image, dict[str, tuple[int, int]]]:
    """Cards of the rooms in columns (each card goes to the shortest column), and the pin spot of every chest."""
    cards = []
    for map_code, chests in sorted(rooms.items(), key=lambda item: (min(d.chapter for d in item[1]), item[0])):
        thumb, corner, scale = thumbnail(map_code)
        cards.append((map_code, chests, (thumb, corner, scale), TITLE_H + thumb.height + 10))
    columns = min(COLUMNS, len(cards))
    heights = [GAP] * columns
    placed = []
    for card in cards:
        column = heights.index(min(heights))
        placed.append((card, GAP + column * (CARD_W + GAP), heights[column]))
        heights[column] += card[3] + GAP
    canvas = Image.new("RGB", (GAP + columns * (CARD_W + GAP), max(heights)), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    spots: dict[str, tuple[int, int]] = {}
    for (map_code, chests, (thumb, corner, scale), height), x, y in placed:
        draw.rounded_rectangle((x, y, x + CARD_W, y + height), radius=8, outline=(90, 90, 110), width=2)
        chapter = min(d.chapter for d in chests)
        size = 17
        while size > 11 and draw.textlength(place_of(chests[0]), font=font(size)) > CARD_W - 70:
            size -= 1
        draw.text((x + 10, y + 6 + (17 - size) // 2), place_of(chests[0]), font=font(size), fill=GOLD)
        draw.text((x + CARD_W - 10, y + 7), f"Ch. {chapter}", font=font(14), fill=WHITE, anchor="ra")
        left, top = x + (CARD_W - thumb.width) // 2, y + TITLE_H
        canvas.paste(thumb, (left, top))
        SLOTS.append({"board": map_id(title), "minimap": PINS["maps"][map_code]["minimap"],
                      "crop": PINS["maps"][map_code]["crop"], "size": list(thumb.size), "at": [left, top],
                      "nearest": scale >= 1})
        points = {}
        for data in chests:
            px, py = PINS["chests"][str(data.number)][map_code]
            points[data.name] = (left + (px - corner[0]) * scale, top + (py - corner[1]) * scale)
        spots.update(spread(points, (x + 2, top, x + CARD_W - 2, top + thumb.height)))
    return canvas, spots


def story_board() -> Image.Image:
    rows = -(-LAST_CHAPTER // STORY_COLUMNS)
    image = Image.new("RGB", (STORY_COLUMNS * STORY_W, rows * STORY_H), BACKGROUND)
    draw = ImageDraw.Draw(image)
    for chapter in range(1, LAST_CHAPTER + 1):
        x, y = ((chapter - 1) % STORY_COLUMNS) * STORY_W, ((chapter - 1) // STORY_COLUMNS) * STORY_H
        draw.rounded_rectangle((x + 6, y + 6, x + STORY_W - 6, y + STORY_H - 6), radius=10, outline=(200, 160, 60),
                               width=3)
        draw.text((x + 18, y + 12), f"Chapter {chapter}", font=font(22), fill=GOLD)
        draw.text((x + 18, y + 52), "Matches", font=font(15), fill=WHITE)
        draw.text((x + 18, y + 100), "Completed", font=font(15), fill=WHITE)
        if any(gift.chapter == chapter for gift in STORY_GIFTS.values()):
            draw.text((x + 18, y + 118), "+ gifts", font=font(13), fill=WHITE)
        if any(match.chapter == chapter for match in FRIENDLY_TEAMS.values()):
            draw.text((x + 18, y + 148), "Friendlies", font=font(15), fill=WHITE)
            for name, check in FRIENDLY_CHECKS.items():  # under each pin: win, or the grade
                if check.chapter == chapter:
                    spot = friendly_spot(name)
                    label = {grade: text for (_, grade, _), text in zip(FRIENDLY_GRADES, ("win", "A", "S"))}
                    draw.text((spot[0], spot[1] + 24), label[check.grade], font=font(13), fill=WHITE, anchor="mm")
        if chapter == CHALLENGE_CHAPTER:
            draw.text((x + 18, y + 148), "Challenges", font=font(15), fill=WHITE)
            for index, wins in enumerate(CHALLENGES.values()):  # under each pin, the wins it needs
                spot = challenge_spot(index)
                draw.text((spot[0], spot[1] + 24), str(wins), font=font(13), fill=WHITE, anchor="mm")
    return image


def story_spot(chapter: int, row: int, index: int) -> tuple[int, int]:
    x, y = ((chapter - 1) % STORY_COLUMNS) * STORY_W, ((chapter - 1) // STORY_COLUMNS) * STORY_H
    return x + 130 + index * 36, y + 60 + row * 48


def challenge_spot(index: int) -> tuple[int, int]:
    """The pin of the index-th challenge wins tier, in the chapter 2 card: closer together than the other rows."""
    x, y = story_spot(CHALLENGE_CHAPTER, 2, 0)
    return x + index * 29, y


def friendly_spot(name: str) -> tuple[int, int]:
    """In the card of its chapter: for each team, the win then its grades, side by side."""
    check = FRIENDLY_CHECKS[name]
    in_chapter = [other for other, c in FRIENDLY_CHECKS.items() if c.chapter == check.chapter]
    x, y = story_spot(check.chapter, 2, 0)
    index = in_chapter.index(name)
    return x + (index % FRIENDLY_PER_ROW) * 29, y + (index // FRIENDLY_PER_ROW) * 48  # a second row under the first


def shop_board() -> Image.Image:
    """One line per shop: its goods, cheapest first, from left to right."""
    image = Image.new("RGB", (SHOP_W, len(SHOPS) * SHOP_H), BACKGROUND)
    draw = ImageDraw.Draw(image)
    for row, shop in enumerate(SHOPS):
        y = row * SHOP_H
        draw.rounded_rectangle((6, y + 6, SHOP_W - 6, y + SHOP_H - 6), radius=10, outline=(200, 160, 60), width=3)
        draw.text((18, y + SHOP_H // 2), shop.name, font=font(16), fill=GOLD, anchor="lm")
    return image


def premium_teams_by_node() -> dict[tuple[int, int], str]:
    """(route, place) -> team name."""
    return {(match.node // ROUTE_STRIDE, match.node % ROUTE_STRIDE): team for team, match in PREMIUM_TEAMS.items()}


def premium_board() -> Image.Image:
    """One line per branch of the Premium routes: each team is a cell with its win, then its grades (A, S)."""
    teams = premium_teams_by_node()
    width = PREMIUM_LABEL_W + 8 * PREMIUM_CELL_W
    image = Image.new("RGB", (width, len(PREMIUM_BRANCHES) * PREMIUM_H), BACKGROUND)
    draw = ImageDraw.Draw(image)
    for row, (title, route, places) in enumerate(PREMIUM_BRANCHES):
        y = row * PREMIUM_H
        draw.rounded_rectangle((6, y + 6, width - 6, y + PREMIUM_H - 6), radius=10, outline=(200, 160, 60), width=3)
        draw.text((18, y + PREMIUM_H // 2), title, font=font(16), fill=GOLD, anchor="lm")
        for index, place in enumerate(places):
            x = PREMIUM_LABEL_W + index * PREMIUM_CELL_W
            size = 11
            while size > 8 and draw.textlength(teams[route, place], font=font(size)) > PREMIUM_CELL_W - 10:
                size -= 1
            draw.text((x + PREMIUM_CELL_W // 2, y + 18), teams[route, place], font=font(size), fill=WHITE, anchor="mm")
            for (_, grade, _), text, dx in zip(FRIENDLY_GRADES, ("win", "A", "S"), (-36, 0, 36)):
                draw.text((x + PREMIUM_CELL_W // 2 + dx, y + 76), text, font=font(11), fill=WHITE, anchor="mm")
    return image


def premium_spot(name: str) -> tuple[int, int]:
    check = FRIENDLY_CHECKS[name]
    route, place = divmod(check.node, ROUTE_STRIDE)
    row, index = next((row, places.index(place)) for row, (_, r, places) in enumerate(PREMIUM_BRANCHES)
                      if r == route and place in places)
    dx = {grade: offset for (_, grade, _), offset in zip(FRIENDLY_GRADES, (-36, 0, 36))}[check.grade]
    return PREMIUM_LABEL_W + index * PREMIUM_CELL_W + PREMIUM_CELL_W // 2 + dx, row * PREMIUM_H + 52


def item_icon(colour: tuple[int, int, int], label: str, size: int = 26) -> Image.Image:
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((3, 3, 61, 61), radius=12, fill=colour, outline=(255, 255, 255), width=3)
    draw.text((32, 33), label, font=font(size), fill=(255, 255, 255), anchor="mm")
    return image


def location(name: str, chapter: int, keys: tuple[str, ...], map_name: str, spot: tuple[int, int],
             goal: int | None = None, visibility: str | None = None) -> dict:
    """`goal`: the first goal chapter that includes the location (its chapter by default); `visibility`: another
    visibility rule instead."""
    rule = ",".join([f"chapter:{chapter}"] + [KEYS[key][0] for key in keys])
    return {"name": name, "access_rules": [rule], "visibility_rules": [visibility or f"goalch:{goal or chapter}"],
            "sections": [{"name": "Item", "item_count": 1}],
            "map_locations": [{"map": map_name, "x": spot[0], "y": spot[1]}]}


def chest_keys(data: ChestData) -> tuple[str, ...]:
    """The keys of its door; in chapter 10, also what the way to that chapter needs (rules.py)."""
    return tuple(dict.fromkeys(data.keys + (CARD_KEYS if data.chapter > INSTITUTE_CHAPTER else ())))


def build(require_minimaps: bool = False) -> None:
    missing = sorted({info["minimap"] for info in PINS["maps"].values()
                      if not (MINIMAPS / f"{info['minimap']}.png").is_file()})
    if missing:
        message = f"{len(missing)} minimaps are not in {MINIMAPS} (run research/scripts/minimap.py render first)"
        if require_minimaps:
            sys.exit(f"{message}: {', '.join(missing)}")
        print(f"{message}: their cards get a grey box.")
    SLOTS.clear()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "images/maps").mkdir(parents=True)
    (OUT / "images/items").mkdir(parents=True)

    rooms_by_board: dict[str, dict[str, list[ChestData]]] = defaultdict(lambda: defaultdict(list))
    for data in included_chests(LAST_CHAPTER):
        rooms_by_board[board_of(data.map)][data.map].append(data)
    maps, locations, mapping = [], [], {}
    for title, _ in BOARDS:
        canvas, spots = build_board(title, rooms_by_board[title])
        canvas.save(OUT / f"images/maps/{map_id(title)}.png")
        maps.append({"name": map_id(title), "location_size": PIN, "location_border_thickness": 3,
                     "img": f"images/maps/{map_id(title)}.png"})
        for room in rooms_by_board[title].values():
            for data in room:
                locations.append(location(data.name, data.chapter, chest_keys(data), map_id(title), spots[data.name]))

    (OUT / "images/maps/minimap_slots.json").write_text(json.dumps({"version": 1, "slots": SLOTS}), encoding="utf-8")
    story_board().save(OUT / "images/maps/story.png")
    maps.append({"name": "story", "location_size": 28, "location_border_thickness": 3, "img": "images/maps/story.png"})
    matches: dict[int, list[str]] = defaultdict(list)
    for name, match in sorted(STORY_MATCHES.items(), key=lambda item: item[1].story_step):
        matches[match.chapter].append(name)
    for chapter, names in matches.items():
        for index, name in enumerate(names):
            cards = CARD_KEYS if chapter > INSTITUTE_CHAPTER else CARD_KEYS[:AFTER_THE_INSTITUTE_DOORS.get(name, 0)]
            locations.append(location(name, chapter, cards, "story", story_spot(chapter, 0, index)))
    for name, chapter in CHAPTER_ENDS.items():
        cards = CARD_KEYS if chapter >= INSTITUTE_CHAPTER else ()
        # A chapter's end is a location only when the goal comes after it.
        locations.append(location(name, chapter, cards, "story", story_spot(chapter, 1, 0), goal=chapter + 1))
    gifts: dict[int, list[str]] = defaultdict(list)
    for name, gift in STORY_GIFTS.items():
        gifts[gift.chapter].append(name)
    for chapter, names in gifts.items():
        for index, name in enumerate(names, start=1):  # after the chapter's completion
            locations.append(location(name, chapter, (), "story", story_spot(chapter, 1, index)))
    # A challenge wins tier shows when slot_data includes at least that many tiers (none with the goal at chapter 1).
    for index, name in enumerate(CHALLENGES):
        locations.append(location(name, CHALLENGE_CHAPTER, (), "story", challenge_spot(index),
                                  visibility=f"challenges:{index + 1}"))
    # A friendly match shows when slot_data includes the matches, and its grade when it includes that grade.
    premium_board().save(OUT / "images/maps/premium.png")
    maps.append({"name": "premium", "location_size": 28, "location_border_thickness": 3,
                 "img": "images/maps/premium.png"})
    for name, check in FRIENDLY_CHECKS.items():
        needed = [grade for _, grade, _ in FRIENDLY_GRADES].index(check.grade)
        grade = f",grades:{needed}" if needed else ""
        if check.premium:  # the goal premium_route: it adds the teams of Premium routes 3 and 4
            locations.append(location(name, LAST_CHAPTER, CARD_KEYS, "premium", premium_spot(name),
                                      visibility=f"premium:1{grade}"))
            continue
        cards = CARD_KEYS if check.chapter > INSTITUTE_CHAPTER else ()
        extra = ",extra:1" if check.extra else ""
        locations.append(location(name, check.chapter, cards, "story", friendly_spot(name),
                                  visibility=f"friendly:1{grade}{extra},goalch:{check.chapter}"))
    shop_board().save(OUT / "images/maps/shops.png")
    maps.append({"name": "shops", "location_size": 28, "location_border_thickness": 3, "img": "images/maps/shops.png"})
    rows_of_shops = {shop.number: row for row, shop in enumerate(SHOPS)}
    for name, good in SHOP_GOODS.items():  # a good shows when slot_data includes at least its rank + 1 goods
        spot = (SHOP_PINS_X + good.rank * 42, rows_of_shops[good.shop] * SHOP_H + SHOP_H // 2)
        locations.append(location(name, good.chapter, (), "shops", spot,
                                  visibility=f"shops:{good.rank + 1},goalch:{good.chapter}"))
    for entry in locations:
        mapping[LOCATION_NAME_TO_ID[entry["name"]]] = f"@{entry['name']}/Item"
    expected = {LOCATION_NAME_TO_ID[data.name] for data in included_chests(LAST_CHAPTER)}
    expected |= {LOCATION_NAME_TO_ID[name] for name in (*STORY_MATCHES, *CHAPTER_ENDS, *STORY_GIFTS, *CHALLENGES, *FRIENDLY_CHECKS, *SHOP_GOODS)}
    assert set(mapping) == expected, "every location of the world must be in the pack"

    for name, (code, colour, label) in KEYS.items():
        item_icon(colour, label).save(OUT / f"images/items/{code}.png")
    item_icon((200, 160, 60), "Ch", 24).save(OUT / "images/items/chapter.png")
    item_icon((70, 150, 110), "+Ch", 22).save(OUT / "images/items/progchapter.png")
    item_icon((90, 90, 100), "Map", 20).save(OUT / "images/items/followmap.png")
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(OUT / "images/items/switch.png")
    # A one-stage progressive item that loops: a left click turns the key on and off (a toggle only turns off with a
    # right click), and the autotracking still sets it with .Active.
    items = [{"name": name, "type": "progressive", "codes": code, "allow_disabled": True, "loop": True,
              "stages": [{"name": name, "codes": code, "img": f"images/items/{code}.png"}]}
             for name, (code, _, _) in KEYS.items()]
    items += [
        {"name": "Story chapter reached", "type": "consumable", "codes": "chapter", "img": "images/items/chapter.png",
         "min_quantity": 1, "max_quantity": LAST_CHAPTER, "initial_quantity": 1},
        {"name": PROGRESSIVE_CHAPTER, "type": "consumable", "codes": "progchapter",
         "img": "images/items/progchapter.png", "max_quantity": items_needed(LAST_CHAPTER), "initial_quantity": 0},
        {"name": "Goal chapter", "type": "consumable", "codes": "goalch", "img": "images/items/switch.png",
         "max_quantity": POST_GAME, "initial_quantity": POST_GAME},
        {"name": "Goal: premium route", "type": "consumable", "codes": "premium", "img": "images/items/switch.png",
         "max_quantity": 1, "initial_quantity": 0},
        {"name": "Challenge tiers in the slot", "type": "consumable", "codes": "challenges",
         "img": "images/items/switch.png", "max_quantity": len(CHALLENGES), "initial_quantity": 0},
        {"name": "Friendly matches in the slot", "type": "consumable", "codes": "friendly",
         "img": "images/items/switch.png", "max_quantity": 1, "initial_quantity": 0},
        {"name": "Friendly match extra teams in the slot", "type": "consumable", "codes": "extra",
         "img": "images/items/switch.png", "max_quantity": 1, "initial_quantity": 0},
        {"name": "Friendly match grades in the slot", "type": "consumable", "codes": "grades",
         "img": "images/items/switch.png", "max_quantity": len(FRIENDLY_GRADES) - 1, "initial_quantity": 0},
        {"name": "Goods per shop in the slot", "type": "consumable", "codes": "shops",
         "img": "images/items/switch.png", "max_quantity": max(len(shop.goods) for shop in SHOPS),
         "initial_quantity": 0},
        {"name": "Map (open the tab of the area you are in)", "type": "toggle", "codes": "followmap",
         "img": "images/items/followmap.png", "initial_active_state": True},
    ]

    tabs = [{"title": "Story", "content": {"type": "map", "maps": ["story"]}}]
    tabs += [{"title": title, "content": {"type": "map", "maps": [map_id(title)]}} for title, _ in BOARDS]
    tabs.append({"title": "Premium", "content": {"type": "map", "maps": ["premium"]}})
    tabs.append({"title": "Shops", "content": {"type": "map", "maps": ["shops"]}})
    grid = [["chapter", "progchapter"] + [code for code, _, _ in KEYS.values()] + ["followmap"]]
    files = {
        "manifest.json": {
            "name": "Inazuma Eleven 2 Archipelago",
            "game_name": GAME_NAME,
            "package_uid": "ap_inazuma_eleven_2",
            "package_version": VERSION,
            "platform": "nds",
            "author": "Aure33",
            "min_poptracker_version": "0.25.4",
            "variants": {"standard": {"display_name": "Map Tracker", "flags": ["ap"]}},
        },
        "items/items.json": items,
        "maps/maps.json": maps,
        "locations/locations.json": locations,
        "layouts/tracker.json": {
            "tracker_default": {"type": "dock", "content": [
                {"type": "itemgrid", "dock": "top", "item_size": 48, "rows": grid},
                {"type": "tabbed", "tabs": tabs},
            ]},
            "tracker_broadcast": {"type": "itemgrid", "item_size": 48, "rows": grid},
        },
    }
    for path, content in files.items():
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        (OUT / path).write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")

    keys = tracker_keys(0, 0)
    item_lines = [f"    [{ITEM_NAME_TO_ID[name]}] = \"{code}\"," for name, (code, _, _) in KEYS.items()]
    location_lines = [f"    [{ap_id}] = {json.dumps(path, ensure_ascii=False)}," for ap_id, path in sorted(mapping.items())]
    tab_lines = [f"    [\"{prefix}\"] = \"{title}\"," for title, prefixes in BOARDS for prefix in prefixes]
    scripts = {
        "scripts/init.lua": """Tracker:AddItems("items/items.json")
Tracker:AddMaps("maps/maps.json")
Tracker:AddLocations("locations/locations.json")
Tracker:AddLayouts("layouts/tracker.json")
ScriptHost:LoadScript("scripts/autotracking.lua")
""",
        "scripts/mapping.lua": "-- Generated by tools/build_poptracker.py: do not edit by hand.\nITEM_MAPPING = {\n"
                              + "\n".join(item_lines) + "\n}\nLOCATION_MAPPING = {\n" + "\n".join(location_lines)
                              + "\n}\nMAP_TABS = {\n" + "\n".join(tab_lines) + "\n}\n"
                              + f"CHAPTER_ITEM_ID = {PROGRESSIVE_CHAPTER_ID}\n"
                              + f"MAP_KEY_PREFIX = \"{keys['map'][:-len('0_0')]}\"\n"
                              + f"CHAPTER_KEY_PREFIX = \"{keys['chapter'][:-len('0_0')]}\"\n",
        "scripts/autotracking.lua": """ScriptHost:LoadScript("scripts/mapping.lua")

local map_key = nil
local chapter_key = nil

local function set_count(code, count)
    local item = Tracker:FindObjectForCode(code)
    if item then item.AcquiredCount = count end
end

function onClear(slot_data)
    for _, code in pairs(ITEM_MAPPING) do
        local item = Tracker:FindObjectForCode(code)
        if item then item.Active = false end
    end
    for _, path in pairs(LOCATION_MAPPING) do
        local section = Tracker:FindObjectForCode(path)
        if section then section.AvailableChestCount = section.ChestCount end
    end
    if slot_data["goal_chapter"] ~= nil then set_count("goalch", slot_data["goal_chapter"]) end
    set_count("premium", slot_data["goal_premium_route"] or 0)
    set_count("challenges", slot_data["challenge_wins"] or 0)
    set_count("friendly", slot_data["friendly_matches"] or 0)
    set_count("grades", slot_data["friendly_match_grades"] or 0)
    set_count("extra", slot_data["friendly_extra_teams"] or 0)
    set_count("shops", slot_data["shop_checks"] or 0)
    set_count("chapter", 1)
    set_count("progchapter", 0)
    -- Current map and chapter, stored by the client.
    local suffix = Archipelago.TeamNumber .. "_" .. Archipelago.PlayerNumber
    map_key = MAP_KEY_PREFIX .. suffix
    chapter_key = CHAPTER_KEY_PREFIX .. suffix
    Archipelago:SetNotify({map_key, chapter_key})
    Archipelago:Get({map_key, chapter_key})
end

function onStorage(key, value)
    if key == chapter_key and type(value) == "number" then
        set_count("chapter", value)
    elseif key == map_key and type(value) == "string" then
        local follow = Tracker:FindObjectForCode("followmap")
        if follow and not follow.Active then return end
        local tab = MAP_TABS[string.sub(value, 1, 5)] or MAP_TABS[string.sub(value, 1, 4)]
        if tab then Tracker:UiHint("ActivateTab", tab) end
    end
end

function onItem(index, item_id, item_name, player_number)
    if item_id == CHAPTER_ITEM_ID then
        local chapters = Tracker:FindObjectForCode("progchapter")
        if chapters then chapters.AcquiredCount = chapters.AcquiredCount + 1 end
        return
    end
    local code = ITEM_MAPPING[item_id]
    if not code then return end
    local item = Tracker:FindObjectForCode(code)
    if item then item.Active = true end
end

function onLocation(location_id, location_name)
    local path = LOCATION_MAPPING[location_id]
    if not path then return end
    local section = Tracker:FindObjectForCode(path)
    if section then section.AvailableChestCount = section.AvailableChestCount - 1 end
end

Archipelago:AddClearHandler("clear handler", onClear)
Archipelago:AddItemHandler("item handler", onItem)
Archipelago:AddLocationHandler("location handler", onLocation)
Archipelago:AddSetReplyHandler("storage handler", function(key, value, old_value) onStorage(key, value) end)
Archipelago:AddRetrievedHandler("storage retrieved handler", onStorage)
""",
    }
    (OUT / "scripts").mkdir()
    for path, content in scripts.items():
        (OUT / path).write_text(content, encoding="utf-8")

    archive = shutil.make_archive(str(OUT), "zip", OUT)
    print(f"Pack: {OUT} ({len(maps)} maps, {len(mapping)} locations); archive: {archive}")


if __name__ == "__main__":
    build(require_minimaps="--require-minimaps" in sys.argv[1:])
    if "--deploy" in sys.argv[1:]:
        target = Path(sys.argv[sys.argv.index("--deploy") + 1]) / "inazuma_eleven_2"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(OUT, target)
        print(f"Copied to: {target}")
