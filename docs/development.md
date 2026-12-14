# Changing this repository

- The product is the Markdown in this repository. `AGENTS.md` at the root is the map; each stage has a folder with its own `AGENTS.md` procedure.
- Keep the root map short. It holds rules for every action and a table from action to folder. Detail belongs in the stage's folder.
- When adding a stage, add its row to the map's Actions table and update the stage list in `GOALS.md` and `README.md`.
- Add a script only when a stage shows a need a procedure cannot meet, and record that need in an ADR ([0008](adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).
- Stored sources and findings are research content. Never commit them here; they belong in the storage folder.
- `archive/v1/` is frozen. Change it only to keep it runnable; its tests run with `python3 -m unittest discover -s archive/v1/tests`.

## Keep the changelog and decision records current

Update both in the same pull request as the change they describe.

- **`CHANGELOG.md`**: add a line under `## [Unreleased]` for every change a user or developer would notice: a new stage, procedure or setting, changed behavior, a removal, a fix. Use the Keep a Changelog groups (Added, Changed, Deprecated, Removed, Fixed, Security), one line per entry, written for the reader, linking the PR or ADR. Skip edits with no visible effect and typo fixes.
- **`docs/adr/`**: write an ADR when a change is hard to reverse or shapes work that depends on it: a storage choice, a moved folder boundary, a changed file convention, or one approach picked over real alternatives. `docs/adr/README.md` has the full test. Start one with `scripts/new-adr.sh "Decision title"` and add its row to the index.
- Never rewrite an accepted ADR's decision; write a new one that supersedes it, and raise it with the owner rather than silently diverging. A record for an approach no longer in use moves to `docs/adr/archive/` and keeps its number.
- When a plan's decision log gains an entry that meets the ADR test, write the ADR in the same change.

Before opening a pull request, check both: does this change need a changelog line, and does it make or reverse an architectural decision?
