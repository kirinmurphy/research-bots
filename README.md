# research-bots

Turn software videos and documentation into findings you can check, and decide which topics are worth researching next.

research-bots is a folder of plain Markdown procedures. Open it in an agent tool that reads files and runs commands (Claude Code, Codex, or another), and ask for what you want: the tool reads the map in `AGENTS.md`, finds the folder for that action, and follows its procedure. There is no script to install or platform to run.

```text
source (video, page, document)
   → intake    store its content, with where it came from      built
   → parsing   claims, quotes, open questions                  not built yet
   → ranking   what to research next, against your goals       not built yet
   → research  one topic in depth, from primary sources        not built yet
```

`GOALS.md` says what the project is for. It is being rebuilt one stage at a time, so each piece is added only when it is needed and understood ([ADR 0008](docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).

## Get started

You need an agent tool that can read files and run commands, and [pipx](https://pipx.pypa.io) to install the tools intake uses: [yt-transcript-cli](https://github.com/kirinmurphy/youtube-transcript-cli) for YouTube videos and [trafilatura](https://github.com/adbar/trafilatura) for web pages. The agent checks for each and asks before installing it.

1. Choose a storage folder for your content, outside this repository: a Git repository, a Google Drive or Dropbox folder synced to your computer, or a plain folder.
2. Open this folder in your agent tool and ask, for example: "Take in https://www.youtube.com/watch?v=VIDEO_ID". The first time, it asks for your storage folder and saves it in `~/.config/research-bots/settings.yml` (see `setup/settings.example.yml`), outside the repository, so every copy and worktree of it finds the same folder.

The source is saved under `01-intake/sources/<id>/` in your storage folder, with a `source.md` record of where it came from and which version of the procedure took it in, and listed in `01-intake/INDEX.md`.

The repository holds only the workflow; your content stays in your storage folder, so the workflow can be shared and updated without it.

## Folders

| Path | What it holds |
| --- | --- |
| `AGENTS.md` | The map: rules every action follows, and which folder handles which action |
| `GOALS.md` | What the project is for, and which stages are built |
| `setup/` | How personal settings, such as the storage folder, are found and created |
| `stages/01-intake/` | Stage 1: how sources are taken in and stored |
| `archive/v1/` | The first version, a Python script with its procedures; kept as a reference and still runnable |
| `docs/adr/` | Decision records |

## The first version

`archive/v1/` holds the earlier design: `bin/research` with `ingest`, `rank`, `accept` and `ask` commands. It still runs from there (`archive/v1/bin/research --workspace <folder> <command>`); see `archive/v1/README.md`.
