import unittest

from .. import ram
from ..death import (CONTROL_PASSES, END_OF_MATCH, LOST_SCORE, OUTSIDE, DeathTracker, MatchState, lose_writes,
                     match_state, points_left, reset_writes)

FIELD = MatchState(OUTSIDE, 0, 0, 0, 20500)
"""Free control on a map at the story step of the Secret Service match."""
MATCH, KICK_OFF = 2, 1
"""Phases seen in a match (research/decisions.md, C50)."""


def state(**changes) -> MatchState:
    return FIELD._replace(**changes)


def run(tracker: DeathTracker, *states: MatchState, penalty: bool = True) -> list[tuple[bool, str | None]]:
    return [tracker.in_game(each, penalty) for each in states]


class TestSendDeath(unittest.TestCase):
    def test_story_match_lost_then_played_again(self) -> None:
        """Secret Service lost 0-3: "Full Time", a scene, then the map at the same step, to play it again (C50)."""
        tracker = DeathTracker()
        results = run(tracker, state(), state(phase=MATCH, their_goals=3), state(their_goals=3, scene_running=True),
                      *[state(their_goals=3)] * (CONTROL_PASSES + 1))
        self.assertEqual([False] * (CONTROL_PASSES + 2) + [True, False], [send for send, _ in results])

    def test_defeat_imposed_by_the_story(self) -> None:
        """Gemini Storm, 2nd match (C40, C76): control for a few frames inside the scene, then the next step."""
        tracker = DeathTracker()
        step = 11200
        results = run(tracker, state(story_step=step),
                      state(phase=MATCH, their_goals=10, story_step=step, start_half=2),
                      state(their_goals=10, story_step=step, scene_running=True, start_half=2),
                      state(their_goals=10, story_step=step, start_half=2),
                      state(their_goals=10, story_step=step, scene_running=True, start_half=2),
                      *[state(their_goals=10, story_step=11300, start_half=2)] * CONTROL_PASSES)
        self.assertFalse(any(send for send, _ in results))

    def test_second_part_of_the_match_sends_nothing(self) -> None:
        """Gemini Storm, 1st match lost: the 2nd one, which starts in the second half, follows at the same step. The
        first half of Mary Times or of the Dark Emperors match ends the same way (C76)."""
        tracker = DeathTracker()
        results = run(tracker, state(story_step=11200), state(phase=KICK_OFF, their_goals=3, story_step=11200),
                      state(their_goals=3, story_step=11200, scene_running=True),
                      state(their_goals=3, story_step=11200),  # control for a few frames
                      state(phase=KICK_OFF, story_step=11200, start_half=2),
                      state(phase=MATCH, their_goals=10, story_step=11200, start_half=2))
        self.assertFalse(any(send for send, _ in results))

    def test_match_played_again_at_once(self) -> None:
        """Genesis (ch. 7) lost: "one more game?", yes, the same match starts again without control (C76)."""
        tracker = DeathTracker()
        results = run(tracker, state(phase=MATCH, their_goals=5, story_step=70800),
                      state(their_goals=5, story_step=70800, scene_running=True),
                      state(phase=KICK_OFF, their_goals=5, story_step=70800, scene_running=True),
                      state(phase=MATCH, story_step=70800))
        self.assertEqual([False, False, True, False], [send for send, _ in results])

    def test_second_part_lost_then_played_again(self) -> None:
        """Mary Times: the second part (start half 2) lost, the whole match again (start half 1); the Dark Emperors:
        the second part again (C76)."""
        for again in (1, 2):
            tracker = DeathTracker()
            results = run(tracker, state(phase=MATCH, their_goals=5, story_step=80400, start_half=2),
                          state(their_goals=5, story_step=80400, scene_running=True, start_half=2),
                          state(phase=KICK_OFF, story_step=80400, start_half=again))
            self.assertEqual([False, False, True], [send for send, _ in results], again)

    def test_story_goes_on_after_a_part_lost(self) -> None:
        """Advanced Epsilon: the first match lost 0-5, the story goes on to 81300, where the next part starts (C76)."""
        tracker = DeathTracker()
        results = run(tracker, state(phase=MATCH, their_goals=5, story_step=81270),
                      state(their_goals=5, story_step=81300, scene_running=True),
                      state(phase=KICK_OFF, story_step=81300, start_half=2))
        self.assertFalse(any(send for send, _ in results))

    def test_unknown_half_sends_nothing_at_the_next_match(self) -> None:
        tracker = DeathTracker()
        results = run(tracker, state(phase=MATCH, their_goals=5, start_half=0), state(their_goals=5, start_half=0),
                      state(phase=KICK_OFF, start_half=0))
        self.assertFalse(any(send for send, _ in results))

    def test_challenge_lost_counts_once(self) -> None:
        """Random challenge lost 0-1 (C51): the counter goes up during the match, then the score is seen at its end."""
        tracker = DeathTracker()
        results = run(tracker, state(phase=KICK_OFF, challenge_losses=0),
                      state(phase=KICK_OFF, their_goals=1, challenge_losses=1),
                      state(their_goals=1, challenge_losses=1, scene_running=True),
                      *[state(their_goals=1, challenge_losses=1)] * (CONTROL_PASSES + 1))
        self.assertEqual([False] * (CONTROL_PASSES + 2) + [True, False], [send for send, _ in results])

    def test_challenge_lost_without_goals(self) -> None:
        tracker = DeathTracker()
        results = run(tracker, state(phase=KICK_OFF), *[state(challenge_losses=1)] * CONTROL_PASSES)
        self.assertEqual([False] * CONTROL_PASSES + [True], [send for send, _ in results])

    def test_running_away_and_winning_send_nothing(self) -> None:
        tracker = DeathTracker()
        results = run(tracker, state(phase=KICK_OFF), state(), state(phase=MATCH, our_goals=2, their_goals=1), state(),
                      state(phase=MATCH, our_goals=1, their_goals=1), state())
        self.assertFalse(any(send for send, _ in results))

    def test_loaded_save_is_not_a_defeat(self) -> None:
        tracker = DeathTracker()
        self.assertFalse(tracker.in_game(state(challenge_losses=7))[0])  # first reading
        tracker.on_title_screen()
        self.assertFalse(tracker.in_game(state(challenge_losses=8))[0])
        self.assertFalse(tracker.in_game(state(challenge_losses=20))[0])  # an emulator savestate

    def test_title_screen_drops_a_waiting_defeat(self) -> None:
        tracker = DeathTracker()
        run(tracker, state(phase=MATCH, their_goals=3), state(their_goals=3, scene_running=True))
        tracker.on_title_screen()
        self.assertFalse(tracker.in_game(state(their_goals=3))[0])


