---
id: e4yfezdp
next_action: Wait for the parsing plan "Turn one stored source into findings someone can check" (p7w3kd9x, pull request #7) to merge and have the owner answer the open question on when storage moves, then run /plan-promote on this plan
blocked_by: []
depends_on: [p7w3kd9x]
related: []
reviewed_commit: ba98548932f7b5d73d1c9dc9fb2505f940550f2f
worktree:
case_study: write
---

# Associate sources and findings with a subject

## Summary

Every stored source and every findings file will belong to a research subject. The one subject for now is `programming`. A subject is a folder in the owner's storage folder that holds that subject's own intake and parsing output, plus a subject file, `subject.md`, that says what the subject covers and what the owner cares about. The procedures in this repository then hold no rule that fits only one subject, so the same stages can serve another subject later. Choosing between several subjects is not built here; the layout only leaves room for it.

## Terms

| Term | Meaning here |
| --- | --- |
| Storage folder, `<storage>` | The owner's content folder outside this repository, named in `~/.config/research-bots/settings.yml`; `setup/AGENTS.md` says how to find it |
| Subject | One research domain, such as `programming`. Its name is lowercase and hyphenated, and is also its folder's name |
| Topic | Unchanged: one thing to research within a subject, as in "Rank topics to research" in the root `AGENTS.md`. Ranking (stage 03) ranks topics; research (stage 04) researches one |
| Subject folder, `<subject folder>` | `<storage>/<subject>/`: one subject's `subject.md`, review page and stage output folders |
| Subject file | `<subject folder>/subject.md`: what the subject covers, what the owner cares about, and what to skip. Owner content, so it lives in storage; the repository ships only a template |
| Domain knowledge | A rule that only makes sense for one research domain, such as "claims that would change how someone builds software". The opposite is procedure: a rule that holds for any domain, such as "skip sponsor segments" |
| Old layout | Today's storage shape, with `01-intake/` and `02-parsing/` directly under `<storage>` |
| Parsing plan | "Turn one stored source into findings someone can check" (`p7w3kd9x`), which adds stage 02 and must merge first |
| Umbrella | A form in Interpretable Context Methodology (ICM), the folder method ADR 0009 adopted: several pipelines that share only their procedures and keep their own content. Here each subject is one pipeline |

## Context

The owner wants to run research-bots for several research domains in time, starting with programming. Today the procedures and the storage layout assume a single domain.

### Current state

These points hold at commit `ba98548`, on the parsing plan's branch (pull request kirinmurphy/research-bots#7, not yet merged into `main`), so they include stage 02:

- **Almost everything in the stages is procedure.** Domain knowledge in `stages/01-intake/` and `stages/02-parsing/` sits in two places, both in parsing's references. The first rule under "What to take" in `stages/02-parsing/references/findings.md` reads: "Take the claims that would change how someone builds software: about 10, and up to 20 for a long source." A row in `stages/02-parsing/references/cases.md` ("When a file cannot be used") reads: "Reading the whole text, nothing in it would change how someone builds software". The rest of the "What to take" list (keep a claim's hedges, skip greetings, sponsor segments and calls to subscribe, write a short summary) holds for any domain.
- **The owner's priorities are in no file.** `GOALS.md` says stage 03, ranking, decides what to research next "against the owner's goals", but no repository or storage file holds them. The owner has named self-hosting, cost and setup traps as priorities, and popularity numbers as something to leave out.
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

- Every stored source and findings file sits in exactly one subject's folder, and its path says which.
- `subject.md` is the one home for what a subject covers and what the owner cares about. Parsing reads its scope and skip list; ranking, once built, reads its priorities.
- The repository's stages and references contain no domain knowledge.
- With one subject, the owner uses intake and parsing exactly as before: no new question, no new setting.
- The owner's existing sources and findings move into `<storage>/programming/` unchanged, with nothing deleted.

## Non-goals

- Choosing, creating, renaming or listing subjects. A later plan adds that; until then every run uses `programming`.
- Sharing one stored source between subjects. A source wanted by two subjects is taken in twice.
- A review page across subjects. Each subject folder has its own `viewer.html`.
- Detecting the old layout in the procedures. The owner's storage is moved once; others with old storage move it by hand (see Decision Log).
- Building ranking (stage 03), or a later review that looks for claims parsing missed, which another plan will add on top of this one.

## Proposed design

### Storage layout

```text
<storage>/
  programming/                 the subject folder; the only subject for now
    subject.md                 what it covers, what the owner cares about, what to skip
    viewer.html                intake's review page for this subject
    01-intake/                 unchanged inside: INDEX.md, sources/, failed/
    02-parsing/                unchanged inside: INDEX.md, findings/
  <another-subject>/           later, same shape
```

