#!/usr/bin/env bash
# Replace the PopTracker pack of a published stable release with the one that shows the room minimaps (issue #110).
# CI has no ROM, so it publishes grey boxes. The minimaps come from the English Firestorm ROM and never go into Git.
#   tools/release_pack.sh vX.Y.Z [--dry-run]     (ROM: the research copy, or IE2_RESEARCH_DIR, see paths.py)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

tag=${1:?usage: tools/release_pack.sh vX.Y.Z [--dry-run]}
option=${2:-}
if [[ -n "$option" && "$option" != "--dry-run" ]]; then
  echo "Unknown option: $option" >&2
  exit 1
fi
archipelago=${ARCHIPELAGO:-$HOME/Coding/ArchipelagoRom/Archipelago}

# The pack is made from the world's data: they must be those of the release (the Launcher tool and the tests are not
# part of the pack).
if ! git diff --quiet "$tag" -- 'worlds/inazuma_eleven_2/*.py' worlds/inazuma_eleven_2/archipelago.json \
    tools/poptracker_pins.json ':!worlds/inazuma_eleven_2/__init__.py' \
    ':!worlds/inazuma_eleven_2/minimap_tool.py' ':!worlds/inazuma_eleven_2/test/'; then
  echo "The world here is not the one of $tag: check out $tag first." >&2
  exit 1
fi

IE2_ROM=fire_en research/.venv/bin/python research/scripts/minimap.py render build/tracker_assets/minimaps
"$archipelago/.venv/bin/python" tools/build_poptracker.py --require-minimaps
"$archipelago/.venv/bin/python" tools/check_poptracker.py
mkdir -p build/release
cp build/poptracker/inazuma_eleven_2.zip build/release/inazuma_eleven_2_poptracker.zip
if [[ "$option" == "--dry-run" ]]; then
  echo "Not published: build/release/inazuma_eleven_2_poptracker.zip"
  exit 0
fi
gh release upload "$tag" build/release/inazuma_eleven_2_poptracker.zip --clobber
echo "Pack of $tag replaced."
