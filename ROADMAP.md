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

To be decided from the feasibility study (issue #3), as for the first game. Expected, from Inazuma Eleven:
- **Locations**: chests, story matches, story milestones.
- **Items**: consumables are filler; manuals and equipment are useful; key items the game checks in the bag are
  progression.
- **Goal**: the end of the story.

Options later, which can also differ between Firestorm and Blizzard: challenges, recruitment, DeathLink, post-game.

## Milestones

| # | Milestone | Done when |
|---|---|---|
| M0 | Project setup | Board, labels, milestones, templates, ROADMAP, CONTRIBUTING, CI and research tools exist, and CI is green on `main` |
| M1 | ROM data extraction | A script reads items, chests, matches, milestones, teams, maps and techniques from the English ROMs of both versions and writes their names to `research/rom_names.md`, with the differences between the versions; the feasibility study is validated |
| M2 | Memory map | `research/ram_map.md` lists the chest flags, story flag, inventory, received-items counter and player position, each verified in game on the English ROM, and the addresses of Blizzard and of the French ROMs are known |
| M3 | Minimal world (v0.1.0) | A chapter 1 world for both versions generates, its tests pass in CI, and v0.1.0 is released |
| M4 | Minimal client (v0.2.0) | In a live test on each version the client sends a check, receives an item, takes back the original item and resends offline checks without duplicates; the `.apie2` file starts BizHawk and the client |
| M5 | Full story (v0.x) | All chapters are in the world with per-location logic (keys, chapter of each chest, version-specific content), the goal is the end of the story, and mass seed generation passes |
| M6 | PopTracker pack | A pack with the same logic as the world, with pins on the minimaps, shows correct locations on a real seed of each version |
| M7 | Options | Each chosen option is in the world, tested in game and documented |
| M8 | First multiworld (v1.0.0) | A full multiworld with other players is finished without blocking, and v1.0.0 is released |

## Versions

- `0.x` until the first multiworld game, then `1.0.0`. The version is `world_version` in
  `worlds/inazuma_eleven_2/archipelago.json`.
- Each merge to `main` rebuilds the **`dev` pre-release**, which is for testing.
- Stable versions are published by pushing a tag `vX.Y.Z` (see [CONTRIBUTING.md](CONTRIBUTING.md#releases)).
