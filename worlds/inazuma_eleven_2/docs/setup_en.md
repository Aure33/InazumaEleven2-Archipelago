# Inazuma Eleven 2 Setup Guide

**Early development: only chapters 1 and 2 have been tried in game.**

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

A chest still shows its original item: the client takes it back right after and gives the item of the multiworld.
Keep the client connected while you play, then save in the game as usual.

## PopTracker pack

Download `inazuma_eleven_2_poptracker.zip` from the release and put it in the `packs` folder of PopTracker. Load
"Inazuma Eleven 2 Archipelago", then connect with the "AP" button (address, slot name). Found chests and received keys
are marked automatically; the client tells the pack your story chapter and your area, and the pack opens its tab.
The Story tab holds the matches, chapter completions, gifts and the challenge wins tiers of your slot.

The minimaps of the released pack are grey boxes: they come from the game, which cannot be distributed. To get them,
build the pack yourself from the repository with your ROM (see the top of `tools/build_poptracker.py`).
