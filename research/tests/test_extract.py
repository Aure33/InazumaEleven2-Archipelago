"""Tests de extract_rom_data.py sur des octets fabriqués (pas de ROM)."""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import extract_rom_data as ex
from ssd import Instruction


def ins(number: int, opcode: int, *args: tuple[int, int]) -> Instruction:
    """args = (type, valeur)…"""
    return Instruction(number, opcode, tuple(t for t, _ in args), tuple(v for _, v in args))


def test_items_name_and_category() -> None:
    data = bytearray(ex.ITEM_SIZE * 3)
    data[ex.ITEM_SIZE:ex.ITEM_SIZE + 13] = b"Mineral water"
    data[ex.ITEM_SIZE + 33] = 0x01
    data[2 * ex.ITEM_SIZE:2 * ex.ITEM_SIZE + 12] = b"Eau min\xbarale"
    data[2 * ex.ITEM_SIZE + 33] = 0x0C
    items = ex.read_items(bytes(data))
    assert [(i.id, i.category, i.name) for i in items.values()] == [(1, 1, "Mineral water"), (2, 0x0C, "Eau minérale")]


def test_treasure_numbers_start_at_one() -> None:
    data = struct.pack("<I", 3) + bytes(12)
    data += struct.pack("<8H", 0, 0, 0, 0, 0, 0, 0, 0)
    data += struct.pack("<8H", 513, 150, 513, 150, 0, 0, 0, 0)
    data += struct.pack("<8H", 62, 1, 0, 0, 0, 0, 0, 0)
    assert ex.read_treasure(data) == {2: [(513, 150), (513, 150), (0, 0), (0, 0)], 3: [(62, 1), (0, 0), (0, 0), (0, 0)]}


def test_chest_content_depends_on_version() -> None:
    both = [(607, 1), (660, 1), (0, 0), (0, 0)]
    fire_only = [(62, 0), (0, 0), (0, 0), (0, 0)]
    assert (ex.chest_content(both, "fire"), ex.chest_content(both, "bliz")) == ((607, 1), (660, 1))
    assert ex.chest_content(fire_only, "bliz") == (62, 1)  # paire 1 vide → paire 0 ; quantité 0 → 1
    assert ex.chest_content([], "fire") is None


def test_map_objects_keep_chests_only() -> None:
    def record(slot: int, kind: int, chest: int) -> bytes:
        body = bytearray(ex.MAP_OBJECT_SIZE)
        body[0], body[1] = slot, kind
        struct.pack_into("<I", body, 0x28, chest)
        return bytes(body)
    data = struct.pack("<I", 3) + bytes(12) + record(1, 3, 31) + record(2, 5, 99) + record(3, 3, 32)
    assert ex.read_map_objects(data) == {1: 31, 3: 32}


def test_chest_links_follow_their_box() -> None:
    code = [ins(1, 0x4020, (1, 7)), ins(2, 0x4021, (1, 4), (1, 1), (1, 0), (1, 1)),
            ins(3, 0x4020, (1, 7)), ins(4, 0x4021, (1, 2), (1, 496), (1, 0), (1, 1)),
            ins(5, 0x4021, (1, 4), (1, 2), (1, 0), (1, 1))]
    assert [(box.number, link.args[1]) for box, link in ex.chest_links(code)] == [(1, 1)]


def test_matches_and_groups() -> None:
    data = bytearray(ex.GAME_SIZE * 102)
    struct.pack_into("<H", data, ex.GAME_SIZE * 1, 31)
    struct.pack_into("<H", data, ex.GAME_SIZE * 101, 101)
    assert ex.read_matches(bytes(data)) == {1: 31, 101: 101}
    assert ex.match_group(1) == "histoire, match principal"
    assert ex.match_group(20) == "histoire, match secondaire"
    assert ex.match_group(101) == "rencontre"


def test_command_names_use_their_text_slot() -> None:
    data = bytearray(ex.COMMAND_SIZE * 3)
    struct.pack_into("<H", data, ex.COMMAND_SIZE * 2 + 20, 2)
    text = bytes(64) + b"Feint".ljust(32, b"\0")
    assert ex.read_command_names(bytes(data), text) == {2: "Feint"}


