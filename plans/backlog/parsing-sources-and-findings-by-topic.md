---
id: e4yfezdp
next_action: Wait for the parsing plan "Turn one stored source into findings someone can check" (p7w3kd9x) to merge, then run /plan-promote on this plan
blocked_by: []
depends_on: [p7w3kd9x]
related: []
reviewed_commit: 7973c2d3e43c9e2bb1a874050f07669d26cca34f
worktree:
---

# Associate sources and findings with a topic

## Summary

Every stored source and every findings file will belong to a research topic. The one topic for now is `programming`. A topic is a folder in the owner's storage folder that holds that topic's own intake and parsing output, plus a topic file, `topic.md`, that says what the topic covers and what the owner cares about. The procedures in this repository then hold no rule that fits only one subject, so the same stages can serve another subject later. Choosing between several topics is not built here; the layout only leaves room for it.

## Terms

| Term | Meaning here |
| --- | --- |
| Storage folder, `<storage>` | The owner's content folder outside this repository, named in `~/.config/research-bots/settings.yml`; `setup/AGENTS.md` says how to find it |
| Topic | One research domain, such as `programming`. Its name is lowercase and hyphenated, and is also its folder's name |
| Topic folder, `<topic folder>` | `<storage>/<topic>/`: one topic's `topic.md`, review page and stage output folders |
| Topic file | `<topic folder>/topic.md`: what the topic covers, what the owner cares about, and what to skip. Owner content, so it lives in storage; the repository ships only a template |
| Domain knowledge | A rule that only makes sense for one research domain, such as "claims that would change how someone builds software". The opposite is procedure: a rule that holds for any domain, such as "skip sponsor segments" |
| Old layout | Today's storage shape, with `01-intake/` and `02-parsing/` directly under `<storage>` |
| Parsing plan | "Turn one stored source into findings someone can check" (`p7w3kd9x`), which adds stage 02 and must merge first |
| Umbrella | A form in Interpretable Context Methodology (ICM), the folder method ADR 0009 adopted: several pipelines that share only their procedures and keep their own content. Here each topic is one pipeline |

## Context

The owner wants to run research-bots for several research domains in time, starting with programming. Today the procedures and the storage layout assume a single domain.

### Current state

These points hold at commit `7973c2d`, on the parsing plan's branch (pull request kirinmurphy/research-bots#7, not yet merged into `main`), so they include stage 02:

- **Almost everything in the stages is procedure.** Domain knowledge in `stages/01-intake/` and `stages/02-parsing/` sits in two places, both in parsing's references. The first rule under "What to take" in `stages/02-parsing/references/findings.md` reads: "Take the claims that would change how someone builds software: about 10, and up to 20 for a long source." A row in `stages/02-parsing/references/cases.md` ("When a file cannot be used") reads: "Reading the whole text, nothing in it would change how someone builds software". The rest of the "What to take" list (keep a claim's hedges, skip greetings, sponsor segments and calls to subscribe, write a short summary) holds for any domain.
- **The owner's priorities are written nowhere.** `GOALS.md` says stage 03, ranking, decides what to research next "against the owner's goals", but no file holds those goals. The owner's priorities include self-hosting, cost and setup traps. Popularity numbers are something they want left out.
- **Storage has one level per stage.** ADR 0009 decided "one subfolder per stage named like the stage (`<storage>/01-intake/`)". Both stage contracts, `stages/02-parsing/references/cases.md` and `findings.md`, and the root `AGENTS.md` write paths as `<storage>/01-intake/…` and `<storage>/02-parsing/…`. `docs/development.md` describes stage output as `<storage>/NN-name/`, and `stages/01-intake/references/records.md` calls intake's index "One per storage folder's intake stage".
- **The scripts take one folder and add the stage name.** `_tools/viewer/build_viewer.py <storage folder>` reads `<arg>/01-intake/` and writes `<arg>/viewer.html`. `stages/01-intake/check/check_index.py <storage folder>` reads `<arg>/01-intake/`. Both stop with "No 01-intake folder in …" when it is missing. `check_source.py` and `check_quotes.py` take file and folder paths directly and never build a storage path.
- **Setup has one setting.** `setup/AGENTS.md` reads `storage_folder` and nothing else, and step 3 of "Create the settings" adds `viewer.html` to a Git storage folder's `.gitignore`.

### The owner's storage today

Read on 2026-12-21 from the folder the owner's settings name. It is a Dropbox folder, not a Git repository:

