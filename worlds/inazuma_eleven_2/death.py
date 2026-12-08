"""DeathLink (options death_link and death_link_penalty, research/decisions.md, D32 and D34).

A death is a defeat: a match lost (it ends with fewer goals than them) or a challenge (mini-match) lost (the game's
counter of challenges lost goes up). Running away from a challenge is counted apart by the game and sends nothing.

The game has no Game Over: after a story match lost, the player is back on the map at the same story step, facing the
opponent; talking to them ("one more game?") starts it again, maybe a second later. A defeat the story imposes lets
the story go on instead: the step changes. So a defeat is sent (research/decisions.md, D39):
- once the player has control again (no scene, no match, on CONTROL_PASSES passes in a row: between two parts of a
  scene, the game gives it back for about a second) at the story step of the match;
- or when the next match starts at that step, unless it is the second part of the same match: a scene splits some
  matches at half time, and the first part ends like a match, with the score of a defeat if we are behind. The second
  part starts in the second half (ram.MATCH_START_HALF), the first part in the first one.
If the step has changed first, the story went on and nothing is sent.

A received death:
- during a match or a challenge, its kick-off screen included, makes it lost: the score goes to 0-40 and the clock past
  the end, written again at each pass until it ends. Running away from a challenge then cancels the death;
- elsewhere, depends on death_link_penalty:
  - points (default): 20% of the Prestige and Friendship Points are lost, rounded up (points_left);
  - title screen: the game goes back to it and the player goes on from the last save. It waits for the end of a running
    scene (dialogue, cutscene): going back in the middle of one freezes the game;
- on the title screen, is dropped.
A defeat caused by a received death sends nothing back, even if the client is restarted before the match ends: a
match found already at 0-40 by a new client was lost that way.
"""
from __future__ import annotations

from typing import NamedTuple

from . import ram

OUTSIDE = 0
"""ram.MATCH_PHASE outside a match; any other value is a match or a challenge being played."""
END_OF_MATCH = 200_000
"""Clock written to end the match or challenge being played: past the end of both halves of any match."""
LOST_SCORE = bytes([0, 40])
"""Score (us, them) of a match lost because of a received death: too far to come back during the added time."""
CONTROL_PASSES = 10
"""Passes in a row (one every 0.5 s or so) with the player in control before a defeat is sent that way: between two
parts of a scene, the game gives control back for up to 70 frames, about 1.2 s (C76)."""
SECOND_HALF = 2
"""ram.MATCH_START_HALF of the second part of a split match; 1 for any other match, other values unknown."""


def points_left(total: int) -> int:
    """What remains of `total` points after a death: 20% are lost, rounded up."""
    return total - (total + 4) // 5


class MatchState(NamedTuple):
    phase: int
    our_goals: int
    their_goals: int
    clock: int
    story_step: int = 0
    challenge_losses: int = 0
    scene_running: bool = False
    """An event scene is running (ram.SCENE_BUSY or ram.SCENE_STEP)."""
    start_half: int = 1
    """ram.MATCH_START_HALF: the half the match being played (or the last one) starts in."""


def match_state(phase: bytes, goals: bytes, clock: bytes, story_step: int, challenge_losses: bytes,
                scene: bytes, start_half: bytes) -> MatchState:
    return MatchState(phase[0], goals[0], goals[1], int.from_bytes(clock[:4], "little"), story_step,
                      int.from_bytes(challenge_losses[:4], "little"), any(scene), int.from_bytes(start_half, "little"))


def second_part(ended: int, starting: int) -> bool | None:
    """Whether a match starting in half `starting`, after one that started in half `ended`, is the second part of the
    same match: None if a value is unknown (another address, in a release not seen in game)."""
    if not {ended, starting} <= {1, SECOND_HALF}:
        return None
    return ended != SECOND_HALF and starting == SECOND_HALF


