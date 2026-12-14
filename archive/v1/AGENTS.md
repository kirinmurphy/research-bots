# research-bots v1 engine (archived): map

This folder is the first version of the research engine, kept unchanged as a reference: the script and default agent procedures that turn software videos into checkable findings. It is no longer developed. Its decision records are archived in the repository's docs/adr/archive folder, and its changelog entries stay in the repository's changelog.

It still runs from the repository root as archive/v1/bin/research --workspace FOLDER COMMAND. Read this map first, then open only the files you need.

## What is where

| Path | What it holds |
| --- | --- |
| `bin/research` | The script: every command, workspace lookup, and per-file overrides |
| `runners.json` | Default agent CLIs and models |
| `agents/RULES.md`, `agents/<name>/AGENTS.md` | Default evidence rules and procedures: `extractor`, `prioritizer`, `apply` |
| `templates/workspace/` | What `research init` copies into a new workspace |
| `examples/workspace/` | A mock workspace built from an invented video |
| `tests/` | Unit tests with a fake agent and fake transcript tool; run them from the repository root with python3 -m unittest discover -s archive/v1/tests |
| `docs/development.md` | How the script was built, and why |
| `.github/workflows/test.yml` | The CI workflow v1 ran on; inert in this folder |
