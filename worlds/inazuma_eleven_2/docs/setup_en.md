# Inazuma Eleven 2 Setup Guide

## What you need

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 or newer.
- [BizHawk](https://tasvideos.org/BizHawk) 2.10 or newer.
- Your own ROM of the European release, Firestorm or Blizzard, English (game code `BEEP` / `BEBP`) or French
  (`BEEF` / `BEBF`).

## Setup

1. Install `inazuma_eleven_2.apworld` (Archipelago Launcher > "Install APWorld").
2. Fill in the YAML template, put it in your `Players` folder (or send it to whoever generates).
3. Generate and host the multiworld. You receive a `.apie2` file.

## Playing

1. In the Archipelago Launcher, use "Open Patch" and choose your `.apie2` file. The first time, it asks for your ROM
   and for BizHawk. It starts BizHawk with the connector script and the BizHawk Client.
2. In the client, type the address of the room and your slot name.
3. Start a **new game** and play.

A chest says what it really holds: the client takes the original item back right after and gives the items of the
multiworld. Keep the client connected while you play, then save in the game as usual.

## PopTracker pack

Download `inazuma_eleven_2_poptracker.zip` from the release and put it in the `packs` folder of PopTracker. Load
"Inazuma Eleven 2 Archipelago", then connect with the "AP" button (address, slot name). Found chests and received keys
are marked automatically; the client tells the pack your story chapter and your area, and the pack opens its tab.
The Story tab holds the matches, chapter completions, gifts and the challenge wins tiers of your slot.

The minimaps of the released pack are grey boxes: they are images of the game, which cannot be distributed. To get
them, add them from your own ROM (the ROM is only read, and nothing is sent anywhere):

1. Download `inazuma_eleven_2_poptracker.zip` (do not put it in PopTracker yet).
2. Open the Archipelago Launcher and click **Inazuma Eleven 2 PopTracker maps** (with the world installed).
3. Pick your ROM (Firestorm or Blizzard, English or French: the maps are the same), then pick the zip.
4. It writes `inazuma_eleven_2_poptracker_maps.zip` next to the zip. Put that one in the `packs` folder of PopTracker
   instead of the first, and reopen PopTracker.

Do this again for each new version of the pack. Do not share the pack with the maps: it contains images of the game.
From the command line: `python worlds/inazuma_eleven_2/minimap_tool.py <ROM.nds> <pack.zip>`.
