# Changelog

This file lists the notable changes to the world. Versions follow `world_version` in
`worlds/inazuma_eleven_2/archipelago.json`. The `Unreleased` section becomes the notes of the `dev` pre-release.

## Unreleased

- First version of the world, for both game versions: treasure chests, story matches and chapter completions of the
  whole story, option **Goal Chapter** (1 to 10), card keys and door keys as progression. Only chapters 1 and 2 have
  been tried in game.
- BizHawk client for the four European releases (Firestorm and Blizzard, English and French): sends opened chests and
  story matches, gives received items, takes back the original item of a chest, and sends the goal.
- `.apie2` patch file: "Open Patch" starts BizHawk with your ROM and the BizHawk Client. The ROM is not modified.
- PopTracker pack (`inazuma_eleven_2_poptracker.zip`): every map with a chest, with a pin on each one, a Story tab,
  automatic tracking. Not tried with a real seed yet.
- Story gifts are locations: Deer crackers, Megaton Head, Cloister Strip, Secret Scrapbook and Promise pendant. Megaton
  Head and Promise pendant are shuffled into the multiworld (the client takes the gift back); the quest items stay
  with you. The PopTracker pack shows them in the Story tab.
- Option **Challenge Wins** (0 to 10): checks at 1, 3, 5, 10, 15, 20, 25, 30, 40 and 50 random challenges won,
  from chapter 2 on. The story's challenges do not count.
- Option **Death Link**: every defeat (match or challenge) sends a death, except running away and the defeats the story
  imposes. A received death loses the match or challenge being played (0-40), or else, with **Death Link Penalty**,
  costs 20% of your Prestige and Friendship Points (default) or sends you back to the title screen.
- Death Link: a story match lost and played again right away (talking to the opponent again) now sends a death too,
  and the end of the first part of a match that a cutscene splits at half time no longer can.
- Fix: the Umbrella Junior High chest that disappears during chapter 1 (Practice gloves) is no longer a location, and
  with a goal of chapter 9 or 10 the Raimon chests that disappear in chapter 9 never hold anything needed.
- Fix: the Dora & Friends challenge (chapter 8) is no longer a location: the story never starts it. Challenge win
  checks no longer come one win late from chapter 8 on.
- Progression items can now be in every region (Nara, Hokkaido, Kyoto, Ehime, Osaka, Fukuoka, Okinawa, Mount Fuji):
  they stay open on the Japan map once visited. Royal Academy Redux, which you cannot come back to, still holds none.
- Fix: with the goal at chapter 10, the institute's chests no longer hold progression items: the institute leaves the
  map when chapter 10 starts.
- The Robot Guards match (chapter 9) now needs only the first two card keys: the crystal room is behind the first two
  security doors.