class TestReceiveDeath(unittest.TestCase):
    def test_in_a_match_it_is_lost_until_the_end_and_sends_nothing(self) -> None:
        tracker = DeathTracker()
        tracker.in_game(state(phase=MATCH, our_goals=2))
        tracker.receive()
        self.assertEqual((False, "lose"), tracker.in_game(state(phase=MATCH, our_goals=2)))
        self.assertEqual((False, "lose"), tracker.in_game(state(phase=MATCH, their_goals=40)))
        results = run(tracker, state(their_goals=40, scene_running=True), state(their_goals=40))
        self.assertEqual([(False, None), (False, None)], results)

    def test_forced_score_kept_by_the_second_part_sends_nothing(self) -> None:
        """Dark Emperors: lost 0-40 to a received death in the first part, the second part keeps the score (C87)."""
        tracker = DeathTracker()
        tracker.in_game(state(phase=MATCH, story_step=101200))
        tracker.receive()
        tracker.in_game(state(phase=MATCH, story_step=101200))
        results = run(tracker, state(their_goals=40, story_step=101200, scene_running=True),
                      state(phase=KICK_OFF, their_goals=40, story_step=101200, start_half=2),
                      state(phase=MATCH, their_goals=41, story_step=101200, start_half=2),
                      state(their_goals=41, story_step=101200, scene_running=True, start_half=2),
                      state(phase=KICK_OFF, story_step=101200, start_half=2),
                      state(phase=MATCH, story_step=101200, start_half=2))
        self.assertFalse(any(send for send, _ in results))

    def test_forced_challenge_counts_nothing(self) -> None:
        tracker = DeathTracker()
        tracker.in_game(state(phase=KICK_OFF))
        tracker.receive()
        tracker.in_game(state(phase=KICK_OFF))
        results = run(tracker, state(phase=KICK_OFF, their_goals=40, challenge_losses=1),
                      state(their_goals=40, challenge_losses=1))
        self.assertFalse(any(send for send, _ in results))

    def test_running_away_cancels_it(self) -> None:
        """Owner's choice (D32): a death received on the Run away / Start screen is lost by running away."""
        tracker = DeathTracker()
        tracker.in_game(state(phase=KICK_OFF))
        tracker.receive()
        self.assertEqual((False, "lose"), tracker.in_game(state(phase=KICK_OFF)))
        self.assertEqual([(False, None), (False, None)], run(tracker, state(), state()))

    def test_outside_a_match_points_even_during_a_scene(self) -> None:
        tracker = DeathTracker()
        tracker.in_game(state(scene_running=True))
        tracker.receive()
        self.assertEqual((False, "points"), tracker.in_game(state(scene_running=True)))
        self.assertEqual((False, None), tracker.in_game(state()))

    def test_title_screen_penalty_waits_for_the_scene(self) -> None:
        tracker = DeathTracker()
        tracker.in_game(state())
        tracker.receive()
        self.assertEqual((False, None), tracker.in_game(state(scene_running=True), False))
        self.assertEqual((False, "reset"), tracker.in_game(state(), False))

    def test_dropped_on_the_title_screen(self) -> None:
        tracker = DeathTracker()
        tracker.receive()
        tracker.on_title_screen()
        self.assertEqual((False, None), tracker.in_game(state()))

    def test_client_restarted_during_a_forced_loss(self) -> None:
        tracker = DeathTracker()
        self.assertEqual((False, "lose"), tracker.in_game(state(phase=MATCH, their_goals=40)))
        results = run(tracker, state(their_goals=40), state(their_goals=40))
        self.assertFalse(any(send for send, _ in results))


