# Changing the tool

- `bin/research` is one Python file using only the standard library, compatible with Python 3.9. Keep it that way.
- Two modes, on purpose:
  - **Scripted steps** (`ingest`, `rank`): repeatable and checkable. The script builds each prompt from `agents/RULES.md`, the agent's `AGENTS.md` and the input, runs it in an empty folder with no tools, and writes every output file itself. Codex has no switch that turns tools off, so under Codex these steps run with `--sandbox read-only`: the agent can read files and run read-only commands, but cannot write. The prompt already carries everything the step needs, and the script checks quotes against the transcript either way.
  - **Navigation** (`ask`): open-ended questions. The CLI runs in the workspace with read-only tools, starts from the workspace's `AGENTS.md` map, and opens what it needs. The prompt opens with one line giving the resolved path of every procedure, and the engine's `agents/` folder is added as a readable folder (the runner's `add_dir_flag`) whenever any procedure comes from it. The script saves the answer.
- Nothing tool-specific belongs outside `runners.json`.
- `findings/`, `TOPICS.md` and `GOALS.md` are research data in the workspace: change them through `bin/research` or by the owner's hand.
- Read and write files as UTF-8 through `read` and `write_atomic`, so a failed write never leaves a partial file a retry would trust. Change `TOPICS.md` only inside `topics_lock`, reading it there, so two runs cannot overwrite each other's topics.
- Run `python3 -m unittest discover -s tests` after changing the script. Tests never call a model or the network.

## Engine and workspace

The script works with two folders ([ADR 0007](../../../docs/adr/archive/0007-separate-the-engine-from-the-research-workspace.md)):

- **Engine**: the folder holding `bin/research`, found from the script's own real path, so a symlink on `PATH` works. It holds the default `runners.json`, `agents/`, `templates/workspace/` and `examples/workspace/`.
- **Workspace**: one user's research. The first match wins: `--workspace <folder>`, then `RESEARCH_WORKSPACE`, then the nearest folder at or above the current directory that holds `research.json`. A folder without `research.json`, or with a `version` other than 1, is refused. With no match, the command stops and points to `init`.

`init` runs before any workspace exists, so `main` handles it before resolving one. Every other command resolves the workspace first, then loads `runners.json`, then fills in the `--runner` default (`RUNNER`, then the config's `default_runner`). `where` skips loading the config, so it still runs when a workspace's `runners.json` is broken.

`runners.json`, `agents/RULES.md` and each `agents/<name>/AGENTS.md` resolve per file through `Roots.resolve`: the workspace's copy if it has one, otherwise the engine's. Nothing is merged inside a file. When the engine's own checkout is the workspace, nothing counts as an override. Command functions take a `Roots` value (engine and workspace) so tests can pass a temporary workspace with the real engine. `examples/workspace/` keeps its map files identical to `templates/workspace/`; a test checks this.

Keeping `CHANGELOG.md` and `docs/adr/` current is covered in `AGENTS.md`.
