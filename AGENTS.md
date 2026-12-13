# research-bots engine: map

This repository is the research engine: the script and default agent procedures that turn software videos into checkable findings. Research itself lives in a separate workspace; see `README.md`. Read this map first, then open only the files the change needs.

## What is where

| Path | What it holds |
| --- | --- |
| `bin/research` | The script: every command, workspace lookup, and per-file overrides |
| `runners.json` | Default agent CLIs and models |
| `agents/RULES.md`, `agents/<name>/AGENTS.md` | Default evidence rules and procedures: `extractor`, `prioritizer`, `apply` |
| `templates/workspace/` | What `research init` copies into a new workspace |
| `examples/workspace/` | A mock workspace built from an invented video |
| `tests/` | Unit tests with a fake agent and fake transcript tool |
| `docs/development.md` | Read first before changing the script, procedures or docs |
| `docs/adr/` | Architecture decision records |

## Keep the changelog and decision records current

Update both in the same pull request as the change they describe.

- **`CHANGELOG.md`**: add a line under `## [Unreleased]` for every change a user or developer would notice: a new command, agent or setting, changed behavior, a removal, a fix. Use the Keep a Changelog groups (Added, Changed, Deprecated, Removed, Fixed, Security), one line per entry, written for the reader, linking the PR or ADR. Skip refactors with no behavior change, test-only edits and typo fixes.
- **`docs/adr/`**: write an ADR when a change is hard to reverse or shapes code other work depends on: a framework, provider or storage choice, a moved module boundary, a changed configuration contract, or one approach picked over real alternatives. `docs/adr/README.md` has the full test. Start one with `scripts/new-adr.sh "Decision title"` and add its row to the index.
- Never rewrite an accepted ADR's decision; write a new one that supersedes it, and raise it with the user rather than silently diverging.
- When a plan's decision log gains an entry that meets the ADR test, write the ADR in the same change.

Before opening a pull request, check both: does this change need a changelog line, and does it make or reverse an architectural decision?
