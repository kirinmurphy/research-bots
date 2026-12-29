# 0008. Restart as plain folders built one stage at a time

- Status: Accepted; amended by [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md), [0015](0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md) and [0023](0023-remove-the-archived-first-version-from-the-repository.md)
- Date: 2026-12-14
- Supersedes: [0006](archive/0006-run-agents-as-markdown-folders-through-existing-agent-clis.md), [0007](archive/0007-separate-the-engine-from-the-research-workspace.md)

## Context

The first version (v1) ran Markdown procedures through a Python script of about 700 lines. The script built every prompt, ran a configured agent CLI with its tools off, checked quotes, resolved per-file overrides between an engine folder and a workspace folder, and guarded `TOPICS.md` with a lock and a content hash. Each piece answered a real problem. Together they had moved far enough from the original aims that the owner could no longer follow how the tool was built.

One of the videos the tool studied described a simpler convention: a folder with a short map file at its root, and procedure files that the model opens as it needs them, in whatever agent tool is in use.

## Options considered

- **Keep v1 and extend it** (the backlog plan for in-depth topic research): the most capability soonest, but it adds to the part the owner already cannot follow.
- **Trim v1 in place**: removes pieces, but every removal has to be weighed against code that depends on it.
- **Start again from a map and one folder per stage, archiving v1 (chosen)**: slower to regain features, but each piece is added on purpose and understood when it is.

## Decision

- v1 moves unchanged to `archive/v1/`, where it still runs and its tests still pass. It is a reference, not a dependency.
- The repository root holds the product goals (`GOALS.md`) and a map (`AGENTS.md`) with the rules every action follows and which folder handles which action.
- Each stage gets its own folder with its own `AGENTS.md` procedure, added one stage at a time: intake first, then parsing, ranking and research.
- An agent tool opened on the repository follows the procedures directly. A script is added only when a stage shows a need a procedure cannot meet, such as a check an agent cannot be trusted with, and that need is written down when it is added.
- Stored sources are research content and stay out of this repository, in a storage folder each person names in an ignored file (`intake/storage.local.md`).

## Consequences

- There is no `research` command at the root. CI runs only the archived v1 tests, so that main's required checks keep reporting; it checks nothing in the new folders. A `research` link on `PATH` that pointed at `bin/research` must point at `archive/v1/bin/research` to keep working.
- The guarantees v1's script enforced (tools off during extraction, quotes checked against the transcript, a reviewed ranking that cannot overwrite newer topics) do not exist yet. Each comes back only when its stage is rebuilt and the need is confirmed.
- Where stored sources live is open: a Git repository, a Google Drive or Dropbox folder synced to the computer, or a database. A synced folder or a repository works with the intake procedure as written; a database would need a new decision.
- ADR numbers continue from 0008. Records 0006 and 0007 stay readable in `docs/adr/archive/`.

## Links

- [`archive/v1/`](https://github.com/kirinmurphy/research-bots/tree/ffe2e63/archive/v1): the first version, in the last commit that held it
- `stages/01-intake/CONTEXT.md`: the first rebuilt stage (moved there by 0009)