Inside a subject folder nothing changes: intake, parsing and the scripts see the same `01-intake/` and `02-parsing/` they see today. Only the folder they start from moves one level down.

```mermaid
flowchart LR
    S[setup/AGENTS.md] -->|finds| TF[subject.md]
    S -->|finds| I[01-intake/]
    I -->|feeds stored text to| P[02-parsing/]
    TF -->|tells what to take| P
    TF -.->|will give priorities to| R[03 ranking, not built]
```

### The subject file

The repository ships `setup/subject.example.md`, beside `setup/settings.example.yml`. Its sections each have one reader:

| Section | Holds | Read by |
| --- | --- | --- |
| `# Subject: <name>` | The subject's name, matching its folder | Everyone |
| `## What it covers` | One or two sentences on the subject. Parsing takes a claim when it is about this | Parsing |
| `## What I care about` | The owner's priorities, as a list | Ranking, once built. Parsing does not read it |
| `## What to skip` | Kinds of statement to leave out of findings, as a list | Parsing |

The owner's `programming/subject.md`, drafted from what they have said and confirmed with them at run time:

```markdown
# Subject: programming

## What it covers

How people build software: the tools, practices and design choices that change what a developer does or decides.

## What I care about

- Self-hosting: what can run on my own machines or accounts.
- Cost: what it costs to run, and what drives that cost.
- Setup traps: steps that are easy to get wrong, and what goes wrong.

## What to skip

- Popularity numbers, such as stars, downloads or rankings.
```

### How a run finds its subject folder

`setup/AGENTS.md` gains a section, "Find the subject folder", after "Read the settings":

1. The subject is `programming`. Choosing another is not built yet; if the owner names another subject, say so and stop.
2. The subject folder is `<storage>/programming/`. Create it if it does not exist.
3. If `<subject folder>/subject.md` does not exist, show the owner a copy of `setup/subject.example.md`, ask them to fill in or confirm each section, and write it once they agree.

Both stage contracts change step 1 from "Find the storage folder" to "Find the subject folder by following `setup/AGENTS.md` (Find the subject folder). Call it `<subject folder>`." In each contract's Inputs table, the "Storage folder" row becomes "Subject folder | Setting | `setup/AGENTS.md` (Find the subject folder)". Every path in the contracts and references then reads `<subject folder>/01-intake/…` instead of `<storage>/01-intake/…`, including the script arguments. The stages never write outside their subject folder.

### What parsing reads from the subject

Parsing adds one row to its Inputs table: `<subject folder>/subject.md`, kind Setting (owner content read every run, as the storage folder is). "What to take" in `references/findings.md` changes its first rule from the programming sentence to:

> Take the claims that fall within the subject file's `## What it covers`, leaving out what its `## What to skip` names: about 10, and up to 20 for a long source. Fewer is fine.

The row in `references/cases.md` changes the same way, to "Reading the whole text, nothing in it falls within the subject file's `## What it covers`". The other rules under "What to take" stay, because they hold for any subject.

### Scripts

The scripts keep their behavior and receive the subject folder as their argument:

| Script | Change |
| --- | --- |
| `_tools/viewer/build_viewer.py` | Argument, docstring, usage text and the refusal of a folder inside this repository ("use a storage folder elsewhere") say subject folder. Error message: "No 01-intake folder in <the folder given>. Check the subject folder path, or take in a source first." The module docstring's line about refusing "a storage folder inside a copy of this" repository changes the same way. Only the wording changes; the code that fills in the folder stays. It still writes `viewer.html` into the folder it was given, now the subject folder |
| `stages/01-intake/check/check_index.py` | Argument, docstring (including "Reads <storage>/01-intake/INDEX.md"), the `CannotRun` docstring, the comment "A new storage folder has no sources/ yet", usage text (`<storage folder>` becomes `<subject folder>`) and the same error message, wording only |
| `stages/01-intake/check/check_source.py` | Docstring usage line only: `<storage>/01-intake/failed/<id>` becomes `<subject folder>/01-intake/failed/<id>` |
| `stages/02-parsing/quote-check/check_quotes.py` | None: it takes file paths and names no storage folder |

`stages/01-intake/check/test_check_index.py` asserts the usage and "No 01-intake folder" messages, so it changes with them. `_tools/viewer/test_build_viewer.py` asserts only the "inside a copy of the research-bots repository" part of the refusal, which keeps its wording. The viewer's refusal of a folder inside a copy of this repository walks the given folder's parents, so it covers a subject folder without change.

