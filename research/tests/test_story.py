"""Tests de story_steps.py sur des scripts fabriqués (pas de ROM)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import extract_rom_data as ex
import story_steps as st
from ssd import Instruction


def ins(number: int, opcode: int, *args: tuple[int, int]) -> Instruction:
    """args = (type, valeur)…"""
    return Instruction(number, opcode, tuple(t for t, _ in args), tuple(v for _, v in args))


def test_step_bound_reads_both_sides() -> None:
    assert st.step_bound(ins(1, st.OP_EQUAL, (5, 65541), (1, 10600))) == ("=", 10600)
    assert st.step_bound(ins(1, st.OP_EQUAL, (1, 11300), (5, 65541))) == ("=", 11300)
    assert st.step_bound(ins(1, st.OP_LESS, (5, 65541), (1, 11900))) == ("<", 11900)
    assert st.step_bound(ins(1, st.OP_LESS, (1, 11300), (5, 65541))) == (">", 11300)
    assert st.step_bound(ins(1, st.OP_NOT_MORE, (1, 11500), (5, 65541))) == ("≥", 11500)
    assert st.step_bound(ins(1, st.OP_NOT_MORE, (5, 65541), (1, 11800))) == ("≤", 11800)
    assert st.step_bound(ins(1, st.OP_EQUAL, (5, 65546), (1, 2))) is None


def test_read_triggers() -> None:
    code = [ins(1, ex.OP_FUNCTION, (1, 1), (1, 0x2000), (1, 7)), ins(2, ex.OP_SCENE_PLAY, (1, 2), (5, 7)),
            ins(3, ex.OP_FUNCTION, (1, 2), (1, 4116)), ins(4, ex.OP_ON_MAP, (4, 5), (3, 0)),
            ins(5, st.OP_NOT_MORE, (1, 11500), (5, 65541)), ins(6, st.OP_LESS, (5, 65541), (1, 11900)),
            ins(7, st.OP_EQUAL, (4, 8), (1, 229)), ins(8, 0x4015), ins(9, 0x2000, (1, 22011450)),
            ins(10, ex.OP_FUNCTION, (1, 3), (1, 4119)), ins(11, ex.OP_ON_MAP, (4, 12), (3, 1)),
            ins(12, st.OP_EQUAL, (5, 65541), (1, 10900))]
    texts = {4: [b"mr08b03"], 11: [b"mr07i01"]}
    [trigger] = st.read_triggers(code, texts)
    assert (trigger.kind, trigger.maps, trigger.condition, trigger.trigger, trigger.scenes) == (
        "parler", ["mr08b03"], "11500–11899", "perso 229", [22011450])


def test_read_scene_and_chapter() -> None:
    code = [ins(1, ex.OP_FUNCTION, (1, 1), (1, 0x2000), (1, 4)), ins(2, 0x7001, (6, 65541), (5, 4)),
            ins(3, ex.OP_FUNCTION, (1, 2), (1, 0x2001), (1, 6)), ins(4, ex.OP_MATCH, (5, 6)),
            ins(5, 0x2001, (1, 1)), ins(6, 0x2001, (1, 1)), ins(7, ex.OP_FLAGS, (1, 1), (1, 21), (1, 21)),
            ins(8, 0x2000, (1, 11300))]
    scene = st.read_scene(22011200, code, {})
    assert (scene.steps, scene.matches, scene.flags, scene.scenes) == ([11300], [1], [21], [])
    assert st.scene_chapter(22011200) == 1
    assert st.scene_chapter(22501102) == 11
    assert st.scene_chapter(23002517) is None