def test_network_nodes_links_and_objectives() -> None:
    def node(player: int, value: int, objective: int = 8, cost: int = 90) -> bytes:
        return struct.pack("<BBHHHHHH", 0, objective, 10, cost, 16, 24, player, value)

    def objective(number: int, text: bytes) -> bytes:
        return bytes([number, len(text)]) + text
    title = b"Jimmy Mach joined your team!"
    data = (struct.pack("<H", 2) + node(2517, 1) + node(0, 301, 50, 10) + struct.pack("<HHH", 0, 301, len(title))
            + title + struct.pack("<HBBB", 1, 0, 1, 1) + objective(8, b"Get scouting!"))
    nodes, links, objectives = ex.read_network(data)
    assert nodes == [ex.NetworkNode(0, 0, 8, 90, 2517, 1), ex.NetworkNode(1, 0, 50, 10, 301, 301, 0, title.decode())]
    assert links == [(0, 1)]
    assert objectives == [(8, "Get scouting!")]


def test_recruit_map_is_the_last_map_code() -> None:
    assert ex.recruit_map({3: [b"mr02b04"], 9: [b"I heard that %s is"], 12: [b"mr09b03\0"]}) == "mr09b03"


def test_search_rank_and_price() -> None:
    record = bytearray(56)
    struct.pack_into("<HB", record, 42, 301, 223)
    assert ex.read_search_ranks(bytes(record) + bytes(56)) == {301: 223}
    prices = struct.pack("<H", 2) + struct.pack("<HHHH", 1, 10, 18, 80)
    assert ex.scout_price(prices, 2) == (18, 80)


def test_item_operations_go_through_local_functions() -> None:
    code = [
        ins(1, 0x3001, (1, 15), (1, 0x200E), (1, 14), (1, 15)),  # fonction 0x200E(objet = var 14, ? = var 15)
        ins(2, 0x4099, (5, 14)),
        ins(3, 0x404B, (5, 14)),
        ins(4, 0x3001, (1, 16), (1, 0x200F)),
        ins(5, 0x200E, (1, 88), (1, 1)),  # don de l'histoire : Deer crackers
        ins(6, 0x409D, (1, 62)),  # compte la carte magnétique n° 1
        ins(7, 0x40A5, (1, 93)),
        ins(8, 0x200F, (1, 5)),
    ]
    assert ex.item_operations(code) == [("donne", 88), ("compte", 62), ("retire", 93)]


def test_minimap_names_need_the_long_form() -> None:
    code = [ins(1, 0x4037, (1, 0)), ins(2, 0x4037, (1, 1), (3, 1), (3, 2), (1, 128), (1, 96), (2, 4096), (2, 4096),
                                          (1, 0))]
    texts = {1: [b"mr01b01_mn", b"Ignored"], 2: [b"mr09b01_mn", b"Deer Park"]}
    assert ex.minimap_names(code, texts) == {"mr09b01": "Deer Park"}


def test_story_chapter_of_a_scene() -> None:
    assert ex.story_chapter(22092000) == 9
    assert ex.story_chapter(21110000) == 11
    assert ex.story_chapter(25130476) is None


def test_differences() -> None:
    assert ex.byte_runs(b"abcdefgh", b"aXcdefgY", gap=2) == [(1, 1), (7, 1)]
    assert ex.byte_runs(b"abcd", b"aXcY", gap=2) == [(1, 3)]
    assert ex.u16_differences(struct.pack("<3H", 1, 47, 3), struct.pack("<3H", 1, 48, 3)) == [(2, 47, 48)]


