# Roadmap

The aim is an [Archipelago](https://archipelago.gg) world for *Inazuma Eleven 2* (Nintendo DS), **both versions**:
*Firestorm* and *Blizzard*, English first (`BEEP`, `BEBP`), French too (`BEEF`, `BEBF`). It is played in BizHawk
with the generic BizHawk Client and **without patching the ROM**.

It follows the [Inazuma Eleven world](https://github.com/Aure33/InazumaEleven-Archipelago): same engine, same file
formats, same method.

Work is tracked on the [project board](https://github.com/users/Aure33/projects/4). Each phase below is a
[milestone](https://github.com/Aure33/InazumaEleven2-Archipelago/milestones), and it ends with a result that can be
tested, not with a date.

## Scope of v1.0

Decided from the feasibility study (issue #3, `research/faisabilite.md`, decisions D10–D13):
- **Locations** (about 215): chests (164 placed on maps, more to locate), story matches won, the 9 chapter
  completions, and the dozen items the story gives.
- **Items**: the original items of those locations. Consumables and points are filler; equipment, manuals and
  formations are useful; the level 1–4 card keys (and any quest item the game checks in the bag) are progression.
- **Goal**: the end of the story, or the end of a chosen chapter.
- **Firestorm and Blizzard**: one world for both, **no version option**. The only location that differs is named
  after both teams ("Exclusive Match (Prominence / Diamond Dust)"), and the client accepts the four ROMs.

Options of v1.0, chosen along the way (milestone M7 and after): DeathLink, challenge wins tiers, Progressive Chapters,
friendly matches with their grades and extra teams, the goal at the end of Premium Competition Route 3, shop checks and
an experience multiplier. Chests also say in the game what they hold.

After v1.0: the connection network (issues #68 and #69).

## Milestones

| # | Milestone | Done when |
|---|---|---|
| M0 | Project setup | Board, labels, milestones, templates, ROADMAP, CONTRIBUTING, CI and research tools exist, and CI is green on `main` |
| M1 | ROM data extraction | A script reads items, chests, matches, milestones, teams, maps and techniques from the English ROMs of both versions and writes their names to `research/rom_names.md`, with the differences between the versions; the feasibility study is validated |
| M2 | Memory map | `research/ram_map.md` lists the chest flags, story flag, inventory, received-items counter and player position, each verified in game on the English ROM, and the addresses of Blizzard and of the French ROMs are known |
| M3 | Minimal world (v0.1.0) | A chapter 1 world for both versions generates, its tests pass in CI, and v0.1.0 is released |
| M4 | Minimal client (released in v0.1.0) | In a live test on each version the client sends a check, receives an item, takes back the original item and resends offline checks without duplicates; the `.apie2` file starts BizHawk and the client |
| M5 | Full story (v0.1.0) | All chapters are in the world with per-location logic (keys, chapter of each chest, version-specific content), the goal is the end of the story, and mass seed generation passes |
| M6 | PopTracker pack | A pack with the same logic as the world, with pins on the minimaps, shows correct locations on a real seed of each version |
| M7 | Options | Each chosen option is in the world, tested in game and documented |
| M8 | First multiworld (v1.0.0) | A full multiworld with other players is finished without blocking, and v1.0.0 is released |

## Versions

- `0.x` until the first multiworld game, then `1.0.0`. The version is `world_version` in
  `worlds/inazuma_eleven_2/archipelago.json`.
- Each merge to `main` rebuilds the **`dev` pre-release**, which is for testing.
- Stable versions are published by pushing a tag `vX.Y.Z` (see [CONTRIBUTING.md](CONTRIBUTING.md#releases)).
