# 0007. Separate the engine from the research workspace

- Status: Superseded by [0008](../0008-restart-as-plain-folders-built-one-stage-at-a-time.md)
- Date: 2026-12-11
- Extends: [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md)

## Context

After [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md), `bin/research` read everything from one root: the script's own folder, or `RESEARCH_ROOT` when set. That root held both the reusable parts (the script, `runners.json`, the agent procedures, tests) and one person's research (goals, topics, findings, transcripts). Nobody else could use the engine without forking it and deleting that research, and the owner's research could not get engine updates without merging code changes into it.

The owner wants a public engine anyone can clone, and their research kept apart from it. Keeping the research private matters little to them; keeping its Git history and the repository's branch rulesets (which GitHub Free offers only on public repositories) does.

## Options considered

- **One root, as before**: simplest, but every user must fork the engine and carry their research in its history.
- **Engine and workspace as two folders, found separately (chosen)**: the engine is found from the script's path; the workspace from a flag, an environment variable, or a marker file. A workspace may override engine files.
- **Workspace in a database or hosted store**: agent CLIs navigate plain files, so a store would need an export step or a connector; it also adds a service the goals rule out.
- **Turn this repository into the engine and move the research out**: the research would stay in the engine's history unless every branch were rewritten and force-pushed.

## Decision

- The script resolves two roots. **Engine**: the folder holding `bin/research`, from the script's real path. **Workspace**: `--workspace <folder>`, then `RESEARCH_WORKSPACE`, then the nearest folder at or above the current directory holding `research.json`. With none, the command stops and points to `research init`.
- `research.json` marks a workspace and holds `{"version": 1}`, so a later format change can be detected. A common name such as `AGENTS.md` or `TOPICS.md` could match an unrelated folder; a folder without the marker is refused even when named explicitly.
- `RESEARCH_ROOT` is removed. Nothing in the repository set it.
- `runners.json`, `agents/RULES.md` and each `agents/<name>/AGENTS.md` resolve per file: the workspace's copy if it exists, otherwise the engine's. Nothing is merged inside a file. `research where` shows which applies.
- `research init <folder>` copies `templates/workspace/` without overwriting anything and copies no procedures, so a new workspace follows the engine until it overrides a file.
- Each workspace owns its `AGENTS.md` map. In `ask`, the prompt opens with the resolved procedure paths and the engine's `agents/` folder is made readable, because the map cannot know whether a procedure is an override.
- The engine is published as a fresh public repository with no history; this repository keeps the owner's research and its history, and is renamed afterwards.

## Consequences

- Anyone can clone the engine, run `research init`, and research videos without editing engine code.
- A workspace that overrides a procedure stops receiving engine changes to that file, including changes to the output formats the script parses (`## Claims` with `Quote:` lines, `## Candidate topics`, `## Ranked`/`## Inbox`). The README names those formats; `where` lists overrides.
- Tests pass a temporary workspace and the real engine, so they no longer copy `agents/` into a temporary folder.
- Opening a workspace in an agent CLI directly gives the map but not the resolved paths; the map points to `research where` for them.
- Until this repository's engine files are deleted, it is both an engine and a workspace. When it is used as both, nothing counts as an override.

## Links

- Plan "Separate the reusable research engine from the owner's research content" (plan store, `repo-plans` branch)
- [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md), which this extends
- [`README.md`](https://github.com/kirinmurphy/research-bots/tree/ffe2e63/archive/v1/README.md) and [`docs/development.md`](https://github.com/kirinmurphy/research-bots/tree/ffe2e63/archive/v1/docs/development.md) of the first version, in the last commit that held it
