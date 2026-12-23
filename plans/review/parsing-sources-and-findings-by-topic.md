---
id: e4yfezdp
next_action: Approved; the owner merges pull request 13 on GitHub, then runs /plan-close. Until it merges, run no intake or parsing from main
blocked_by: []
depends_on: [p7w3kd9x]
related: []
reviewed_commit: 776bf3764515f569e36b6aae110a3cac2432ef1e
worktree: research-subjects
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
| Parsing plan | "Turn one stored source into findings someone can check" (`p7w3kd9x`), which added stage 02; completed, and merged in pull request kirinmurphy/research-bots#7 |
| Umbrella | A form in Interpretable Context Methodology (ICM), the folder method ADR 0009 adopted: several pipelines that share only their procedures and keep their own content. Here each subject is one pipeline |

## Context

The owner wants to run research-bots for several research domains in time, starting with programming. Today the procedures and the storage layout assume a single domain.

### Current state

These points hold on `main` at commit `776bf37`, which includes stage 02:

- **Almost everything in the stages is procedure.** Domain knowledge in `stages/01-intake/` and `stages/02-parsing/` sits in two places, both in parsing's references. The first rule under "What to take" in `stages/02-parsing/references/findings.md` reads: "Take the claims that would change how someone builds software: about 10, and up to 20 for a long source." A row in `stages/02-parsing/references/cases.md` ("When a file cannot be used") reads: "Reading the whole text, nothing in it would change how someone builds software". The rest of the "What to take" list (keep a claim's hedges, skip greetings, sponsor segments and calls to subscribe, write a short summary) holds for any domain.
- **The owner's priorities are in no file.** `GOALS.md` says stage 03, ranking, decides what to research next "against the owner's goals", but no repository or storage file holds them. The owner has named self-hosting, cost and setup traps as priorities, and popularity numbers as something to leave out.
- **Storage has one level per stage.** ADR 0009 decided "one subfolder per stage named like the stage (`<storage>/01-intake/`)". The intake contract and the root `AGENTS.md` write paths as `<storage>/01-intake/…`; the parsing contract and its `references/cases.md` and `references/findings.md` also write `<storage>/02-parsing/…`. `docs/development.md` describes stage output as `<storage>/NN-name/`, and `stages/01-intake/references/records.md` calls intake's index "One per storage folder's intake stage".
- **The scripts take one folder and add the stage name.** `_tools/viewer/build_viewer.py <storage folder>` reads `<arg>/01-intake/` and writes `<arg>/viewer.html`. `stages/01-intake/check/check_index.py <storage folder>` reads `<arg>/01-intake/`. Both stop with "No 01-intake folder in …" when it is missing. `check_source.py` and `check_quotes.py` take file and folder paths directly and never build a storage path.
- **Setup has one setting.** `setup/AGENTS.md` reads `storage_folder` and nothing else, and step 3 of "Create the settings" adds `viewer.html` to a Git storage folder's `.gitignore`.
- **CI checks the repository's own rules.** `scripts/check_repo.py` fails a pull request whose change to `stages/`, `setup/` or `_tools/` adds no `CHANGELOG.md` line, that adds a file there without a new decision record, or whose decision-record statuses and links disagree. This plan's changelog line and decision record satisfy it.

### The owner's storage today

Read on 2026-12-22 from the folder the owner's settings name. It is a Dropbox folder, not a Git repository:

```text
<storage>/
  viewer.html
  01-intake/
    INDEX.md                                  2 rows
    sources/web-2026-12-15-interpretable-context-methodology/   source.md, check.md, page.md, page.html
    sources/yt-gEJ26rECifc/                                     source.md, check.md, transcript_gEJ26rECifc.txt
  02-parsing/
    INDEX.md                                  2 rows
    findings/yt-gEJ26rECifc/findings.md       12 claims
    findings/web-2026-12-15-interpretable-context-methodology/findings.md   18 claims
```

The owner has accepted both findings files. The folder also holds `.DS_Store` files, which macOS writes and rewrites on its own. There is no `failed/` folder.