The two lines setup step 3 adds to a Git storage folder's `.gitignore`, `viewer.html` and `.viewer.html.*.partial`, have no slash, so they already match those files at any depth, and step 3 stays as it is.

### Migrating the owner's storage

This is done once, by the session that implements this plan, after the procedure changes pass their checks. **The owner says yes before anything in storage moves.** Nothing is deleted.

1. Show the owner the moves below and ask for a yes.
2. Write a list of every file under `<storage>/01-intake/` and `<storage>/02-parsing/`, with each file's size and SHA-256, to a scratch folder (`roborepo scratch subjects-migration`).
3. Stop if `<storage>/programming/` already holds `01-intake/` or `02-parsing/`.
4. Create `<storage>/programming/` and rename `01-intake/` and `02-parsing/` into it with `mv`, on the same disk, so no file is copied.
5. List the files again and compare names, sizes and hashes with step 2. Any difference: stop and report; move nothing back without the owner.
6. Write `<storage>/programming/subject.md` from the owner's confirmed text.
7. Build the review page and check the index in their new place: `python3 -I _tools/viewer/build_viewer.py <storage>/programming`, then `python3 -I stages/01-intake/check/check_index.py <storage>/programming`. Both must pass.
8. Tell the owner the old `<storage>/viewer.html` is now out of date and safe to delete, and leave it unless they say to delete it.

| Before | After |
| --- | --- |
| `<storage>/01-intake/` | `<storage>/programming/01-intake/` |
| `<storage>/02-parsing/` | `<storage>/programming/02-parsing/` |
| `<storage>/viewer.html` | Left in place for the owner; a new one is built at `<storage>/programming/viewer.html` |
| (none) | `<storage>/programming/subject.md` |

Findings files keep their `Procedure:` line, which names the commit that wrote them, so a reader can still tell they were made before subjects existed.

## Implementation plan

