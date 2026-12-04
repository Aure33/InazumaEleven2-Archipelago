#!/usr/bin/env bash
# Fail if Git tracks a file that may contain game data: ROM, save, save state, RAM dump or ROM extract.
# Used by the "hygiene" job of .github/workflows/tests.yml; run it locally before a commit.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

patterns=(
  '*.nds' '*.srl' '*.dsi' '*.zip' '*.7z'
  '*.sav' '*.dsv' '*.SaveRAM' '*.saveram' '*.bak'
  '*.State' '*.state' '*.ds[0-9]' '*.mln'
  '*.bin' '*.bdat'
  'research/savestates/*' 'research/extracted/*' 'research/dumps/*'
)

found=$(git ls-files --cached -- "${patterns[@]}")
if [[ -n "$found" ]]; then
  echo "Game data must never be committed. Remove these files from Git:" >&2
  echo "$found" >&2
  exit 1
fi
echo "No game data tracked by Git."
