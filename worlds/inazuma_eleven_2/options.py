from dataclasses import dataclass

from Options import Choice, DeathLink, PerGameCommonOptions, Range


class GoalChapter(Range):
    """
    The chapter whose end wins the game. Only the locations up to that chapter are included.
    10 is the whole story: beat the Dark Emperors.
    """

    display_name = "Goal Chapter"
    range_start = 1
    range_end = 10
    default = 10


class ChallengeWins(Range):
    """
    Winning challenges (the mini-matches met at random while walking around, from chapter 2 on) sends checks at 1, 3,
    5, 10, 15, 20, 25, 30, 40 and 50 wins. This sets how many of these tiers are locations: 0 for none, 10 for all of
    them (up to 50 wins). The story's challenges do not count (if one is ever lost and the story goes on anyway, it
    costs one challenge more).
    """

    display_name = "Challenge Wins"
    range_start = 0
    range_end = 10
    default = 0


class DeathLinkPenalty(Choice):
    """
    With Death Link, what a death received outside a match does (during a match or a challenge, it is always lost 0-40).
    points: you lose 20% of your Prestige and Friendship Points.
    title_screen: the game goes back to the title screen: you go on from your last save.
    """

    display_name = "Death Link Penalty"
    option_points = 0
    option_title_screen = 1
    default = 0


@dataclass
class InazumaEleven2Options(PerGameCommonOptions):
    goal_chapter: GoalChapter
    challenge_wins: ChallengeWins
    death_link: DeathLink
    death_link_penalty: DeathLinkPenalty
