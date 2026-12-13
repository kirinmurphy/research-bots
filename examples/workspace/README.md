# Example workspace

A mock workspace made with `research init`, then one `research ingest` of an invented video (`EXAMPLEvid1`). Nothing here is real research. Try the engine against it without touching your own:

```bash
bin/research --workspace examples/workspace where
bin/research --workspace examples/workspace ask "What should I research next?"
```

Unlike a real workspace, it keeps its transcript in `sources/` under Git, so the quotes in the findings file can be checked against it. The map files (`AGENTS.md`, `CLAUDE.md`) and `research.json` are the template's, unchanged.
