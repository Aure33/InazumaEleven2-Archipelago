from dataclasses import dataclass

from Options import PerGameCommonOptions, Range


class GoalChapter(Range):
    """
    The chapter whose end wins the game. Only the locations up to that chapter are included.
    10 is the whole story: beat the Dark Emperors.
    """

    display_name = "Goal Chapter"
    range_start = 1
    range_end = 10
    default = 10


@dataclass
class InazumaEleven2Options(PerGameCommonOptions):
    goal_chapter: GoalChapter
