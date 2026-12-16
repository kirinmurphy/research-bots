# research-bots

Turn software videos into checkable findings and a ranked list of topics worth researching.

Agents are folders of Markdown. One small script runs them through whichever agent CLI you choose (Claude Code, Codex, or anything that reads a prompt on stdin), so neither the model nor the tool is baked in.

```text
video URL → transcript → extractor → findings/videos/<id>.md + candidate topics
                                              ↓
                you add topics by hand → TOPICS.md Inbox
                                              ↓
                  prioritizer proposes a ranking → you review → research accept
```

## Engine and workspace

This repository is the **engine**: the script, the default agent procedures, and the runner settings. Your research lives in a separate **workspace** folder: your goals, your topic queue, your findings and cached transcripts. You update the engine with `git pull` without touching your research, and you can keep your workspace private, public, or out of Git entirely.

## Get started

You need Python 3.9 or later, [yt-transcript-cli](https://github.com/kirinmurphy/youtube-transcript-cli), and at least one agent CLI signed in (`claude` or `codex`).

```bash
git clone https://github.com/kirinmurphy/research-bots.git
mkdir -p ~/.local/bin   # or any other folder on your PATH
ln -s "$PWD/research-bots/archive/v1/bin/research" ~/.local/bin/research
research init ~/research
cd ~/research
git init   # optional, but gives you a history of every finding and ranking
```

`init` creates the folder with `research.json` (which marks it as a workspace), a blank `GOALS.md`, an empty `TOPICS.md`, the `AGENTS.md` map, a `CLAUDE.md` that points to it, and a `.gitignore` for cached transcripts. Running it again on a workspace changes nothing. Describe what you are building in `GOALS.md`: it is the lens for every ranking and recommendation.

Then, from anywhere inside the workspace:

```bash
research ingest 'https://www.youtube.com/watch?v=VIDEO_ID'
research rank
research accept
```

- `ingest` caches the transcript in `sources/` (not in Git), writes findings to `findings/videos/<id>.md`, checks every quote against the transcript, and adds candidate topics to the Inbox in `TOPICS.md`. It skips videos that already have findings; pass `--refresh` to redo one.
- `rank` writes `TOPICS.proposed.md` and prints the diff. It warns when a topic disappears or a link points to a file that does not exist.
- `accept` replaces `TOPICS.md` with the proposal. Edit the proposal first if you disagree, but keep its first line: it records which `TOPICS.md` the proposal was made from, and `accept` refuses the proposal if `TOPICS.md` has changed since (for example, an ingest added topics). Run `rank` again in that case.

You can also add topics to the Inbox by hand, in the same `- Name — question` form.

`examples/workspace/` is a mock workspace built from an invented video. Try `research --workspace examples/workspace where` from this folder to see one without making your own.

### Which workspace a command uses

The first of these that matches:

1. `--workspace <folder>`, before the command: `research --workspace ~/research rank`
2. The `RESEARCH_WORKSPACE` environment variable
3. The nearest folder at or above the current directory that holds `research.json`

With none, the command stops and tells you to run `research init`.

## Ask questions and apply findings

```bash
research ask "What should I research next?"
research ask --dir ~/projects/my-app --save findings/applied/VIDEO_ID--my-app.md \
  "Follow agents/apply/AGENTS.md: apply findings/videos/VIDEO_ID.md to the project in ~/projects/my-app."
```

`ask` runs the agent CLI inside your workspace with read-only tools. It starts from the workspace's `AGENTS.md` map and opens only what the question needs. The prompt also lists where each procedure file is, and the engine's `agents/` folder is made readable, so "Follow agents/apply/AGENTS.md" works whether you use the default procedure or your own. `--dir` lets it read another project, and `--save` writes the answer to a file in the workspace.

If you open the workspace in Claude Code or Codex yourself, the map is all the agent gets; it points to `research where` for the procedure paths.

**Two modes, on purpose:** repeatable steps whose output can be checked (`ingest`, `rank`) are scripted, and the agent runs in an empty folder with no tools where the tool allows it. Open questions (`ask`) let the agent navigate.

## Change an agent for your workspace

Any of these engine files can be replaced in a workspace by a file at the same path:

| File | Controls |
| --- | --- |
| `agents/RULES.md` | Evidence rules every agent follows |
| `agents/extractor/AGENTS.md` | What is pulled from a transcript, and the findings format |
| `agents/prioritizer/AGENTS.md` | How topics are merged and ranked |
| `agents/apply/AGENTS.md` | How a video's findings are turned into changes for one project |
| `runners.json` | Which agent CLIs and models run the agents (see below) |

Copy the engine's file into your workspace and edit it there. The whole file replaces the engine's; nothing is merged. A file you have not copied keeps following the engine, so `git pull` in the engine updates it. A file you have copied does not: you take over its upkeep.

`research where` lists each of these files, whether it is your override or the engine's default, and its full path.

**Keep the formats the script reads.** `ingest` parses the extractor's answer, so an extractor override must keep:

- a `## Claims` section whose items each carry a `Quote: "..."` line with the exact words from the transcript;
- a `## Candidate topics` section of `- Name — question` lines.

`rank` expects the prioritizer to answer with a whole `TOPICS.md` that keeps `## Ranked` and `## Inbox` sections and lists merged topic names after `Also:`. Changing these breaks the quote check or topic tracking without an error.

Edits take effect on the next run. Agents never write files: the script saves all output.

The quote check ignores case and punctuation. It shows the video said something, not that it is true.

## Choose the tool and model

Pick a runner per command with `--runner` or the `RUNNER` variable:

```bash
research --runner codex rank
```

`runners.json` holds two command templates per runner and a model per agent. `{model}` and `{output_file}` are filled in at run time, and an empty model lets the tool use its own default.

| Key | Used by | What it must do |
| --- | --- | --- |
| `command` | `ingest`, `rank` | Read the prompt on stdin and print the answer, or write it to `{output_file}`, with no tools if the tool can turn them off. Codex cannot: it runs with `--sandbox read-only`, so it can still read files and run read-only commands. |
| `navigate` | `ask` | The same, run inside the workspace with read-only tools. Without it, `ask` refuses that runner. |
| `add_dir_flag` | `ask` | Optional: the flag that lets the tool read another folder (the engine's `agents/`, and each `--dir`). Each folder goes where the template has `{add_dirs}`, or right after the executable when it has none. |

To add a tool, add an entry with a `command`, and a `navigate` if you want `ask` to work with it. To use your own models or tools, copy `runners.json` into your workspace.

Each findings file records the runner and model that wrote it, so you can compare them.

**Known limit:** Claude Code runs in safe mode, so only the workspace's instructions apply. Codex also loads your global Codex instructions (`~/.codex/AGENTS.md`), which can change its answers.

## Checks

```bash
python3 -m unittest discover -s tests
```

The tests use a fake agent and a fake transcript tool, so they need no network or model. To change the engine, read `docs/development.md` first.