## Goals

- Every stored source and findings file sits in exactly one subject's folder, and its path says which.
- `subject.md` is the one home for what a subject covers and what the owner cares about. Parsing reads its scope and skip list; ranking, once built, reads its priorities.
- The repository's stages and references contain no domain knowledge.
- With one subject, the owner uses intake and parsing as before: no new setting, and no new question once `subject.md` exists.
- The owner's existing sources and findings move into `<storage>/programming/` unchanged, with nothing deleted.

## Non-goals

- Choosing, creating, renaming or listing subjects. A later plan adds that; until then every run uses `programming`.
- Sharing one stored source between subjects. A source wanted by two subjects is taken in twice.
- A review page across subjects. Each subject folder has its own `viewer.html`.
- Detecting the old layout in the procedures. The owner's storage is moved once; others with old storage move it by hand (see Decision Log).
- Rewording "software videos and documentation" in the root `AGENTS.md`, `GOALS.md` and `README.md`. It describes what the project is used for while programming is the only subject; no procedure reads it as a rule.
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
| `stages/01-intake/check/check_index.py` | Argument, docstring (including "Reads <storage>/01-intake/INDEX.md"), the `CannotCheck` docstring, the comment "A new storage folder has no sources/ yet", usage text (`<storage folder>` becomes `<subject folder>`) and the same error message, wording only |
| `stages/01-intake/check/check_source.py` | Docstring usage line only: `<storage>/01-intake/failed/<id>` becomes `<subject folder>/01-intake/failed/<id>` |
| `stages/02-parsing/quote-check/check_quotes.py` | None: it takes file paths and names no storage folder |

`stages/01-intake/check/test_check_index.py` asserts the usage and "No 01-intake folder" messages, so it changes with them. `_tools/viewer/test_build_viewer.py` asserts only the "inside a copy of the research-bots repository" part of the refusal, which keeps its wording. The viewer's refusal of a folder inside a copy of this repository walks the given folder's parents, so it covers a subject folder without change.

The two lines setup step 3 adds to a Git storage folder's `.gitignore`, `viewer.html` and `.viewer.html.*.partial`, have no slash, so they already match those files at any depth, and step 3 stays as it is.

### Migrating the owner's storage

The session that implements this plan does this once, from its worktree, as the last implementation step: the procedure changes are committed, every automated check passes, and the rehearsal below has worked. **The owner says yes before anything in storage moves.** Nothing is deleted.

**From the move until the pull request merges and the owner's checkout is updated, the owner runs no intake or parsing from `main`.** `main` still reads `<storage>/01-intake/`, so a run there would start an empty one beside `programming/`, without an error. Work on stored content in that time runs from this plan's worktree. **The pull request does not merge until the move is done:** after a merge without it, `main` would look in an empty `programming/` and find none of the old content.

**Rehearsal.** Copy `01-intake/` and `02-parsing/` from `<storage>` into a temporary storage folder, `roborepo scratch subjects-migration`. Do steps 2 to 7 there, with the drafted `subject.md` text above, then the trials under Acceptance criteria. The real storage is only read.

The settings file names the real storage, so every rehearsal and trial uses the scratch folder's absolute path as `<storage>` in place of the value from "Read the settings", and says so in any prompt that starts one. Never edit `~/.config/research-bots/settings.yml` for a trial. List the real storage's files with hashes, except `.DS_Store`, before and after the trials; the two lists must match.

**The move:**

1. Show the owner the moves below, the `subject.md` text and the pause on runs from `main`, and ask for a yes.
2. List every file under `<storage>/01-intake/` and `<storage>/02-parsing/` except `.DS_Store`, with its path, size and SHA-256, into the scratch folder.
3. Stop if `<storage>/programming/` already holds `01-intake/`, `02-parsing/` or `subject.md`, and show the owner what is there.
4. Create `<storage>/programming/` and rename `01-intake/` and `02-parsing/` into it with `mv`, on the same disk, so no file is copied.
5. List the files again, relative to `<storage>/programming/`, and compare paths, sizes and hashes with step 2. Any difference: stop and report; move nothing back without the owner.
6. Write `<storage>/programming/subject.md` from the owner's confirmed text.
7. Build the review page and check the index in their new place: `python3 -I _tools/viewer/build_viewer.py <storage>/programming`, then `python3 -I stages/01-intake/check/check_index.py <storage>/programming`. Both must exit 0.
8. Tell the owner the old `<storage>/viewer.html` is now out of date and safe to delete, and leave it unless they say to delete it.