class TestWrites(unittest.TestCase):
    def test_points_left(self) -> None:
        self.assertEqual([0, 0, 1, 4, 80, 152], [points_left(n) for n in (0, 1, 2, 5, 100, 190)])

    def test_lose_writes(self) -> None:
        writes = dict(lose_writes(ram.ENGLISH, state(phase=MATCH)))
        self.assertEqual(LOST_SCORE, writes[0x0C9DE8])
        self.assertEqual(LOST_SCORE, writes[0x0F9A60])
        self.assertEqual(END_OF_MATCH.to_bytes(4, "little") * 2, writes[0x0C9D60])
        self.assertNotIn(0x0C9D60, dict(lose_writes(ram.ENGLISH, state(clock=END_OF_MATCH))))

    def test_french_addresses_are_shifted(self) -> None:
        self.assertEqual([(0x0E0228, b"\1\0\0\0"), (0x0E0254, b"\5\0\0\0")], reset_writes(ram.FRENCH))

    def test_match_state(self) -> None:
        read = match_state(b"\2", b"\0\3", (110306).to_bytes(4, "little"), 20500, b"\1\0\0\0", b"\0" * 8, b"\2\0")
        self.assertEqual(MatchState(2, 0, 3, 110306, 20500, 1, False, 2), read)
