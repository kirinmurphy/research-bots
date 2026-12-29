# 0022. Name each stage's contract CONTEXT.md

- Status: Accepted
- Date: 2026-12-29
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (what a stage's contract file is named)

## Context

[0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) kept the name `AGENTS.md` for stage contracts, where Interpretable Context Methodology (ICM) uses `CONTEXT.md`, because agent tools other than Claude look for `AGENTS.md`. That matters only for a file a tool loads by itself, and in normal use no tool loads a stage's contract that way:

- [Codex](https://developers.openai.com/codex/guides/agents-md) loads `AGENTS.md` from the project root down to the folder it starts in, which is normally the root.
- [Claude Code](https://code.claude.com/docs/en/memory), by default, does not load `AGENTS.md` files in subfolders when the root has a `CLAUDE.md`, as this repository does.

An agent opens a contract because the root map gives its path, so any name works. The owner also works in another ICM project, where `CONTEXT.md` works in both Claude and Codex, and found the two names for one thing confusing.

## Options considered

- **Keep `AGENTS.md`**: no change to make, and Codex started inside a stage folder loads the contract by itself. But one name means two things here, the map and a contract, and differs from other ICM projects.
- **`CONTEXT.md` in each stage (chosen)**: each name has one meaning in the stages and at the root, and the layout matches ICM.
- **Rename `setup/AGENTS.md` too**: `setup/` is not a stage and has no four-part contract, so this decision leaves it alone.

## Decision

- Each stage's contract is `stages/NN-name/CONTEXT.md`, with the same four sections as before.
- The map stays in the root `AGENTS.md`, and `setup/AGENTS.md` keeps its name.
- `scripts/check_repo.py` requires the new name.
- The review page builder, which refuses a storage folder inside a copy of this repository, recognizes a copy by either name, so copies made before this change are still refused.

## Consequences

- A contract is found only through the root map or another file that names its path. An agent started inside a stage folder must be pointed to it.
- Paths to contracts in the Links sections of earlier records were updated; their decisions were not.
- Stored records name the commit they were made with, so an older one may refer to a commit where the contract was still `AGENTS.md`.

## Links

- `AGENTS.md`: the map that names each contract's path
- [ICM's stage contract](https://github.com/RinDig/icm-architect/blob/main/SKILL.md)
