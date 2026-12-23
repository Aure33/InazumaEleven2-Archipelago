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

The pack of a stable release shows the game's minimaps. The pack of the `dev` pre-release is built without the game, so
its maps are grey boxes (the pins and the tracking work the same). To add the maps to it from your own ROM, which is
only read:

1. Open the Archipelago Launcher and click **Inazuma Eleven 2 PopTracker maps** (with the `dev` world installed).
2. Pick your ROM (Firestorm or Blizzard, English or French), then the downloaded zip.
3. Put the new `inazuma_eleven_2_poptracker_maps.zip`, written next to the zip, in the `packs` folder of PopTracker
   instead of the first one, and reopen PopTracker.
