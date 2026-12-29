# 0014. Keep scripts that several stages use in _tools

- Status: Accepted; amended by [0024](0024-have-scripts-keep-the-indexes-and-read-the-records.md)
- Date: 2026-12-20
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (the top-level folders) and [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) (where the review page builder lives, and what it prints)

## Context

The review page builder was written when intake was the only stage, so it lived in `stages/01-intake/viewer/`. The parsing stage will add its findings to the same page and rebuild it, which would make every change for parsing a change inside intake's folder. A stage is not meant to load another stage's files.

The rule in `docs/development.md` put a stage's script in that stage's folder and repository upkeep in `scripts/`. Neither fits a script that several stages run. [ICM](https://github.com/RinDig/icm-architect/blob/main/references/core.md), the folder method [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) follows, puts scripts that serve the whole workspace in `_tools/`.

The builder also compared `INDEX.md` with `sources/` and printed each difference. Only intake's procedure says what to do about one, so a later stage that rebuilt the page would print intake's differences with no instructions for them.

## Options considered

Where the builder goes:

- **Stay in intake's folder**: no move, but parsing would edit and run intake's files.
- **A top-level `viewer/` folder**: short, but a new kind of top-level folder for each shared script.
- **`_tools/viewer/` (chosen)**: ICM's own name for workspace scripts, with room for the next one.

The index comparison:

- **Keep it in the builder**: less code, but every stage that builds the page prints intake's differences.
- **Its own script in `stages/01-intake/check/` (chosen)**: only intake runs it, beside the source check, with the same exit codes.

## Decision

A script that one stage uses lives in that stage's folder. When a second stage needs it, it moves to `_tools/<name>/`. `scripts/` stays for maintaining the repository. Tests sit beside the script in each case, and a stage's contract says when to run a script from `_tools/`.

The review page builder is now `_tools/viewer/build_viewer.py`. It builds the same page as before and still names an `INDEX.md` it cannot read, but no longer compares the index. `stages/01-intake/check/check_index.py` does that, and exits 0 when the index matches, 1 for a difference or a record it could not read, and 2 when it could not run.

## Consequences

- A stage can build or extend the review page without touching intake's folder.
- The builder still reads intake's `source.md` and `check.md`, whose shapes intake's `references/records.md` defines: showing a stage's output means knowing its format.
- A record's `Procedure` line notes uncommitted changes under `stages/01-intake`, so edits to the builder no longer count there. That is right, because the builder does not shape what is stored; the index check stays under `stages/01-intake`.
- Intake runs two commands in step 8 instead of one, and a source with two index rows now has an instruction.

## Links

- [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md), [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md)
- `docs/development.md`, the rule for where a script goes
