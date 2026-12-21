# Changing this repository

- The product is the Markdown in `AGENTS.md`, `GOALS.md`, `setup/` and `stages/`, with the scripts in `stages/` and `_tools/` that its procedures run. `AGENTS.md` at the root is the map; `docs/`, `scripts/`, `archive/` and `.github/` maintain the repository and no action reads them.
- Keep the root map short. It holds rules for every action and a table from action to folder. Detail belongs in the stage's folder.
- Each stage is a numbered folder, `stages/NN-name/`. Its `AGENTS.md` has four sections, in this order: `## Inputs` (a table of what it reads, marked working, setting or reference), `## Process` (numbered steps), `## Outputs` (what it writes, under `<storage>/NN-name/`) and `## Check` (how the output is checked, by a script or by the owner, and what pass and fail mean). Sections for unusual cases can sit between or after them. Stable rules and templates the stage follows go in its `references/` folder; a stage reads only its own references and the previous stage's output.
- When adding a stage, add its row to the map's Actions table and update the stage list in `GOALS.md`. The README links to both and repeats neither.
- `docs/workflow.html` draws the stages and their steps by hand. When a change adds a stage or changes a step, what it stores, a check or a point where the owner decides, update the page in the same pull request.
- When planning or making a change that adds a stage or top-level folder, or moves files across folder boundaries, use the ICM architect skill if your agent has it. Where it disagrees with an ADR, the ADR wins: [0009](adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) departs from ICM on purpose, keeping stage output in the storage folder and the map in one file.
- Personal settings live outside the repository, in `~/.config/research-bots/settings.yml`, read as `setup/AGENTS.md` describes. Add a new setting there and to `setup/settings.example.yml`, never as an ignored file in the repository.
- Add a script only when a stage shows a need a procedure cannot meet, and record that need in an ADR ([0008](adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).
- A script that one stage uses lives in that stage's folder; one that several stages use lives in `_tools/<name>/`, and moves there when a second stage needs it; `scripts/` is for maintaining the repository ([0014](adr/0014-keep-scripts-that-several-stages-use-in-tools.md)). Tests sit beside the script in each case. Run intake's check tests (the source check and the index check) with `python3 -m unittest discover -s stages/01-intake/check`, and the viewer's with `python3 -m unittest discover -s _tools/viewer`. The viewer's do not cover the page's own JavaScript, so open the built page after changing `template.html`.
- Check the Python with [Ruff](https://docs.astral.sh/ruff/), set up in `ruff.toml`: `uvx ruff@0.17.8 check`, or `pipx run ruff==0.17.8 check`. Either runs that version without installing it. CI runs the same version, so change it in `.github/workflows/test.yml` and here together. Its formatter is not used. An exemption (`# noqa: <rule>`) says why on the same line.
- Stored sources and findings are research content. Never commit them here; they belong in the storage folder.
- `archive/v1/` is frozen. Change it only to keep it runnable; its tests run with `python3 -m unittest discover -s archive/v1/tests`.

## Keep the changelog and decision records current

Update both in the same pull request as the change they describe.

- **`CHANGELOG.md`**: add a line under `## [Unreleased]` for every change a user or developer would notice: a new stage, procedure or setting, changed behavior, a removal, a fix. Use the Keep a Changelog groups (Added, Changed, Deprecated, Removed, Fixed, Security), one line per entry, written for the reader, linking the PR or ADR. Skip edits with no visible effect and typo fixes.
- **`docs/adr/`**: write an ADR when a change is hard to reverse or shapes work that depends on it: a storage choice, a moved folder boundary, a changed file convention, or one approach picked over real alternatives. `docs/adr/README.md` has the full test. Start one with `scripts/new-adr.sh "Decision title"` and add its row to the index.
- Never rewrite an accepted ADR's decision; write a new one that supersedes it, and raise it with the owner rather than silently diverging. A record for an approach no longer in use moves to `docs/adr/archive/` and keeps its number.
- When a plan's decision log gains an entry that meets the ADR test, write the ADR in the same change.

Before opening a pull request, check both: does this change need a changelog line, and does it make or reverse an architectural decision?