```text
<storage>/
  viewer.html
  01-intake/
    INDEX.md                                  2 rows
    sources/web-2026-12-15-interpretable-context-methodology/   source.md, check.md, page.md, page.html
    sources/yt-gEJ26rECifc/                                     source.md, check.md, transcript_gEJ26rECifc.txt
  02-parsing/
    INDEX.md                                  1 row
    findings/yt-gEJ26rECifc/findings.md       12 claims
```

It also holds `.DS_Store` files, which macOS writes. There is no `failed/` folder.

## Goals

- Every stored source and findings file sits in exactly one topic's folder, and its path says which.
- `topic.md` is the one home for what a topic covers and what the owner cares about. Parsing reads its scope and skip list; ranking, once built, reads its priorities.
- The repository's stages and references contain no domain knowledge.
- With one topic, the owner uses intake and parsing exactly as before: no new question, no new setting.
- The owner's existing sources and findings move into `<storage>/programming/` unchanged, with nothing deleted.

## Non-goals

- Choosing, creating, renaming or listing topics. A later plan adds that; until then every run uses `programming`.
- Sharing one stored source between topics. A source wanted by two topics is taken in twice.
- A review page across topics. Each topic folder has its own `viewer.html`.
- Detecting the old layout in the procedures. The owner's storage is moved once; others with old storage move it by hand (see Decision Log).
- Building ranking (stage 03), or the missed-claim review loop that another plan will add on top of this one.

## Proposed design

### Storage layout

```text
<storage>/
  programming/                 the topic folder; the only topic for now
    topic.md                   what it covers, what the owner cares about, what to skip
    viewer.html                intake's review page for this topic
    01-intake/                 unchanged inside: INDEX.md, sources/, failed/
    02-parsing/                unchanged inside: INDEX.md, findings/
  <another-topic>/             later, same shape
```

Inside a topic folder nothing changes: intake, parsing and the scripts see the same `01-intake/` and `02-parsing/` they see today. Only the folder they start from moves one level down.

```mermaid
flowchart LR
    S[setup/AGENTS.md] -->|locates| T["&lt;storage&gt;/programming/"]
    T -->|holds| TF[topic.md]
    T -->|holds| I[01-intake/]
    T -->|holds| P[02-parsing/]
    I -->|feeds stored text to| P
    TF -->|tells what to take| P
    TF -.->|will weigh priorities for| R[03 ranking, not built]
```

### The topic file

The repository ships `setup/topic.example.md`, beside `setup/settings.example.yml`. Its sections each have one reader:

| Section | Holds | Read by |
| --- | --- | --- |
| `# Topic: <name>` | The topic's name, matching its folder | Everyone |
| `## What it covers` | One or two sentences on the subject. A claim is on-topic when it is about this | Parsing |
| `## What I care about` | The owner's priorities, as a list | Ranking, once built. Parsing does not read it |
| `## What to skip` | Kinds of statement to leave out of findings, as a list | Parsing |

The owner's `programming/topic.md`, drafted from what they have said and confirmed with them at run time:

```markdown
# Topic: programming

## What it covers

How people build software: the tools, practices and design choices that change what a developer does or decides.

## What I care about

- Self-hosting: what can run on my own machines or accounts.
- Cost: what it costs to run, and what drives that cost.
- Setup traps: steps that are easy to get wrong, and what goes wrong.

## What to skip

- Popularity numbers, such as stars, downloads or rankings.
```

### How a run finds its topic folder

`setup/AGENTS.md` gains a section, "Find the topic folder", after "Read the settings":

1. The topic is `programming`. Choosing another is not built yet; if the owner names another topic, say so and stop.
2. The topic folder is `<storage>/programming/`. Create it if it does not exist.
3. If `<topic folder>/topic.md` does not exist, show the owner a copy of `setup/topic.example.md`, ask them to fill in or confirm each section, and write it once they agree.

Both stage contracts change step 1 from "Find the storage folder" to "Find the topic folder by following `setup/AGENTS.md` (Find the topic folder). Call it `<topic folder>`." In each contract's Inputs table, the "Storage folder" row becomes "Topic folder | Setting | `setup/AGENTS.md` (Find the topic folder)". Every path in the contracts and references then reads `<topic folder>/01-intake/…` instead of `<storage>/01-intake/…`, including the script arguments. The stages never write outside their topic folder.

### What parsing reads from the topic

Parsing adds one row to its Inputs table: `<topic folder>/topic.md`, kind Setting (owner content read every run, as the storage folder is). "What to take" in `references/findings.md` changes its first rule from the programming sentence to:

> Take the claims about what `## What it covers` in the topic file describes, leaving out what `## What to skip` names: about 10, and up to 20 for a long source. Fewer is fine.