def test_load_refuses_another_rom(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake = tmp_path / "fake.nds"
    fake.write_bytes(b"not a rom")
    monkeypatch.setitem(ex.ROMS, "fire_en", fake)
    with pytest.raises(SystemExit, match="SHA-1"):
        ex.load("fire_en")


def test_map_mentions_need_a_whole_map_code() -> None:
    code = [ins(1, 0x4090, (3, 1)), ins(2, 0x7011, (4, 3), (3, 4)), ins(3, 0x301D, (3, 5))]
    texts = {1: [b"mr16b01"], 2: [b"mr07b03"], 3: [b"mr01b07_mn", b"Hello"]}
    assert ex.map_mentions(code, texts) == {"mr16b01", "mr07b03"}


def test_after_ending_maps() -> None:
    info = "mr16b19.mbld, 樹海（ストーリー）Ｂ－１８\nmr16b20.mbld, 樹海（クリア後）Ｂ－０１\n"
    assert ex.after_ending_maps(info) == {"mr16b20"}


def test_date_maps() -> None:
    every_chapter = [ex.Mention(c, True, frozenset({"mr02b02"})) for c in range(1, ex.CHAPTERS + 1)]
    mentions = [
        ex.Mention(1, False, frozenset({"mr07b04", "mr02b05"})),
        ex.Mention(1, False, frozenset({"mr08b03"})),
        ex.Mention(10, False, frozenset({"mr02b04"})),
        ex.Mention(10, True, frozenset({"mr01b07"})),
        ex.Mention(2, False, frozenset({"mr09b03"})),
        ex.Mention(11, False, frozenset({"mr09b02"})),  # le dernier chapitre ne retarde pas une carte
        ex.Mention(6, False, frozenset({"mr16i05"})),  # scène des méchants : la région reste au chapitre 9
        ex.Mention(9, False, frozenset({"mr16i07"})),
        ex.Mention(9, False, frozenset({"mr16i10"})),
        *every_chapter,
    ]
    maps = ["mr07b04", "mr02b02", "mr02b04", "mr01b07", "mr09b02", "mr16i05", "mr16b20", "mr17d00"]
    assert ex.date_maps(maps, mentions, {"mr16b20"}) == {
        "mr07b04": 1, "mr02b02": 1, "mr02b04": 10, "mr01b07": 10, "mr09b02": 2, "mr16i05": 9,
        "mr16b20": ex.AFTER_ENDING,
    }


def test_map_links_keep_exits_and_doors() -> None:
    door = [0] * ex.DOOR_ARGS
    locked = list(door)
    locked[ex.DOOR_KEY] = 77
    code = [ins(1, ex.OP_EXIT, *[(1, 0)] * 25), ins(2, ex.OP_LINK, *[(1, v) for v in locked]),
            ins(3, ex.OP_LINK, *[(1, v) for v in door]), ins(4, ex.OP_LINK, (1, 4), (1, 1), (1, 0), (1, 1))]
    texts = {1: [b"mr02b09"], 2: [b"mr02i10"], 3: [b"mr02i11_mn"], 4: [b"mr02i12"]}
    assert ex.map_links(code, texts) == [("mr02b09", 0), ("mr02i10", 77)]


def test_reachable_stops_at_keys_and_blocked_passages() -> None:
    links = {"a": [("b", 0), ("c", 77)], "b": [("a", 0), ("d", 0)], "c": [("a", 0)], "d": [("b", 0)]}
    assert ex.reachable("a", links) == {"a", "b", "d"}
    assert ex.reachable("a", links, blocked=[("b", "d")]) == {"a", "b"}
    assert ex.reachable("c", links, avoid=["a"]) == {"c"}


def test_shops_follow_shop_names() -> None:
    data = bytes(2 * ex.SHOP_LIST) + struct.pack(f"<{ex.SHOP_LIST}H", 9, 1, 77, 78, *[0] * (ex.SHOP_LIST - 4))
    assert ex.read_shops(data) == {1: [9, 1, 77, 78]}


def test_scene_maps_follow_the_map_test() -> None:
    code = [ins(1, ex.OP_FUNCTION, (1, 102), (1, 4118)), ins(2, ex.OP_ON_MAP, (4, 3), (1, 111)),
            ins(3, 0x7003, (4, 4), (1, 304)), ins(4, ex.OP_SCENE, (1, 22092000)),
            ins(5, ex.OP_FUNCTION, (1, 103), (1, 4118)), ins(6, ex.OP_SCENE, (1, 22092100))]
    assert ex.scene_maps(code, {2: [b"mr16i10"]}) == {22092000: "mr16i10"}


def test_area_names_are_fixed_size_records() -> None:
    data = bytearray(ex.AREA_RECORD * 14)
    data[13 * ex.AREA_RECORD:13 * ex.AREA_RECORD + 8] = "雷門中学".encode("cp932")
    assert ex.read_area_names(bytes(data)) == {13: "雷門中学"}


def test_world_map_arrivals_follow_the_story_step() -> None:
    code = [ins(1, ex.OP_CASE, (1, 2), (1, 13)), ins(2, ex.OP_LESS, (5, ex.STORY_STEP), (1, 11300)),
            ins(3, ex.OP_WARP, (3, 2)), ins(4, ex.OP_NOT_LESS, (1, 11300), (5, ex.STORY_STEP)),
            ins(5, ex.OP_LESS, (5, ex.STORY_STEP), (1, 90300)), ins(6, ex.OP_WARP, (3, 3)), ins(7, ex.OP_WARP, (3, 4)),
            ins(8, ex.OP_CASE, (1, 2), (1, 14)), ins(9, ex.OP_WARP, (3, 5))]
    texts = {3: [b"mr07b01"], 6: [b"mr07b04"], 7: [b"mr07b03"], 9: [b"mr02b02"]}
    assert ex.world_map_arrivals(code, texts) == {13: [("mr07b01", 0), ("mr07b04", 11300), ("mr07b03", 90300)],
                                                  14: [("mr02b02", 0)]}


def test_world_map_openings() -> None:
    calls = [("flag", 20), ("step", 10100), ("flag", 2), ("flag", 10), ("match", 5), ("flag", 300)]
    assert ex.world_map_openings(calls) == ({20}, {2})


def test_local_roles_follow_nested_functions() -> None:
    # 0x2000 (P7) joue la scène P7 ; 0x2001 (P9) appelle 0x2000 (P9) ; 0x2002 (P4) règle l'étape à P4
    code = [ins(1, ex.OP_FUNCTION, (1, 1), (1, 0x2000), (1, 7)), ins(2, ex.OP_SCENE_PLAY, (1, 2), (5, 7)),
            ins(3, ex.OP_FUNCTION, (1, 2), (1, 0x2001), (1, 9)), ins(4, 0x2000, (5, 9)),
            ins(5, ex.OP_FUNCTION, (1, 3), (1, 0x2002), (1, 4)), ins(6, 0x7001, (6, 65541), (5, 4)),
            ins(7, ex.OP_FUNCTION, (1, 4), (1, 4119)), ins(8, 0x2001, (1, 22010100)), ins(9, 0x2002, (1, 10200)),
            ins(10, ex.OP_FLAGS, (1, 1), (1, 13), (1, 13)), ins(11, ex.OP_MATCH, (1, 6))]
    roles = ex.local_roles(code)
    assert roles == {0x2000: {("scene", 0)}, 0x2001: {("scene", 0)}, 0x2002: {("step", 0)}}
    assert ex.role_calls(code[7:], roles) == [("scene", 22010100), ("step", 10200), ("flag", 13), ("match", 6)]


def test_script_calls_skip_debug_functions() -> None:
    code = [ins(1, ex.OP_FUNCTION, (1, 1), (1, 0x2000)), ins(2, ex.OP_DEBUG_TEXT, (3, 0)),
            ins(3, ex.OP_FLAGS, (1, 1), (1, 13), (1, 13)),
            ins(4, ex.OP_FUNCTION, (1, 2), (1, 4133)), ins(5, ex.OP_FLAGS, (1, 1), (1, 15), (1, 15)),
            ins(6, ex.OP_FLAGS, (1, 1), (1, 3), (1, 4))]
    texts = {2: ["■dbg_地図開示".encode("cp932")]}
    assert ex.script_calls(code, texts) == [("flag", 15)]
