from dataclasses import dataclass

from Options import Choice, DeathLink, DefaultOnToggle, PerGameCommonOptions, Range, Toggle


class Goal(Choice):
    """
    What wins the game.
    chapter: the end of the chapter set by Goal Chapter (10 is the whole story: beat the Dark Emperors).
    premium_route: for a very long game. The whole story, then the friendly matches played after it: beat Chaos at the
    end of the middle branch of Premium Competition Route 3 (offered by the Mary Times coach in Mary Times). Each team of
    Premium Routes 3 and 4 (35 teams) is a check, with grade A and S checks if Friendly Match Grades has them. Goal
    Chapter is ignored. Nothing needed to go on is placed in the Premium matches.
    """

    display_name = "Goal"
    option_chapter = 0
    option_premium_route = 1
    default = 0


class GoalChapter(Range):
    """
    With the goal "chapter": the chapter whose end wins the game. Only the locations up to that chapter are included.
    10 is the whole story: beat the Dark Emperors.
    """

    display_name = "Goal Chapter"
    range_start = 1
    range_end = 10
    default = 10


class ProgressiveChapters(DefaultOnToggle):
    """
    Each new chapter waits for one more Progressive Chapter item (9 for the whole story). The chapter starts and you
    get the Inazuma Bus, but talking to leave does nothing until you have the item: go and look for it in the places
    already visited, then come back. Off: the story is never held back.
    """

    display_name = "Progressive Chapters"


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


class FriendlyMatches(Toggle):
    """
    Winning a friendly match of the Extra Competition Route (offered by Mr Veteran on the Inazuma Bus) sends a check,
    against each of the 12 teams the story puts on the route, from Occult to Genesis. A team's check belongs to the
    chapter after the one where you first beat it.
    """

    display_name = "Friendly Matches"


class FriendlyMatchGrades(Choice):
    """
    With Friendly Matches or the goal "premium_route", the grade of a win sends more checks. A better grade also sends the lower ones, and the game
    keeps your best one.
    off: no grade checks.
    a: one more check per team for grade A (win by 3 goals or more).
    a_and_s: also grade S (win by 5 goals or more without conceding). Nothing needed to go on is placed there.
    """

    display_name = "Friendly Match Grades"
    option_off = 0
    option_a = 1
    option_a_and_s = 2
    default = 0


class FriendlyMatchExtraTeams(Toggle):
    """
    With Friendly Matches, also the 11 teams of the Extra Competition Route that the story does not bring: Umbrella,
    Inazuma Kids FC, Street Sally's, Wild, Brainwashing, Otaku, Royal Academy, Shuriken, Farm, Kirkwood and Zeus. Each
    one appears on the route after you beat its captain on a map, one after the other. Nothing needed to go on is
    placed there.
    """

    display_name = "Friendly Match Extra Teams"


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


class ExpMultiplier(Choice):
    """
    Multiplies the experience your players get from matches and challenges: x1 (the game as it is), x1_25, x1_5, x2,
    x3, x4 or x5. Parts of a point are lost (x1_25 on 9 points gives 11). The end of match screen may still show the
    normal amount.
    """

    display_name = "Experience Multiplier"
    option_x1 = 100
    option_x1_25 = 125
    option_x1_5 = 150
    option_x2 = 200
    option_x3 = 300
    option_x4 = 400
    option_x5 = 500
    default = 100


class ShopChecks(Range):
    """
    The first purchase of a shop good sends a check, and the shop shows what you will get instead of the good's name:
    this sets how many goods of each shop are checks, cheapest first (0 for none, 8 at most). The 25 shops with a
    counter count: groceries, kit shops and technique manual shops. Prices stay the same; once bought, the good is sold
    as usual. Nothing needed to go on is placed in a shop.
    """

    display_name = "Shop Checks"
    range_start = 0
    range_end = 8
    default = 0


@dataclass
class InazumaEleven2Options(PerGameCommonOptions):
    goal: Goal
    goal_chapter: GoalChapter
    progressive_chapters: ProgressiveChapters
    challenge_wins: ChallengeWins
    friendly_matches: FriendlyMatches
    friendly_match_grades: FriendlyMatchGrades
    friendly_match_extra_teams: FriendlyMatchExtraTeams
    death_link: DeathLink
    exp_multiplier: ExpMultiplier
    death_link_penalty: DeathLinkPenalty
    shop_checks: ShopChecks
