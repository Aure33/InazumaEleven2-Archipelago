# Contributing

## Never commit game data

Do not commit any of the following:
- the ROM;
- saves and save states;
- RAM dumps;
- files or raw tables extracted from the ROM.

Only names and facts go into `research/`, each with its source. `.gitignore` blocks the usual file types, and the
`hygiene` check in CI fails if one of them is tracked. You can run that check locally with
`tools/check_no_game_files.sh`.

## Workflow

1. **Issue first.** Every change starts from an issue on the
   [project board](https://github.com/users/Aure33/projects/4). The issue says what the goal is and has a "Done
   when" list that can be tested. Use the templates: *Task*, *Research question* or *Bug report*.
2. **One branch per issue**, named `<type>/<issue number>-<short-slug>`, for example `research/10-chest-flags`,
   `feat/15-minimal-world` or `fix/31-duplicate-item`. Types are `feat`, `fix`, `research`, `tooling`, `docs`,
   `ci` and `chore`.
3. **Small commits** with a clear message. Commits made with Claude end with
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
4. **Pull request** with `Closes #<n>` in the description, filled from the template. Opening it moves the card to
   *In review*.
5. **Merge** once the checks are green and the "Done when" list is ticked. Pull requests are **squash merged**, so
   each issue gives one commit on `main`. The branch is then deleted, and the issue closes and moves to *Done*.

Dependabot pull requests (monthly updates of the GitHub Actions) are the only ones without an issue: check the
release notes of the action for breaking changes, then merge if the checks are green.

The repository is private on a free plan, so GitHub cannot enforce these rules. They are a convention.

## Board

| Status | Meaning |
|---|---|
| Backlog | Known, but not ready to start yet |
| Ready | The goal and the done criterion are clear |
| In progress | Someone is working on it, on its branch |
| In review | A pull request is open |
| Done | Merged, or answered |

## Labels

| Label | Use |
|---|---|
| `type: *` | Kind of work: `bug`, `feature`, `research`, `tooling`, `docs`, `ci` |
| `version: *` | `both` (Firestorm and Blizzard alike) or `specific` (differs between them) |
| `area: *` | Part of the project: `world`, `client`, `logic`, `rom-data`, `poptracker` |
| `needs-user` | Waiting for an action or a decision from the project owner |
| `blocked` | Cannot progress until something else is done |
| `experimental` | May be dropped if it does not work |

## Code

- The world is in `worlds/inazuma_eleven_2/`. Internal imports are relative and Archipelago imports are absolute.
- Python code is typed and follows the Archipelago style (`docs/style.md` in Archipelago).
- Every memory address lives in `ram.py`, with a comment.
- Language: code, item and location names, and world docs are in English. Research notes (`research/`) are in
  French.
- Tests: the world tests run against Archipelago **0.6.8**, in CI and locally from an Archipelago clone with
  `AP_TEST_WORLDS=inazuma_eleven_2 pytest`.

## Releases

- **Dev**: every push to `main` rebuilds the `dev` pre-release, made of the apworld and the YAML template. Its
  notes are the `## Unreleased` section of `CHANGELOG.md`. Nothing is built until the world exists.
- **Stable**:
  1. Set `world_version` in `worlds/inazuma_eleven_2/archipelago.json`.
  2. Rename `## Unreleased` in `CHANGELOG.md` to `## X.Y.Z — <title>` and add a new, empty `## Unreleased` above it.
  3. Merge.
  4. Run `git tag -a vX.Y.Z -m "…" && git push origin vX.Y.Z`. The release workflow checks that the tag matches
     `world_version`, runs the tests and publishes the release.
  5. Run `tools/release_pack.sh vX.Y.Z` on a PC that has the ROM: CI publishes a PopTracker pack with grey boxes, and
     the script replaces it with the one that shows the game's minimaps. They never go into Git.
