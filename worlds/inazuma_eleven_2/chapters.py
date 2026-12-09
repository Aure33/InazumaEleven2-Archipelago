"""Option progressive_chapters: the next chapter waits for one more Progressive Chapter item (research/decisions.md,
C81 and D41).

Each chapter starts with a scene or two, then hands control back in the Inazuma Bus until the player says they are
ready to leave. At that quiet moment the client writes story step - 1, a value no script reads: talking does nothing
until the client writes the step back. The Japan map keeps every region already visited, so the player can go and look
for the item.
"""
from __future__ import annotations

QUIET_STEPS = {2: 20130, 3: 30150, 4: 40150, 5: 50110, 6: 60200, 7: 70150, 8: 80150, 9: 90200, 10: 100150}
"""Chapter -> story step at which it waits in the bus (research/ram_map.md)."""


def items_needed(chapter: int) -> int:
    """Progressive Chapter items needed to play chapter `chapter` (the part after the story needs those of chapter 10)."""
    return min(chapter, len(QUIET_STEPS) + 1) - 1


def held_step(chapter: int) -> int:
    """Story step of a story held at the start of `chapter`."""
    return QUIET_STEPS[chapter] - 1


def step_to_write(story_step: int, received: int, goal_chapter: int) -> tuple[int, int, bool] | None:
    """(new story step, chapter, now locked) when a story with `received` items has to be held or released, else None.
    Nothing after the goal chapter is locked."""
    for chapter, quiet in QUIET_STEPS.items():
        if story_step == quiet and chapter <= goal_chapter and received < items_needed(chapter):
            return held_step(chapter), chapter, True
        if story_step == held_step(chapter) and received >= items_needed(chapter):
            return quiet, chapter, False
    return None


def reachable_chapter(chapter: int, received: int) -> int:
    """The chapter of the story as the logic sees it: not beyond what the items received open."""
    return min(chapter, received + 1)
