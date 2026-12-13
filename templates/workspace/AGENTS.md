# Research workspace: map

This folder turns software videos into checkable findings and decides what to research next. Read this map first, then open only the files the request needs.

## What is where

| Path | What it holds |
| --- | --- |
| `GOALS.md` | What the owner is building and cares about. The lens for every recommendation and ranking. |
| `TOPICS.md` | The research queue: Ranked, Inbox, Done |
| `findings/videos/<id>.md` | Claims, quotes, open questions and candidate topics from one video |
| `findings/applied/<name>.md` | What a video means for one specific project |
| `sources/` | Cached transcripts (not in Git); quote from these exactly |
| `agents/` | Optional: this workspace's own versions of the engine's procedures |
| `research.json` | Marks this folder as a research workspace |

Procedures: run `research where` or read the paths in the prompt. Always follow the evidence rules (`agents/RULES.md` in that list).

## Common requests

| Request | Do this |
| --- | --- |
| "What should I research next?" | Read `GOALS.md` and the Ranked list in `TOPICS.md`; explain the top items and their reasons |
| "What does video X mean for project Y?" | Follow the apply procedure (`agents/apply/AGENTS.md` in that list) |
| "Tell me about topic Z" | Search `findings/` for it; separate what videos claim from what is verified |
| New video | `research ingest <url>` does this; do not extract by hand |
| Re-rank topics | `research rank`, then the owner reviews and runs `research accept` |

Answer from the files. When the files do not settle something, say so instead of guessing.
