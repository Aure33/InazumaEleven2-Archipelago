# Inazuma Eleven 2 (DS) for Archipelago

[![Tests](https://github.com/Aure33/InazumaEleven2-Archipelago/actions/workflows/tests.yml/badge.svg)](https://github.com/Aure33/InazumaEleven2-Archipelago/actions/workflows/tests.yml)

This is a work in progress: an [Archipelago](https://archipelago.gg) multiworld integration for *Inazuma Eleven 2*
(Nintendo DS), **Firestorm and Blizzard**. It is played in BizHawk with the generic BizHawk Client. The ROM is not
modified: a client reads and writes the game's memory.

It follows the [Inazuma Eleven world](https://github.com/Aure33/InazumaEleven-Archipelago), which uses the same
engine.

**Nothing is playable yet**: a first world (chapter 1) can generate multiworlds, but the client that talks to the
game does not exist yet (see the [roadmap](ROADMAP.md)). You will need your own copy of
the game, European release, revision 0:
- English: Firestorm (game code `BEEP`) or Blizzard (`BEBP`);
- French: Tempête de Feu (`BEEF`) or Tempête de Glace (`BEBF`).

This repository contains no ROM and no game data.

- [Roadmap](ROADMAP.md): scope of v1.0 and milestones
- [Project board](https://github.com/users/Aure33/projects/4)
- [Contributing](CONTRIBUTING.md): workflow, labels, releases
- [Changelog](CHANGELOG.md)

## License

[MIT](LICENSE). The repository holds no game data: the ROM, saves and anything extracted from the game stay on your
computer.
