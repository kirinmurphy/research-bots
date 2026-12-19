---
id: 49b211vz
next_action: Wait for the intake check plan's pull request to merge, because it changes the files this plan moves; then run /plan-promote on this plan to prepare it for development
blocked_by: []
depends_on: [m4t8zq2v]
related: [p7w3kd9x, ruqf4113]
reviewed_commit: e70e1b19107da37b2e01c17baf7beafe5c3dbec6
worktree:
---

# Every stage can build the review page without depending on intake's folder

## Summary

One script builds `viewer.html`, the page where the owner reads stored sources. It lives in the intake stage's folder, but the parsing stage will soon add its findings to the same page. This plan moves the script to a shared folder, `_tools/viewer/`, and writes down when a script belongs there. It also separates out a check that is only intake's business. The page itself does not change.

## Terms

| Term | Meaning here |
| --- | --- |
| ICM | [Interpretable Context Methodology](https://github.com/RinDig/icm-architect/blob/main/references/core.md), the folder method this repository follows, with the differences recorded in ADR 0009 |
| ADR | Architecture Decision Record: one numbered file in `docs/adr/` per significant decision |
| Storage folder, `<storage>` | The owner's content folder outside this repository |
| Review page | `<storage>/viewer.html`, one offline page showing every stored source |
| Page builder | `build_viewer.py` with its `template.html`, which writes the review page |
| Index | `<storage>/01-intake/INDEX.md`, one row per source that is ready to use |
| Intake check plan | The open plan "Check each source as it is stored, so the owner reviews only failures" (`m4t8zq2v`) |
| Parsing plan | The open plan "Turn one stored source into findings someone can check" (`p7w3kd9x`) |

## Context

The page builder was written when intake was the only stage, so its folder was the natural home. The parsing plan's second step adds a Findings tab to the same script and template, and has parsing rebuild the page. From then on, a change made for parsing would be a change inside intake's folder.

ICM puts scripts that serve the whole workspace in `_tools/`. It also tells a stage not to load another stage's references.

### Current state

This describes commit `e70e1b1`, the intake check plan's branch, which must merge first.

| Piece | What it does | Who needs it |
| --- | --- | --- |
| `stages/01-intake/viewer/build_viewer.py` and `template.html` | Build the review page at the top of the storage folder | Intake now, parsing later |
| `compare_index` and `load_index`, inside `build_viewer.py` | Print each difference between the index and `sources/` | Intake only: step 8 of its procedure says what to do about each one |
| `stages/01-intake/check/check_source.py` | Decides whether a new copy may be filed | Intake only |

`docs/development.md` says a stage's script lives in that stage's folder and `scripts/` is for maintaining the repository. Neither fits a script that several stages run.

## Goals

- A second stage can build or extend the review page without touching intake's folder.
- Building the page prints nothing about the index.
- Intake still reports every index difference it reports today.
- A contributor can tell from `docs/development.md` where a new script goes.

## Non-goals

- Changing how the review page looks or behaves.
- Adding the Findings tab, or any other support for findings.
- Moving the source check, which only intake uses.
- Creating `_shared/` or any other ICM folder that nothing needs yet.

## Proposed design

### Files

```text
_tools/
  viewer/
    build_viewer.py            moved; no longer reads the index
    template.html              moved, unchanged
    test_build_viewer.py       moved, without the index tests
stages/01-intake/check/
  check_source.py              unchanged
  check_index.py               new: the comparison taken out of build_viewer.py
  test_check_index.py          new: the index tests, moved with it
```

```mermaid
flowchart LR
    I[Intake's procedure] -->|runs| B[_tools/viewer/build_viewer.py]
    I -->|runs| X[stages/01-intake/check/check_index.py]
    P[Parsing's procedure, later] -.->|will run| B
    B -->|writes| V["&lt;storage&gt;/viewer.html"]
    X -->|compares| N[INDEX.md with sources/]
```

### Where a script goes

This rule replaces the first sentence of the script rule in `docs/development.md`:

| The script serves | It lives in |
| --- | --- |
| One stage | That stage's folder |
| Several stages | `_tools/<name>/` |
| Upkeep of this repository | `scripts/` |

Tests sit beside the script in every case. A script starts in its stage, and moves to `_tools/` when a second stage is planned to use it.

### The page builder

`build_viewer.py` loses `compare_index`, `load_index`, the `Counter` import they use, and the lines in `main` that print differences. Its usage text names the new path. Three things stay:

- **The refusal to write inside this repository.** It looks for `stages/01-intake/AGENTS.md` above the storage folder, not above the script, so the move does not affect it.
- **The handling of characters the terminal cannot show.** The builder still prints the storage path, which may contain them.
- **What it knows about intake's files.** It still reads `source.md` and `check.md`, whose shapes intake's `references/records.md` defines. Showing a stage's output means knowing its format.

### The index check

```bash
python3 -I stages/01-intake/check/check_index.py <storage>
```

It makes the same comparison and prints the same lines, such as `INDEX.md: web-1 has no row`. It reads only, uses only the standard library, and never goes online. Exit codes follow `check_source.py`:

| Situation | Prints | Exit code |
| --- | --- | --- |
| The index matches | `INDEX.md matches sources/` | 0 |
| One or more differences | One line for each | 1 |
| Wrong arguments, or no `01-intake` folder in `<storage>` | What to correct | 2 |

The check reads each record's title, kind and date with its own few lines. Intake's scripts run with `python3 -I`, which stops a script importing a file beside it, so sharing that code would need a package for very little.

### Intake's procedure

Step 8 runs both commands: first the page builder, then the index check. Its instructions for each kind of difference stay as they are. The sections that send the agent back to step 8 then need no change. An index check that cannot run is reported, and the copy is still stored.

### The root map

`AGENTS.md` at the root gains one sentence under "What this is": scripts that several stages use are in `_tools/`, and a stage's contract says when to run one. The table of folders that no action reads does not list `_tools/`, because stages do run it.

## Implementation plan

- [ ] Confirm the intake check plan has merged, and that the Current state table still matches main
- [ ] Save the page the current builder makes from an invented temporary storage folder, to compare with later
- [ ] Move the index tests to `stages/01-intake/check/test_check_index.py` and add one for each row of the exit code table; see them fail
- [ ] Write `check_index.py` from the code in `build_viewer.py`, until those tests pass
- [ ] Move `stages/01-intake/viewer/` to `_tools/viewer/` with `git mv`, take the index code out, and update the usage text and the test file's run command
- [ ] Change the test for unshowable characters in `test_build_viewer.py` to use a storage folder whose name has them
- [ ] Update intake's step 8 and the docs listed under Documentation impact
- [ ] Search the repository for `01-intake/viewer`; only ADR 0012 may still name it
- [ ] Write the ADR with `scripts/new-adr.sh`, as described under Documentation impact
- [ ] Change the viewer's test path in `.github/workflows/test.yml`, in a commit of its own that the owner pushes: the GitHub bot token cannot push workflow changes. CI fails on the missing folder until then
- [ ] After the owner's push, push the `CHANGELOG.md` line as the last commit: main wants approval from someone other than the last person to push

## Validation

### Automated

These pass on Python 3.9 and 3.13 in CI. The second already picks up the new index tests, so only the first path changes in the workflow:

```bash
python3 -m unittest discover -s _tools/viewer
python3 -m unittest discover -s stages/01-intake/check
```

The move was tried on `e70e1b1` in a throwaway copy: all 17 page builder tests passed from `_tools/viewer/` with no edits.

### Acceptance criteria

- From the same temporary storage folder, the old and new builders write identical `viewer.html` files.
- With one index difference of each kind, `check_index.py` prints exactly the `INDEX.md:` lines the old builder printed, and the new builder prints none.
- A fresh agent given only this repository and a temporary storage folder takes in pasted text, builds the page, and corrects a missing index row by following intake's procedure.
- The tests in `stages/01-intake/check/` and `_tools/viewer/` pass in both required CI jobs.
- No trial reads or writes the owner's real storage folder.

## Documentation impact

| Document | Update |
| --- | --- |
| `AGENTS.md` | The sentence about `_tools/` |
| `stages/01-intake/AGENTS.md` | Step 8: the new builder path and the index check |
| `docs/development.md` | The rule for where a script goes, the viewer's test command, and `_tools/` in the list of what makes up the product |
| `docs/adr/` | One new record: scripts that several stages use live in `_tools/`. It amends 0009, which lists the top-level folders, and 0012, which names the builder's path. Update the status of both, and the index. Their text stays as written |
| `CHANGELOG.md` | One line under Changed: the page builder's new path, and the separate index check |

`README.md`, `GOALS.md` and `setup/AGENTS.md` do not change: they mention the page, not the script.

## Effects on other open plans

This plan edits none of them. Each needs a small update once this lands:

| Plan | What to change |
| --- | --- |
| Parsing plan (`p7w3kd9x`) | Its Current state names the old path, and its Terms call the builder intake's script. Its second step should name `_tools/viewer/` |
| "Every pull request is checked for stage structure, a changelog line and sound decision records" (`ruqf4113`) | Its changelog and ADR rules watch `stages/` and `setup/`, and should also watch `_tools/` |

## Risks

| Risk | Response |
| --- | --- |
| The parsing plan is built first and edits the builder at its old path | Its first pull request leaves the viewer alone; only its second step changes it. Land this plan before that step |
| The Findings tab is dropped, leaving a shared folder with one user | The page already covers the whole storage folder, so the location still makes sense |
| An agent runs the builder and skips the index check | Both commands are in the same step, and the fresh-agent trial covers it |

## Open questions

None.

## Decision Log

Settled with the owner on 2026-12-19:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| When to move | Its own small change, after the intake check plan merges and before the Findings tab | As the first step of the Findings tab, which saves a pull request but mixes the move with new work |
| Index comparison | A separate script in intake's `check/` folder | Kept in the builder: less code, but parsing would print intake's index differences with no instructions for them |

Chosen while writing, for the owner to change if they disagree:

| Default | Why |
| --- | --- |
| `_tools/viewer/` rather than a top-level `viewer/` | ICM's own name for workspace scripts, and a place for the next shared script |
| `check_index.py` exits 1 on a difference | It matches the source check beside it. The builder exits 0 today because its main job is the page |
