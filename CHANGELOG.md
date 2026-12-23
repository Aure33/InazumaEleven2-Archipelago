# Changelog

This file lists the notable changes to the world. Versions follow `world_version` in
`worlds/inazuma_eleven_2/archipelago.json`. The `Unreleased` section becomes the notes of the `dev` pre-release.

## Unreleased

- PopTracker: the pack of a stable release now shows the game's minimaps. The pack of v0.2.0 was replaced too:
  download it again to get them.
- PopTracker: new Launcher tool, **Inazuma Eleven 2 PopTracker maps**, that adds the minimaps to the pack of a `dev`
  build (which keeps grey boxes) from your own ROM. The ROM is only read; the four ROMs work.
- PopTracker: the grey boxes of a `dev` pack now read "Map not included (game image)" instead of a build instruction.

## 0.2.0 - 2026-12-10

New options (progressive chapters, friendly matches, shop checks, experience multiplier, a long goal against Chaos),
chests that say what they hold, and fixes of Death Link and of the client.

- PopTracker pack: readable labels in the Story, Shops and Premium tabs; the Premium branches are numbered as on the
  game's screen.
- Fix: the message in BizHawk after a check ("Sent X to Y") was missing for matches, chapter completions, gifts,
  challenge wins and friendly matches.
- Shops: point rewards have a shorter name, so that the player's name fits in the list.
- Fix: after a reconnection to the server, shops kept their original names and chests their original message until the
  client was restarted.
- Fix, Goal `premium_route`: Chaos could not be reached, as the game waits for a DS wireless connection before it. The
  client now stands in for it. This also works in games already generated.
- Option **Goal**: `premium_route` is a goal for a very long game: play the whole story, then beat **Chaos** at the end
  of the middle branch of Premium Competition Route 3 (after the end of the story). Every team of Premium Routes 3 and 4
  (35) is a check, with grade A and S checks from Friendly Match Grades; "Chapter 10 Completed" is a check too. Nothing
  needed to go on is placed there. The PopTracker pack has a Premium tab.
- Option **Shop Checks** (0 to 8 goods per shop, 0 by default): the first purchase of a good is a check, in the 25 shops
  with a counter, cheapest goods first. In the shop, a good to check reads "item (player)" (your own items too); the
  client takes one copy back after the purchase. Nothing needed to go on is placed in a shop. The PopTracker pack has a
  Shops tab.
- **Chests say what they hold**: opening one shows the Archipelago item (and the player it is for) instead of the
  game's original item. This is in the client, so it also works in games already generated.
- Option **Experience Multiplier** (`x1_25`, `x1_5`, `x2`, `x3`, `x4`, `x5`; `x1` by default): matches and challenges
  give your players more experience. The client changes the game's gain in memory while it is connected.
- Fix, Death Link: the client misread the match state (it followed the opposing team's form, which depends on the goal
  difference). A match lost by one or two goals sent no death; a match 3 goals behind sent one before it was over; a
  death received while leading by 3 goals took points instead of losing the match.
- Fix, Death Link: a death received in the first half of the final match no longer comes back. The second half keeps
  the 0-40, and losing it was sent to the other players as a new death.
- Option **Friendly Matches**: winning against each of the 12 story teams of the Extra Competition Route (Mr Veteran,
  on the Inazuma Bus) is a check. Option **Friendly Match Grades**: grade A, or grades A and S, are checks too. Both
  are off by default. The PopTracker pack shows them.
- Option **Friendly Match Extra Teams**: the 11 other teams of the Extra Competition Route (Umbrella, Inazuma Kids FC,
  Street Sally's, Wild, Brainwashing, Otaku, Royal Academy, Shuriken, Farm, Kirkwood, Zeus) are checks too, with their
  grades. Beat each captain on his map first. Nothing needed to go on is placed there. Off by default.
- Option **Progressive Chapters**, **on by default**: each new chapter waits for one more Progressive Chapter item
  (9 for the whole story). The chapter starts in the Inazuma Bus, but you cannot leave until the item is received;
  the places already visited stay open. A YAML file that does not name the option now gets it: set
  `progressive_chapters: false` to play as before. Games already generated are never held back. The PopTracker pack
  shows how many you have. With the option on, nothing needed to go on is on the challenge wins locations (unless the
  goal is chapter 2).

## 0.1.1 - 2026-12-07

Fix of the PopTracker pack.

- PopTracker pack: the challenge wins tiers (option **Challenge Wins**) are in the Story tab, in the chapter 2
  card; only the tiers of your slot show.

## 0.1.0 - 2026-12-07

First version of the world: the whole story of Inazuma Eleven 2, on Firestorm and Blizzard.

- World for both game versions: treasure chests, story matches and challenges, story gifts and chapter completions,
  from chapter 1 to the end of the story. Option **Goal Chapter** (1 to 10). The card keys and the two door keys are
  the progression items; they can be in every region, except Royal Academy Redux (you cannot come back to it) and,
  with the goal at chapter 10, the institute (it leaves the map when chapter 10 starts).
- Story gifts as locations: Deer crackers, Megaton Head, Cloister Strip, Secret Scrapbook and Promise pendant. Megaton
  Head and Promise pendant are shuffled into the multiworld (the client takes the gift back); the quest items stay
  with you.
- Option **Challenge Wins** (0 to 10): checks at 1, 3, 5, 10, 15, 20, 25, 30, 40 and 50 random challenges won,
  from chapter 2 on. The story's challenges do not count.
- Option **Death Link**: every defeat (match or challenge) sends a death, a match lost and played again included,
  except running away and the defeats the story imposes. A received death loses the match or challenge being played
  (0-40), or else, with **Death Link Penalty**, costs 20% of your Prestige and Friendship Points (default) or sends you
  back to the title screen.
- BizHawk client for the four European releases (Firestorm and Blizzard, English and French): sends opened chests and
  story progress, gives received items, takes back the original item of a chest, and sends the goal. Tried in game on
  the English releases, from chapter 1 to the goal.
- `.apie2` patch file: "Open Patch" starts BizHawk with your ROM and the BizHawk Client. The ROM is not modified.
- PopTracker pack (`inazuma_eleven_2_poptracker.zip`): every map with a chest, with a pin on each one, a Story tab,
  automatic tracking. Not tried with a real seed yet.