**Going back.** If the pull request is abandoned, ask the owner, then rename `<storage>/programming/01-intake/` and `<storage>/programming/02-parsing/` back to `<storage>/` and compare the files again. Leave `subject.md` where it is. If a run from `main` has already created a new `<storage>/01-intake/` or `<storage>/02-parsing/`, stop and show the owner what each holds; never merge or replace them without their answer.

| Before | After |
| --- | --- |
| `<storage>/01-intake/` | `<storage>/programming/01-intake/` |
| `<storage>/02-parsing/` | `<storage>/programming/02-parsing/` |
| `<storage>/viewer.html` | Left in place for the owner; a new one is built at `<storage>/programming/viewer.html` |
| (none) | `<storage>/programming/subject.md` |

Findings files keep their `Procedure:` line, which names the commit that wrote them, so a reader can still tell they were made before subjects existed.

## Implementation plan

- [x] Write the decision record (ADR): start it with `scripts/new-adr.sh "Keep each research subject in its own folder in storage"`, record the folder-per-subject decision and the alternatives in the Decision Log, and set it to amend ADR 0009. Set its status to Accepted in the record and in the index row the script adds to `docs/adr/README.md`, and add the new ADR to the "amended by" list in ADR 0009's Status line and in 0009's index row. Its Consequences say that storage paths written in ADRs 0012, 0013 and 0016 now start from the subject folder, and that anyone else with old storage moves it by hand.
- [x] Add `setup/subject.example.md` with the four sections, and "Find the subject folder" to `setup/AGENTS.md`.
- [x] Change `stages/01-intake/AGENTS.md` to start from `<subject folder>`, with the review page at `<subject folder>/viewer.html`, and the index line in `stages/01-intake/references/records.md` from "One per storage folder's intake stage" to one per subject folder's intake stage.
- [x] Change `stages/02-parsing/AGENTS.md`, `references/findings.md` and `references/cases.md` to start from `<subject folder>`, add `subject.md` to parsing's Inputs, and replace the two programming rules ("What to take" in `findings.md`, the no-claims row in `cases.md`).
- [x] Change the usage and error text of the three scripts and their tests, as the Scripts table says.
- [x] Update the root `AGENTS.md` (the storage rule, and an Actions row "Choose or add another subject": not built yet), `GOALS.md` (subjects in What it does; ranking reads the subject's priorities), `docs/development.md` (stage outputs live under `<storage>/<subject>/NN-name/`), the README (open `viewer.html` in the subject folder), and `CHANGELOG.md`.
- [x] Confirm no domain knowledge is left: search `stages/` for "software", "build", "developer" and "programming", and read each hit.
- [x] Commit, then run the checks under Automated, since `check_repo.py` compares committed work. Commit any fix before the trials, so they name a real commit.
- [x] Rehearse the move and run the trials in a temporary storage folder, as "Migrating the owner's storage" and Acceptance criteria say. Correct the procedure where a trial shows it is unclear.
- [x] Last: move the owner's storage, with their yes, as "Migrating the owner's storage" says. When the pull request is opened, its description says that it must not merge until the move is done, and that nothing runs from `main` between the move and the merge.

## Validation

### Automated

- `python3 -m unittest discover -s _tools/viewer`, `python3 -m unittest discover -s stages/01-intake/check` and `python3 -m unittest discover -s stages/02-parsing/quote-check` pass, including the changed message assertions.
- `python3 -m unittest discover -s scripts` passes, and so does `python3 scripts/check_repo.py` on the committed work after `git fetch origin`.
- `pipx run ruff==0.17.8 check` passes (or `uvx ruff@0.17.8 check`; `docs/development.md` allows either).
- `grep -rn "<storage>" stages _tools` finds nothing, and `grep -rn "storage folder" stages _tools` finds only the Outputs lines that say content stays in the storage folder, never in this repository: every path and script argument in the stages starts from the subject folder. `<storage>` stays only in `setup/`, the root `AGENTS.md` and `docs/development.md`, where it names the folder that holds subject folders; read those hits and the README's "storage folder" mentions by hand, since a search cannot tell a right use from a stale one.

### Acceptance criteria

In the temporary storage folder, before the owner's storage moves:

- The rehearsed move ends with the same files and hashes, and both scripts in step 7 exit 0.
- Taking in invented pasted text stores it under `programming/01-intake/`, without asking about a subject.
- Parsing that text reads `programming/subject.md`, writes under `programming/02-parsing/`, and passes its quote check. A popularity number planted in the text is not among the claims.
- With `subject.md` missing, the run shows the template and asks the owner before writing it. The implementing agent may answer for the owner here, since the content is invented.
- Naming another subject stops the run, saying that choosing a subject is not built yet.

In the owner's storage, after the move:

- `<storage>/programming/` holds `subject.md`, `viewer.html`, `01-intake/` and `02-parsing/`, and the file list with hashes matches the one taken before the move.
- `check_index.py <storage>/programming` exits 0, and the rebuilt `viewer.html` shows both stored sources.
- `<storage>/01-intake/` and `<storage>/02-parsing/` no longer exist.

## Not tested

- [x] Parsing under the subject-file rule still picks the claims the owner wants. Steps: in the temporary storage folder, parse `web-2026-12-15-interpretable-context-methodology` again and give the owner its claims beside the 18 they accepted. Expected: claims about building software, none about popularity numbers, and no accepted claim missing that the owner would want back. The agent's part is done. A first trial at 70521ab took no recommendation, and the owner asked on 2026-12-22 to keep advice too. Two blind trials at 7509165, with the advice rule, each took 20 claims, 4 of them recommendations, all quotes passing and no popularity number. Against the 18 accepted: 3, 9 and 18 are back in both; 6, 8 and 12 are missing from both, 16 is only an open question in both, and 14 only in one; 4 and 17 are partial in both. Needs a person: whether the claims are the right ones is the owner's judgment. — Confirmed by the user 2026-12-23: "Claims are fine"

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

- **A run from `main` between the move and the merge.** It starts an empty `<storage>/01-intake/` beside `programming/`, without an error. The move is the last step, so the gap is only the review; the owner is told to pause when asked for the yes, and the pull request says so. Accepted by the owner on 2026-12-22.
- **A run against the old layout.** Another person's storage, or a stale clone, finds no `programming/` folder; setup creates an empty one and intake starts afresh beside the old content, without error. The ADR and changelog say to move old content by hand. Accepted, per the owner's choice of a one-time move.
- **Dropbox sync during the move.** Renaming folders while Dropbox syncs can briefly show both paths on other devices. The hash comparison in step 5 checks this machine only; the owner checks other devices.
- **Subject file drift.** `subject.md` is not versioned, so an edit later changes what parsing takes without a trace in the findings. Accepted for now; the findings' `Procedure:` line records only the repository's commit.

## Related plans

| Plan | Relationship |
| --- | --- |
| "Turn one stored source into findings someone can check" (`p7w3kd9x`) | Landed dependency: completed 2026-12-22, merged at `776bf37`. This plan replaces two of its rules, the storage path and "claims that would change how someone builds software" |
| "Check findings for claims that were missed" (`2ipfjk5n`) | Waits for this plan. It was written before "topic" became "subject", so its `topic.md`, topic file and topic folder mean this plan's `subject.md`, subject file and subject folder. Its own promotion renames them; this plan does not edit it |
| A Findings tab in the review page (not written yet) | Waits for this plan, so that it reads the new storage layout |

The unmerged branch `docs/workflow-diagram` also edits `CHANGELOG.md`, `README.md` and `docs/development.md`. It changes no behavior this plan relies on; whichever lands second may have small text conflicts there.

## Open questions

None.

## Decision Log

- 2026-12-21, owner: **a folder per subject** (`<storage>/<subject>/01-intake/…`, ICM's Umbrella form). Rejected: one store with a `Subject:` line in each record and index row. That stores a shared source once, but intake's index, both scripts and the review page would all have to learn subjects, and findings would still need a subject in their path. The folder form leaves the scripts' behavior unchanged and keeps each subject's content apart.
- 2026-12-21, owner: **parsing captures every claim on the subject; ranking prioritizes later.** Parsing reads the subject file's scope and skip list, not its priorities. Rejected: favoring claims that touch the owner's priorities, which merges parsing with ranking, loses claims when priorities change, and gives a later check for missed claims no clear rule.
- 2026-12-21, owner: **the default subject is written in `setup/AGENTS.md`.** Rejected: a `subject:` key in `settings.yml`, which starts managing subjects before that is planned.
- 2026-12-21, owner: **a one-time move of the owner's storage**, done by the implementing session with their yes. Rejected: a setup step that detects the old layout on every run, which is more procedure for a case only this owner has today.
- 2026-12-21, owner: **the domain-level idea is called a subject**, because "topic" already names a thing to research in the root `AGENTS.md` and `GOALS.md`. Rejected: keeping "topic" and renaming ranking's topics, or calling it a research area.
- 2026-12-21: the subject folder sits directly under `<storage>` rather than under `<storage>/subjects/`, since nothing but subject folders needs to live at the storage root.
- 2026-12-22, owner: **the storage move happens before this plan's pull request merges**, done by the implementing session. Rejected: moving it after the merge during `/plan-close`, which was recommended because the procedures on `main` and the storage would then change together. The cost is a pause: nothing runs from `main` between the move and the merge.
- 2026-12-22: the move is rehearsed on a temporary copy, and trial intake and parsing runs use that copy, so no test content reaches the owner's storage and the findings the owner accepted keep their index rows.
- 2026-12-22: `.DS_Store` files are left out of the before-and-after comparison, because macOS can rewrite them at any time and a changed one would stop a sound move.
- 2026-12-22, during implementation: **setup checks the subject before it looks for the storage folder**, the reverse of the order in "How a run finds its subject folder". A trial showed that an owner with no settings who names another subject would otherwise be taken through settings first. A refused subject also leaves out the stage's closing line, because no subject folder was found to list.
- 2026-12-22, during implementation: setup may suggest wording for `subject.md` from what the owner has said, writes only what they agree to, and drops the template's guidance. Alternatives were showing blank sections only, or letting the agent fill them in; the first leaves the owner more work, the second answers for them.
- 2026-12-22, owner, in review: **parsing keeps a source's advice as well as its facts.** The first trial kept the facts and dropped the advice. A description of the source's own method is not advice unless the source recommends it, because a trial without that limit reworded descriptions as recommendations.
- 2026-12-22, owner: **yes to moving the stored content now**, with the drafted `subject.md` text unchanged.

## Completion

Closed on 2026-12-23. Stored sources, findings and the review page now live in one folder per research subject, `<storage>/programming/` for now. That folder's `subject.md` says what parsing takes and skips, so the stages hold no rule that fits only programming. The owner's stored content was moved into `programming/` before the merge. Pull request 13 merged the work into main unchanged from the approved commit.

## Verification

- Approved commit: 7509165df62306a9e8dc74f4f3593b208b329990, which is also the branch tip, so no work landed after approval
- Absorbing commit: dd35f0988a065c52f05a59f351bfdd80925fba13
- CI: the Tests workflow passed for the absorbing commit dd35f09
- Focused tests on main at dd35f09, run on 2026-12-23: `python3 -m unittest discover -s _tools/viewer` → 23 passed; `-s stages/01-intake/check` → 61 passed; `-s stages/02-parsing/quote-check` → 31 passed; `-s scripts` → 77 passed
- Wording searches at dd35f09: no `<storage>` in `stages/` or `_tools/`; "storage folder" there only in the two Outputs lines; no programming-only rule left in the Markdown under `stages/`
- Implementation review of `776bf37..dd35f09` against the acceptance criteria: no findings
- Docs of record checked against main at dd35f09: every doc named under Documentation impact
- Owner's storage, read only, on 2026-12-23: `programming/` holds `subject.md`, `viewer.html`, `01-intake/` and `02-parsing/`; the two old folders are gone; `check_index.py` exits 0; the review page names both sources
- Plan validator: no findings
- Not verified here: the trials in temporary storage and the file-by-file hash comparison of the move were not rerun at close; their evidence is under Review

## Review

### Findings

- [x] The script for the storage move could overwrite its own before-list on a rerun — rewritten; it checks everything, the lists included, before it writes, and a rerun on a copy kept the list
- [x] The file listing passed over a file it could not read — an unreadable file now stops the move before anything changes, tried on a copy
- [x] The move could stop halfway when one of the two folders was missing — both are now required first, tried on a copy
- [x] Parsing kept no recommendation from the re-parsed source — fixed in review (d7339f6)
- [x] The advice rule let descriptions of a method be reworded as advice — fixed in review (7509165)
- [x] The changelog's setup clause was cut off from the file it names — fixed in review (5ed7346)

### Verification

- Unit tests pass: `_tools/viewer` 23, `stages/01-intake/check` 61, `stages/02-parsing/quote-check` 31, `scripts` 77; `python3 scripts/check_repo.py` and `pipx run ruff==0.17.8 check` pass (2026-12-22, c9369c7; Ruff at 70521ab, no Python changed since)
- Trials in temporary storage, each run by a fresh agent: pasted text was stored under `programming/` with no question about a subject; parsing took 7 claims, 7 of 7 quotes found once, and left out the planted star and download counts; a missing `subject.md` led to the template and a question before anything was written; naming another subject stopped intake and parsing with nothing written. The last two were run again after setup's wording changed (c9369c7)
- The owner's storage was only read: its file list with hashes is the same before and after the trials
- Validation pass 1 at c9369c7 (fresh-context subagent): no finding in the change itself, three in the move script, all fixed
- Validation: clean on pass 2 at c9369c7, the move script included (fresh-context subagent)
- Owner's storage moved 2026-12-22 with their yes: 11 files with the same paths, sizes and hashes as before; `programming/` holds `subject.md`, `viewer.html`, `01-intake/` and `02-parsing/`; the old `01-intake/` and `02-parsing/` are gone; `check_index.py` exits 0 and the new review page holds both sources. The old `viewer.html` was left in place
- Review validation at b1bcddc (fresh-context subagent, whole change): clean, with one optional note about private review pages that does not affect the owner, whose old and new pages are both 0644
- CI passed at b1bcddc on Python 3.9 and 3.13 and Ruff; the four unit test suites and `python3 scripts/check_repo.py` also pass locally there (2026-12-22)
- Owner's storage read again on 2026-12-22: the 11 files match the list taken before the move, and `check_index.py` exits 0
- The trial findings pass their quote check at b1bcddc: 25 of 25 quotes found once
- Review validation of the three fixes at 7509165 (fresh-context subagent): clean
- CI passed at 7509165; the quote-check tests and `python3 scripts/check_repo.py` also pass locally there (2026-12-22)
- Owner approved on 2026-12-23 in the review session, when asked about commit 7509165 with the top-level viewer to follow in its own plan: "Approve"

### Result

- Status: complete
- Reviewed implementation commit: 7509165df62306a9e8dc74f4f3593b208b329990
- Base commit: 776bf3764515f569e36b6aae110a3cac2432ef1e

### Approval
- Decision: approved
- Reviewed implementation commit: 7509165df62306a9e8dc74f4f3593b208b329990
- Confirmed by: human
