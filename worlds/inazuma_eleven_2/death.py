"""DeathLink (options death_link and death_link_penalty, research/decisions.md, D32 and D34).

A death is a defeat: a match lost (it ends with fewer goals than them) or a challenge (mini-match) lost (the game's
counter of challenges lost goes up). Running away from a challenge is counted apart by the game and sends nothing.

The game has no Game Over: a story match lost is played again, the player being back on the map at the same story
step. A defeat the story imposes lets the story go on instead. So a defeat is only sent once the player has control
again (no scene, no match) at the story step of the match; if another match starts first or the step has changed, the
story went on and nothing is sent.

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


def match_state(phase: bytes, goals: bytes, clock: bytes, story_step: int, challenge_losses: bytes,
                scene: bytes) -> MatchState:
    return MatchState(phase[0], goals[0], goals[1], int.from_bytes(clock[:4], "little"), story_step,
                      int.from_bytes(challenge_losses[:4], "little"), any(scene))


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
        if playing and not self.playing:  # a new match: a defeat still waiting was one the story goes on after
            self.counted, self.forced, self.lost_at = False, False, None
        challenge_lost = self.challenge_losses is not None and state.challenge_losses == self.challenge_losses + 1
        match_lost = self.playing and not playing and self.goals[0] < self.goals[1]
        self.challenge_losses = state.challenge_losses
        if playing:
            self.goals, self.match_step = (state.our_goals, state.their_goals), state.story_step
        if (challenge_lost or match_lost) and not self.counted:
            self.counted = True
            if not self.forced:
                self.lost_at = self.match_step
        if not playing:
            self.forced = False
        self.playing = playing
        send = False
        if self.lost_at is not None and not playing and not state.scene_running:
            send, self.lost_at = state.story_step == self.lost_at, None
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