class DeathTracker:
    """What to do with the match state read at each pass of the client: send a death, make a match lost, take points,
    reset."""

    def __init__(self) -> None:
        self.received: bool = False
        """A death was received and not applied yet."""
        self.clear()

    def clear(self) -> None:
        self.playing: bool = False
        self.goals: tuple[int, int] = (0, 0)
        """Score of the match being played, at the last reading."""
        self.match_step: int = 0
        """Story step while the match was played."""
        self.counted: bool = False
        """The defeat of the current match is handled (a challenge lost shows it twice: counter, then score)."""
        self.forced: bool = False
        """The match being played is lost because of a received death: its defeat sends nothing."""
        self.challenge_losses: int | None = None
        self.lost_at: int | None = None
        """Story step of a defeat waiting to be sent once the player has control again."""
        self.start_half: int = 1
        """ram.MATCH_START_HALF of the match being played or of the last one."""
        self.control: int = 0
        """Passes in a row with the player in control while a defeat is waiting."""

    def receive(self) -> None:
        self.received = True

    def on_title_screen(self) -> None:
        """Nothing is pending on the title screen: the counters of the save loaded next are not new defeats."""
        self.clear()
        self.received = False

    def in_game(self, state: MatchState, points_penalty: bool = True) -> tuple[bool, str | None]:
        """(send a death now, action for a received death: "lose" this match, take "points", "reset" to the title
        screen, or None)."""
        first_reading = self.challenge_losses is None
        playing = state.phase != OUTSIDE
        if first_reading and playing and bytes((state.our_goals, state.their_goals)) == LOST_SCORE:
            self.forced, self.playing = True, True  # forced before the client was restarted
        send = False
        if playing and not self.playing:  # a new match: played again, second part, or the story went on
            if self.lost_at == state.story_step and second_part(self.start_half, state.start_half) is False:
                send = True
            self.counted, self.forced, self.lost_at = False, False, None
        challenge_lost = self.challenge_losses is not None and state.challenge_losses == self.challenge_losses + 1
        match_lost = self.playing and not playing and self.goals[0] < self.goals[1]
        self.challenge_losses = state.challenge_losses
        if playing:
            self.goals, self.match_step = (state.our_goals, state.their_goals), state.story_step
            self.start_half = state.start_half
        if (challenge_lost or match_lost) and not self.counted:
            self.counted = True
            # A final split by a scene keeps its score: the second part of a match lost to a received death is still
            # lost by LOST_SCORE or more, and that is not a death of this player either (research/decisions.md, C87).
            if not self.forced and not (match_lost and self.goals[1] >= LOST_SCORE[1]):
                self.lost_at, self.control = self.match_step, 0
        if not playing:
            self.forced = False
        self.playing = playing
        if self.lost_at is not None and not playing and not state.scene_running:
            self.control += 1
            if state.story_step != self.lost_at:
                self.lost_at = None
            elif self.control >= CONTROL_PASSES:
                send, self.lost_at = True, None
        else:
            self.control = 0
        action = None
        if self.received:
            if playing:
                action, self.forced, self.received = "lose", True, False
            elif points_penalty:
                action, self.received = "points", False
            elif not state.scene_running:
                action, self.received = "reset", False
        elif self.forced and playing:
            action = "lose"  # keep the match lost until it ends
        return send, action


def lose_writes(at: ram.Addresses, state: MatchState) -> list[tuple[int, bytes]]:
    """LOST_SCORE on the result score and on the screen, and the clock past the end of the match."""
    writes = [(at.match_goals, LOST_SCORE), (at.score_shown, LOST_SCORE), (at.score_shown_copy, LOST_SCORE)]
    if state.clock < END_OF_MATCH:
        writes.append((at.match_time, END_OF_MATCH.to_bytes(4, "little") * 2))
    return writes


def reset_writes(at: ram.Addresses) -> list[tuple[int, bytes]]:
    """Scene "title screen", then the scene manager's step that reads it."""
    return [(at.scene_mode, (1).to_bytes(4, "little")), (at.scene_step, (5).to_bytes(4, "little"))]