The row in `references/cases.md` changes the same way, to "Reading the whole text, nothing in it is about what the topic file's `## What it covers` describes". The other rules under "What to take" stay, because they hold for any topic.

### Scripts

The scripts keep their behavior and receive the topic folder as their argument:

| Script | Change |
| --- | --- |
| `_tools/viewer/build_viewer.py` | Argument, docstring, usage text and the refusal of a folder inside this repository ("use a storage folder elsewhere") say topic folder. Error message: "No 01-intake folder in {folder}. Check the topic folder path, or take in a source first." It still writes `viewer.html` into the folder it was given, now the topic folder |
| `stages/01-intake/check/check_index.py` | Argument, docstring, usage text and the same error message become `<topic folder>` |
| `stages/01-intake/check/check_source.py` | Docstring usage line only: `<topic folder>/01-intake/failed/<id>` |
| `stages/02-parsing/quote-check/check_quotes.py` | None: it takes file paths and names no storage folder |

Each script's test that asserts a usage or "No 01-intake folder" message changes with it. The viewer's refusal of a folder inside a copy of this repository walks the given folder's parents, so it covers a topic folder without change.

`viewer.html` in a Git storage folder's `.gitignore` already matches the file at any depth, so setup step 3 stays as it is.

### Migrating the owner's storage

This is done once, by the session that implements this plan, after the procedure changes pass their checks. **The owner says yes before anything in storage moves.** Nothing is deleted.

1. Show the owner the moves below and ask for a yes.
2. Write a list of every file under `<storage>/01-intake/` and `<storage>/02-parsing/`, with each file's size and SHA-256, to a scratch folder (`roborepo scratch topics-migration`).
3. Stop if `<storage>/programming/` already holds `01-intake/` or `02-parsing/`.
4. Create `<storage>/programming/` and rename `01-intake/` and `02-parsing/` into it with `mv`, on the same disk, so no file is copied.
5. List the files again and compare names, sizes and hashes with step 2. Any difference: stop and report; move nothing back without the owner.
6. Write `<storage>/programming/topic.md` from the owner's confirmed text.
7. Build the review page and check the index in their new place: `python3 -I _tools/viewer/build_viewer.py <storage>/programming`, then `python3 -I stages/01-intake/check/check_index.py <storage>/programming`. Both must pass.
8. Tell the owner the old `<storage>/viewer.html` is now out of date and safe to delete, and leave it unless they say to delete it.

| Before | After |
| --- | --- |
| `<storage>/01-intake/` | `<storage>/programming/01-intake/` |
| `<storage>/02-parsing/` | `<storage>/programming/02-parsing/` |
| `<storage>/viewer.html` | Left in place for the owner; a new one is built at `<storage>/programming/viewer.html` |
| (none) | `<storage>/programming/topic.md` |

Findings files keep their `Procedure:` line, which names the commit that wrote them, so a reader can still tell they were made before topics existed.

## Implementation plan