- [ ] Write the ADR: start it with `scripts/new-adr.sh "Keep each research subject in its own folder in storage"`, record the folder-per-subject decision and the alternatives in the Decision Log, and set it to amend ADR 0009. Add its row to `docs/adr/README.md`, and add the new ADR to the "amended by" list in ADR 0009's Status line and in 0009's index row.
- [ ] Add `setup/subject.example.md` with the four sections, and "Find the subject folder" to `setup/AGENTS.md`.
- [ ] Change `stages/01-intake/AGENTS.md` to start from `<subject folder>`, with the review page at `<subject folder>/viewer.html`, and the index line in `stages/01-intake/references/records.md` from "One per storage folder's intake stage" to one per subject folder's intake stage.
- [ ] Change `stages/02-parsing/AGENTS.md`, `references/findings.md` and `references/cases.md` to start from `<subject folder>`, add `subject.md` to parsing's Inputs, and replace the two programming rules ("What to take" in `findings.md`, the no-claims row in `cases.md`).
- [ ] Change the usage and error text of the three scripts and their tests, as the Scripts table says.
- [ ] Update the root `AGENTS.md` (the storage rule, and an Actions row "Choose or add another subject": not built yet), `GOALS.md` (subjects in What it does; ranking reads the subject's priorities), `docs/development.md` (stage outputs live under `<storage>/<subject>/NN-name/`), the README (open `viewer.html` in the subject folder), and `CHANGELOG.md`.
- [ ] Confirm no domain knowledge is left: search `stages/` for "software", "build", "developer" and "programming", and read each hit.
- [ ] Run the checks under Validation, then migrate the owner's storage as "Migrating the owner's storage" says, with their yes.

## Validation

### Automated

- `python3 -m unittest discover -s _tools/viewer`, `python3 -m unittest discover -s stages/01-intake/check` and `python3 -m unittest discover -s stages/02-parsing/quote-check` pass, including the changed message assertions.
- `uvx ruff@0.17.8 check` passes.
- `grep -rn "<storage>" stages _tools` finds nothing, and `grep -rn "storage folder" stages _tools` finds only the Outputs lines that say content stays in the storage folder, never in this repository: every path and script argument in the stages starts from the subject folder. `<storage>` stays only in `setup/`, the root `AGENTS.md` and `docs/development.md`, where it names the folder that holds subject folders; read those hits and the README's "storage folder" mentions by hand, since a search cannot tell a right use from a stale one.

### Acceptance criteria

- After the migration, `<storage>/programming/` holds `subject.md`, `viewer.html`, `01-intake/` and `02-parsing/`, and the file list with hashes matches the one taken before the move.
- `check_index.py <storage>/programming` exits 0, and the rebuilt `viewer.html` shows both stored sources.
- Asking to take in a new source stores it under `<storage>/programming/01-intake/` without asking about a subject.
- Asking to parse a stored source reads `<storage>/programming/subject.md` and writes under `<storage>/programming/02-parsing/`, and its quote check passes.

## Not tested

- [ ] Parsing a source under the subject-file rule keeps the same kind of claims as before. Steps: after the migration, parse `web-2026-12-15-interpretable-context-methodology` and read its claims against `subject.md`. Expected: claims about building software, none about popularity numbers. Needs a person: whether the claims are the right ones is the owner's judgment.

## Documentation impact

| Doc | Update |
| --- | --- |
| `AGENTS.md` (root map) | Storage rule names subject folders; Actions table row for subjects, not built yet |
| `GOALS.md` | Subjects in "What it does"; ranking weighs the subject's priorities; procedures hold no domain knowledge |
| `setup/AGENTS.md`, `setup/subject.example.md` | Find the subject folder; the subject file template |
| `stages/01-intake/AGENTS.md`, `references/records.md` | Paths and the review page start from the subject folder; the index is one per subject folder |
| `stages/02-parsing/AGENTS.md`, `references/findings.md`, `references/cases.md` | Paths start from the subject folder; `subject.md` input; "What to take" and the no-claims row read the subject file |
| `docs/development.md` | Stage output folders live in a subject folder |
| `docs/adr/` | New ADR amending 0009, and its index row; 0009's Status line and index row name it |
| `CHANGELOG.md` | Changed: content is stored per subject; parsing reads the subject file |
| `README.md` | "Get started" says to open `viewer.html` in the storage folder; it becomes the subject folder |

## Risks

- **A run against the old layout.** Another person's storage, or a stale clone, finds no `programming/` folder; setup creates an empty one and intake starts afresh beside the old content, without error. The ADR and changelog say to move old content by hand. Accepted, per the owner's choice of a one-time move.
- **Dropbox sync during the move.** Renaming folders while Dropbox syncs can briefly show both paths on other devices. The hash comparison in step 5 checks this machine only; the owner checks other devices.
- **Subject file drift.** `subject.md` is not versioned, so an edit later changes what parsing takes without a trace in the findings. Accepted for now; the findings' `Procedure:` line records only the repository's commit.

## Open questions

- **When does the owner's storage move: before or after this plan's pull request merges?** The owner runs intake and parsing from `main`, which reads `<storage>/01-intake/` until this change merges. If the implementing session moves storage before the merge, as "Migrating the owner's storage" now says, a run from `main` in between finds no `01-intake/` and starts an empty one beside `programming/`, without error. Options: (a) move it after the merge, as a `## Post-merge checks` entry that `/plan-close` settles with the owner's yes, together with the acceptance criteria that read `<storage>/programming/`; (b) keep the move in implementation and ask the owner to run nothing from `main` until the merge. Recommended: (a), since it leaves no window in which the procedures and storage disagree. The decision that the move happens once, with the owner's yes, is settled and unchanged.

The owner settled the other material choices on 2026-12-21; see the Decision Log.

## Decision Log

- 2026-12-21, owner: **a folder per subject** (`<storage>/<subject>/01-intake/…`, ICM's Umbrella form). Rejected: one store with a `Subject:` line in each record and index row. That stores a shared source once, but intake's index, both scripts and the review page would all have to learn subjects, and findings would still need a subject in their path. The folder form leaves the scripts' behavior unchanged and keeps each subject's content apart.
- 2026-12-21, owner: **parsing captures every claim on the subject; ranking prioritizes later.** Parsing reads the subject file's scope and skip list, not its priorities. Rejected: favoring claims that touch the owner's priorities, which merges parsing with ranking, loses claims when priorities change, and gives a later check for missed claims no clear rule.
- 2026-12-21, owner: **the default subject is written in `setup/AGENTS.md`.** Rejected: a `subject:` key in `settings.yml`, which starts managing subjects before that is planned.
- 2026-12-21, owner: **a one-time move of the owner's storage**, done by the implementing session with their yes. Rejected: a setup step that detects the old layout on every run, which is more procedure for a case only this owner has today.
- 2026-12-21, owner: **the domain-level idea is called a subject**, because "topic" already names a thing to research in the root `AGENTS.md` and `GOALS.md`. Rejected: keeping "topic" and renaming ranking's topics, or calling it a research area.
- 2026-12-21: the subject folder sits directly under `<storage>` rather than under `<storage>/subjects/`, since nothing but subject folders needs to live at the storage root.
