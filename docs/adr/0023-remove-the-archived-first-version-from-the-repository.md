# 0023. Remove the archived first version from the repository

- Status: Accepted
- Date: 2026-12-29
- Amends: [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) (where the first version is kept)

## Context

[0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) moved the first version (v1) to `archive/v1/`, kept runnable as a reference while the stages were rebuilt. All four stages are now built and nothing uses it. It was 1,811 of the repository's 8,482 lines, its tests ran on every pull request, and its own `AGENTS.md` files and goals looked like part of the product to a newcomer.

## Options considered

- **Keep it in `archive/v1/`**: at hand, but every reader and every pull request pays for it.
- **Remove it and link to the last commit that held it (chosen)**: Git keeps every file, and one link opens it.
- **Move it to its own repository**: a second place to maintain for code nobody runs.

## Decision

`archive/v1/` is removed. It stays readable in [commit ffe2e63](https://github.com/kirinmurphy/research-bots/tree/ffe2e63/archive/v1). Records 0006 and 0007, which describe it, stay in `docs/adr/archive/`.

## Consequences

- A `research` command that pointed into this repository no longer works. To run v1, check out that commit.
- CI still tests on Python 3.9, because main's required checks name that version and the scripts support it.

## Links

- [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md)