- [ ] Write the ADR: start it with `scripts/new-adr.sh "Keep each research topic in its own folder in storage"`, record the folder-per-topic decision and the alternatives in the Decision Log, and set it to amend ADR 0009. Add its row to `docs/adr/README.md`, and add the new ADR to the "amended by" list in ADR 0009's Status line and in 0009's index row.
- [ ] Add `setup/topic.example.md` with the four sections, and "Find the topic folder" to `setup/AGENTS.md`.
- [ ] Change `stages/01-intake/AGENTS.md` to start from `<topic folder>`, with the review page at `<topic folder>/viewer.html`, and the index line in `stages/01-intake/references/records.md` from "One per storage folder's intake stage" to one per topic folder's intake stage.
- [ ] Change `stages/02-parsing/AGENTS.md`, `references/findings.md` and `references/cases.md` to start from `<topic folder>`, add `topic.md` to parsing's Inputs, and replace the two programming rules ("What to take" in `findings.md`, the no-claims row in `cases.md`).
- [ ] Change the usage and error text of the three scripts and their tests, as the Scripts table says.
- [ ] Update the root `AGENTS.md` (the storage rule, and an Actions row "Choose or add another topic": not built yet), `GOALS.md` (topics in What it does; ranking reads the topic's priorities), `docs/development.md` (stage outputs live under `<storage>/<topic>/NN-name/`), the README (open `viewer.html` in the topic folder), and `CHANGELOG.md`.
- [ ] Confirm no domain knowledge is left: search `stages/` for "software", "build", "developer" and "programming", and read each hit.
- [ ] Run the checks under Validation, then migrate the owner's storage as "Migrating the owner's storage" says, with their yes.

## Validation

### Automated

- `python3 -m unittest discover -s _tools/viewer`, `python3 -m unittest discover -s stages/01-intake/check` and `python3 -m unittest discover -s stages/02-parsing/quote-check` pass, including the changed message assertions.
- `uvx ruff@0.17.8 check` passes.
- `grep -rn "<storage>" stages _tools` finds nothing: every path and script argument in the stages starts from the topic folder. `<storage>` stays only in `setup/`, the root `AGENTS.md` and `docs/development.md`, where it names the folder that holds topic folders; read those hits and the README's "storage folder" mentions by hand, since a search cannot tell a right use from a stale one.

### Acceptance criteria

- After the migration, `<storage>/programming/` holds `topic.md`, `viewer.html`, `01-intake/` and `02-parsing/`, and the file list with hashes matches the one taken before the move.
- `check_index.py <storage>/programming` exits 0, and the rebuilt `viewer.html` shows both stored sources.
- Asking to take in a new source stores it under `<storage>/programming/01-intake/` without asking about a topic.
- Asking to parse a stored source reads `<storage>/programming/topic.md` and writes under `<storage>/programming/02-parsing/`, and its quote check passes.

## Not tested

- [ ] Parsing a source under the topic-file rule keeps the same kind of claims as before. Steps: after the migration, parse `web-2026-12-15-interpretable-context-methodology` and read its claims against `topic.md`. Expected: claims about building software, none about popularity numbers. Needs a person: whether the claims are the right ones is the owner's judgment.

## Documentation impact

| Doc | Update |
| --- | --- |
| `AGENTS.md` (root map) | Storage rule names topic folders; Actions table row for topics, not built yet |
| `GOALS.md` | Topics in "What it does"; ranking weighs the topic's priorities; procedures hold no domain knowledge |
| `setup/AGENTS.md`, `setup/topic.example.md` | Find the topic folder; the topic file template |
| `stages/01-intake/AGENTS.md`, `references/records.md` | Paths and the review page start from the topic folder; the index is one per topic folder |
| `stages/02-parsing/AGENTS.md`, `references/findings.md`, `references/cases.md` | Paths start from the topic folder; `topic.md` input; "What to take" and the no-claims row read the topic file |
| `docs/development.md` | Stage output folders live in a topic folder |
| `docs/adr/` | New ADR amending 0009, and its index row; 0009's Status line and index row name it |
| `CHANGELOG.md` | Changed: content is stored per topic; parsing reads the topic file |
| `README.md` | "Get started" says to open `viewer.html` in the storage folder; it becomes the topic folder |

## Risks

- **A run against the old layout.** Another person's storage, or a stale clone, finds no `programming/` folder; setup creates an empty one and intake starts afresh beside the old content, without error. The ADR and changelog say to move old content by hand. Accepted, per the owner's choice of a one-time move.
- **Dropbox sync during the move.** Renaming folders while Dropbox syncs can briefly show both paths on other devices. The hash comparison in step 5 checks this machine only; the owner checks other devices.
- **Topic file drift.** `topic.md` is not versioned, so an edit later changes what parsing takes without a trace in the findings. Accepted for now; the findings' `Procedure:` line records only the repository's commit.

## Open questions

None. The owner settled the four material choices on 2026-12-21; see the Decision Log.

## Decision Log

- 2026-12-21, owner: **a folder per topic** (`<storage>/<topic>/01-intake/…`, ICM's Umbrella form). Rejected: one store with a `Topic:` line in each record and index row. That stores a shared source once, but intake's index, both scripts and the review page would all have to learn topics, and findings would still need a topic in their path. The folder form leaves the scripts' behavior unchanged and keeps each topic's content apart.
- 2026-12-21, owner: **parsing captures every on-topic claim; ranking prioritizes later.** Parsing reads the topic file's scope and skip list, not its priorities. Rejected: favoring claims that touch the owner's priorities, which merges parsing with ranking, loses claims when priorities change, and gives a missed-claim check no clear rule.
- 2026-12-21, owner: **the default topic is written in `setup/AGENTS.md`.** Rejected: a `topic:` key in `settings.yml`, which starts managing topics before that is planned.
- 2026-12-21, owner: **a one-time move of the owner's storage**, done by the implementing session with their yes. Rejected: a setup step that detects the old layout on every run, which is more procedure for a case only this owner has today.
- 2026-12-21: the topic folder sits directly under `<storage>` rather than under `<storage>/topics/`, since nothing but topic folders needs to live at the storage root.
