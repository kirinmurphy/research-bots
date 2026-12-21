---
id: 49b211vz
next_action: Approved at d687a5c; the owner merges pull request 8, then runs /plan-close
blocked_by: []
depends_on: [m4t8zq2v]
related: [p7w3kd9x, ruqf4113]
reviewed_commit: cd46227bf253b7362e3931f302b2975bbd1235e5
worktree: fervent-faraday-ee00c4
case_study: skip
---

# Every stage can build the review page without depending on intake's folder

## Summary

One script builds `viewer.html`, the page where the owner reads stored sources. It lives in the intake stage's folder, but the parsing stage, now being built, will later add its findings to the same page. This plan moves the script to a shared folder, `_tools/viewer/`, and writes down when a script belongs there. It also separates out a check that is only intake's business: comparing the index with the stored sources. The page itself does not change.

## Terms

| Term | Meaning here |
| --- | --- |
| ICM | [Interpretable Context Methodology](https://github.com/RinDig/icm-architect/blob/main/references/core.md), the folder method this repository follows, with the differences recorded in ADR 0009 |
| ADR | Architecture Decision Record: one numbered file in `docs/adr/` per significant decision |
| Storage folder, `<storage>` | The owner's content folder outside this repository |
| Review page | `<storage>/viewer.html`, one offline page showing every stored source |
| Page builder | `build_viewer.py` with its `template.html`, which writes the review page |
| Index | `<storage>/01-intake/INDEX.md`, one row per source that is ready to use |
| Index difference | A line the builder prints today, such as `INDEX.md: web-1 has no row`, when the index and `sources/` disagree |
| Intake check plan | The completed plan "Check each source as it is stored, so the owner reviews only failures" (`m4t8zq2v`), merged in pull request 5 |
| Parsing plan | The active plan "Turn one stored source into findings someone can check" (`p7w3kd9x`), being built in pull request 7 |
| Findings tab plan | The plan, not yet written, that adds findings to the review page. The parsing plan's last task writes it once the owner has reviewed real findings |
| Repository checks plan | The backlog plan "Every pull request is checked for stage structure, a changelog line and sound decision records" (`ruqf4113`) |

## Context

The page builder was written when intake was the only stage, so its folder was the natural home. The parsing plan settles that a Findings tab goes into the same script and template, and that parsing rebuilds the page as its last step. It leaves that work to the Findings tab plan. From then on, a change made for parsing would be a change inside intake's folder.

Pull request 7, which builds the parsing stage, does not touch `stages/01-intake/viewer/`, and its stage contract does not run the builder. So nothing has to wait for this plan except the Findings tab.

ICM puts scripts that serve the whole workspace in `_tools/`. It also tells a stage not to load another stage's references.

### Current state

This describes main at `cd46227`, after the intake check plan (pull request 5) and the Ruff and script fixes (pull request 6) merged, and was checked again on 2026-12-20. No `_tools/` folder exists yet. Pull request 7 is open and changes two of the files this plan edits; see Effects on other open work.

| Piece | What it does | Who needs it |
| --- | --- | --- |
| `stages/01-intake/viewer/build_viewer.py` and `template.html` | Build the review page at the top of the storage folder. The page is written to a private temporary file and renamed, keeping the earlier page's permissions. A file the builder cannot read is named on the page and in its output, and the rest is still built | Intake now, parsing later |
| The index read in `main` | Reads `INDEX.md`. If it cannot be read, the page names it at the top (the `PROBLEMS` list in the template) and the output prints `Could not read <path>: <reason>` | The page, for every stage that builds it |
| `compare_index` and `load_index`, inside `build_viewer.py` | Print each index difference. A source whose record cannot be read is not compared, and an unreadable index is not compared at all | Intake only: step 8 of its procedure says what to do about a missing row, a wrong row, and a row with no folder. It does not mention a source with two rows, which the script also reports |
| `stages/01-intake/check/check_source.py` | Decides whether a new copy may be filed | Intake only |

`docs/development.md` says a stage's script lives in that stage's folder and `scripts/` is for maintaining the repository. Neither fits a script that several stages run. CI (`.github/workflows/test.yml`) runs each test folder by path on Python 3.9 and 3.13, and runs Ruff over every Python file outside `archive/`.

## Goals

- A second stage can build or extend the review page without touching intake's folder.
- Building the page prints no index differences. It still names an index it cannot read, as it names any unreadable file.
- Intake still reports every index difference it reports today.
- A contributor can tell from `docs/development.md` where a new script goes.

## Non-goals

- Changing how the review page looks or behaves, including the note at its top that names an unreadable index.
- Adding the Findings tab, or any other support for findings.
- Moving the source check, which only intake uses.
- Creating `_shared/` or any other ICM folder that nothing needs yet.

## Proposed design

### Files

```text
_tools/
  viewer/
    build_viewer.py            moved; no longer compares the index
    template.html              moved, unchanged
    test_build_viewer.py       moved, without the index comparison tests
stages/01-intake/check/
  check_source.py              unchanged
  check_index.py               new: the comparison taken out of build_viewer.py
  test_check_index.py          new: the comparison tests, moved with it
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

Tests sit beside the script in every case. A script starts in its stage, and moves to `_tools/` when a second stage needs it.

### The page builder

`build_viewer.py` loses `compare_index`, `load_index`, the `Counter` import they use, and the loop in `main` that prints differences. Where `main` read the index with `load_index`, it reads the file with `read_if_stored` and discards the text, only so that an unreadable index is still named on the page and in the output. Its usage text names the new path, and says the script reads `INDEX.md` only to check that it can be read. These stay:

- **The refusal to write inside this repository.** It looks for `stages/01-intake/AGENTS.md` above the storage folder, not above the script, so the move does not affect it.
- **The handling of characters the terminal cannot show.** The builder still prints the storage path and file paths, which may contain them.
- **The safe write.** The temporary file, its permissions and the rename are unchanged.
- **What it knows about intake's files.** It still reads `source.md` and `check.md`, whose shapes intake's `references/records.md` defines. Showing a stage's output means knowing its format.

### The index check

```bash
python3 -I stages/01-intake/check/check_index.py <storage>
```

It makes the same comparison and prints the same lines, such as `INDEX.md: web-1 has no row`. It reads only, uses only the standard library, and never goes online. Like the builder, it must still work when a title has characters the terminal cannot show, so both scripts keep that handling.

Exit codes have the same meaning as in `check_source.py`:

| Situation | Prints | Exit code |
| --- | --- | --- |
| The index matches | `INDEX.md matches sources/` | 0 |
| One or more differences | One line for each | 1 |
| A source's record cannot be read | `Could not read <path>: <reason>`, and that source is not compared, as today. Other sources are still compared | 1 |
| The check could not run: wrong arguments, no `01-intake` folder in `<storage>`, or any unexpected error, such as an unreadable index, an unreadable `sources/` folder, or a path that cannot be resolved | What went wrong, on the error stream | 2 |

An unreadable record exits 1, not 0, because the check could not confirm that its row matches.

Python itself exits 1 when a script crashes, which would read as "differences found". Everything after the argument check, including resolving the path, therefore sits inside the code that turns an unexpected error into 2.

The check reads each record's title, kind and date with its own few lines. Intake's scripts run with `python3 -I`, which stops a script importing a file beside it, so sharing that code would need a package for very little.

### Intake's procedure

Step 8 runs both commands: first the page builder, then the index check. Its new wording covers:

| Result | What the agent does |
| --- | --- |
| The page builder fails | Report the error; the copy is still stored. Unchanged |
| Either script prints `Could not read` lines | Give them to the owner, since the page shows those copies without that file. Unchanged |
| The index check exits 1 | Act on each line. The instructions for a missing row, a wrong row and a row with no folder stay as they are |
| A source has two rows | New. With a folder in `sources/`: keep one row, correct it if it differs from the record, and remove the others. With no folder: change nothing until the owner answers |
| The index check exits 2 | Report the message and carry on; the copy is still stored |

Sections that send the agent back to step 8 by number need no change. The "Delete it" row under "When a copy fails" only says to build the page again, so it will no longer check the index. That is fine: deleting a copy from `failed/` cannot change the index.

A record's `Procedure` line notes uncommitted changes under `stages/01-intake` (see `references/records.md`). Uncommitted edits to the page builder will stop counting, which is right, because the builder does not shape what is stored. The index check stays under `stages/01-intake`, so edits to it still count.

### The root map

`AGENTS.md` at the root gains one sentence under "What this is": scripts that several stages use are in `_tools/`, and a stage's contract says when to run one. The table of folders that no action reads does not list `_tools/`, because stages do run it.

## Implementation plan

- [x] Confirm the Current state table still matches main. If pull request 7 has merged, its quote check command and ADR 0014 are on main: keep the command in the new script rule, and number the new ADR after 0014
- [x] Save the page the current builder makes from an invented temporary storage folder, to compare with later
- [x] Move the index comparison tests listed under Validation to `stages/01-intake/check/test_check_index.py`, and change them to expect the new exit codes. Add tests for an unreadable record and for the exit code 2 cases. See them fail
- [x] Write `check_index.py` from the code in `build_viewer.py`, until those tests pass
- [x] Move `stages/01-intake/viewer/` to `_tools/viewer/` with `git mv`, take the comparison code out, and update the usage text and the test file's run command
- [x] Add a test to `test_build_viewer.py` for a storage folder whose name the terminal cannot show, since the test that covered this moves to the index check
- [x] Run Ruff on the new and moved files
- [x] Update intake's step 8 and the docs listed under Documentation impact
- [x] Write the ADR with `scripts/new-adr.sh`, as described under Documentation impact
- [x] Change the viewer's test path in `.github/workflows/test.yml`, in a commit of its own that the owner pushes: the GitHub bot token cannot push workflow changes. CI fails on the missing folder until then
- [x] Search the repository for `01-intake/viewer`. Only ADR 0012, and the new ADR and changelog line where they describe the move, may still name it
- [x] After the owner's push, push the `CHANGELOG.md` line as the last commit: main wants approval from someone other than the last person to push

## Validation

### Automated

These pass on Python 3.9 and 3.13 in CI. The second already picks up the new index tests, so only the first path changes in the workflow:

```bash
python3 -m unittest discover -s _tools/viewer
python3 -m unittest discover -s stages/01-intake/check
```

Ruff passes with the version and rules CI uses, which already cover `_tools/` and the `test_*.py` exemption:

```bash
uvx ruff@0.17.8 check
```

These tests move out of `test_build_viewer.py`:

- `test_reports_nothing_when_the_index_matches`
- `test_reports_each_difference_between_the_index_and_the_sources`
- `test_reports_a_difference_the_terminal_cannot_show`
- `test_reports_a_source_with_two_rows`
- `test_reports_every_source_when_there_is_no_index`
- `test_does_not_compare_the_index_with_a_record_it_cannot_read`, changed to expect the `Could not read` line and exit code 1

`test_builds_the_page_without_comparing_an_index_it_cannot_read` splits. Its page half stays in `test_build_viewer.py`, renamed for what it checks: the page and the output still name an index that cannot be read, and the output has no `INDEX.md:` lines. Its comparison half moves, as the exit code 2 test for an unreadable index.

The exit code 2 tests cover no argument, more than one argument, a missing `01-intake` folder, an index that cannot be read, and a path starting with an unknown `~user`. Tests that make a file unreadable skip themselves when the user can read every file, as the builder's do.

The move was tried on `cd46227` in a throwaway copy: all 26 page builder tests passed from `_tools/viewer/` with no edits.

### Acceptance criteria

- From the same temporary storage folder, the old and new builders write identical `viewer.html` files, including one where `INDEX.md` cannot be read. The one exception is the unused `recordRead` field, which the owner chose to remove (see the Decision Log).
- With one index difference of each kind, `check_index.py` prints exactly the `INDEX.md:` lines the old builder printed, and the new builder prints none.
- A fresh agent gets only this repository and a temporary storage folder. The folder already holds one source in `sources/` with a passing `check.md` and no index row. The agent takes in pasted text by following intake's procedure, and ends with a built page and a row for both sources.
- The tests in `stages/01-intake/check/` and `_tools/viewer/`, and the Ruff job, pass in CI.
- No trial reads or writes the owner's real storage folder.

## Documentation impact

| Document | Update |
| --- | --- |
| `AGENTS.md` | The sentence about `_tools/` |
| `stages/01-intake/AGENTS.md` | Step 8, as described under Intake's procedure |
| `docs/development.md` | The rule for where a script goes, and the viewer's test command. Reword the sentence that says the product is Markdown, so it also covers the scripts in `_tools/` |
| `docs/adr/` | One new record: scripts that several stages use live in `_tools/`, and the index check is its own script because only intake can act on what it finds. It amends 0009, which lists the top-level folders, and 0012, which names the builder's path, with an `Amends:` line like 0013's. Add the new record to the `amended by` list in both status lines and their rows in `docs/adr/README.md`. Their text stays as written |
| `CHANGELOG.md` | One line under Changed: the page builder's new path, and the separate index check. Correct the existing unreleased line that says building the page reports index differences. The line saying the page and output name an unreadable `INDEX.md` stays true |

`README.md` and `setup/AGENTS.md` mention the page but not the script, and `GOALS.md` mentions neither, so none of them changes. `setup/AGENTS.md` names the builder's temporary file, `.viewer.html.*.partial`, which the move keeps.

## Effects on other open work

This plan edits no other plan. Each needs a small update once this lands:

| Plan | What to change |
| --- | --- |
| Parsing plan | Its Terms say intake's script builds the review page, its Context names `stages/01-intake/viewer/build_viewer.py`, and its second-step section says the Findings tab goes in "the existing viewer script". All three should name `_tools/viewer/` |
| Findings tab plan | Not written yet. It should start from `_tools/viewer/`, and run the builder from parsing's contract without the index check |
| Repository checks plan | Its changelog rule watches `stages/`, `setup/` and the root map, and its ADR rule watches files added, deleted or renamed in `stages/`, `setup/` and `scripts/`. Both should also watch `_tools/`. Its path rule already reads backticked paths in the root map and each stage's `AGENTS.md`, so the new `_tools/viewer/` paths there must exist, which this plan's search step checks |

Pull request 7 overlaps with this plan in four files, none of them the builder:

| File | Pull request 7 | When the second of the two merges |
| --- | --- | --- |
| `docs/development.md` | Adds the quote check's test command to the sentence this plan rewrites | Keep the quote check's command in the new script rule; the quote check serves one stage, so it stays in its stage folder |
| `docs/adr/README.md` and a new ADR | Adds ADR 0014 | `scripts/new-adr.sh` numbers this plan's record from what main holds when it is written. If both claim 0014, the second renumbers its record and row |
| `.github/workflows/test.yml` | Its plan adds the quote check's test line to the same job | Keep both lines |
| `AGENTS.md` | Changes the Rules and Actions sections | No overlap: this plan adds a sentence under "What this is" |

## Risks

| Risk | Response |
| --- | --- |
| The Findings tab plan is written and built against the builder's old path | Pull request 7 leaves the viewer alone, and the Findings tab plan waits for the owner to review real findings. Land this plan before that plan starts; the parsing plan's update above names the new path |
| The Findings tab is dropped, leaving a shared folder with one user | The page already covers the whole storage folder, so the location still makes sense |
| An agent runs the builder and skips the index check | Both commands are in the same step, and the fresh-agent trial covers it |

## Open questions

None.

## Not tested

- [x] The tests in `stages/01-intake/check/` and `_tools/viewer/`, and the Ruff job, pass in CI on Python 3.9 and 3.13 (acceptance criterion 4). Check: pull request 8's Tests and Ruff checks are green at its head commit — Verified by agent 2026-12-20 at 0997cc9: `roborepo delivery ci --wait` on pull request 8 → passed: Tests / test (3.9), Tests / test (3.13), Tests / ruff

## Review

### Findings
- [x] `## Not tested` claimed every check ran, though CI (acceptance criterion 4) has not passed — added an open entry for it
- [x] A `noqa: BLE001` looked unused — not a defect: Ruff 0.17.8 enables BLE001 and flags the line without it; the edit was reverted (5f24e58)
- [x] Pass 3: the CI entry in `## Not tested` still named the workflow push as its blocker after the owner pushed — cleared with the CI result at 0997cc9
- [x] Review pass 1: intake's step 8 left a `has no row` line for a source whose record could not be read to the "add the row" instruction, though the row is built from that record — every row of such a source now waits for the owner (432257a)
- [x] Review pass 1: be21f71 changed the index check's output for a folder with no `source.md`, and the plan did not record it against acceptance criterion 2 — added a Decision Log row

### Verification
- Pass 1 (fresh-context subagent, at fef5a9d): page byte-identical old vs. new, also with an unreadable index; index lines identical; 22 and 58 tests pass on 3.9
- Fresh-agent trial (acceptance criteria 3 and 5), 2026-12-20 at fef5a9d: a subagent given only the repository and an invented temporary storage folder (one pasted source in `sources/` with a passing `check.md`, no `INDEX.md`) took in pasted text by intake's procedure. It ran the builder (exit 0) and the index check (exit 1, `INDEX.md: paste-1 has no row`), added the missing row, and reran both; final index check exit 0, `INDEX.md matches sources/`, with rows for both sources. No trial read the owner's storage folder
- Validation: clean on pass 2 at 5f24e58 (fresh-context subagent); it also confirmed the page is byte-identical with an unreadable `source.md`, and that Ruff flags BLE001 without the `noqa`
- Pass 3 (fresh-context subagent, at 0997cc9, after the owner's `recordRead` decision): code clean; the page matches the old one once `recordRead` is removed, also with an unreadable index; one plan-record finding, fixed
- CI at 0997cc9: passed (Tests 3.9, Tests 3.13, Ruff)
- Validation: clean on pass 4 at 0997cc9 (fresh-context subagent); page matches the old one apart from `recordRead`, also with an unreadable index or record; Ruff and both test folders pass on 3.9 and 3.15
- Pull request feedback: none. CodeRabbit skips draft pull requests and posted no review
- Review pass 1 (fresh-context subagent, at be21f71, the commit made after pass 4 for CodeRabbit's three findings): page identical to the old one apart from `recordRead` in 7 invented-storage cases, including an unreadable index, an unreadable record, a folder with no `source.md` and a `sources` file; `INDEX.md:` lines identical for every kind of difference, none from the builder; two findings, fixed
- The step 8 fix (432257a) changes prose only, so it took no further Validator pass; checked by reading it against `check_index.py`'s output
- CI at 432257a: passed (Tests 3.9, Tests 3.13, Ruff); locally on 3.9 at be21f71, `_tools/viewer` 22 tests and `stages/01-intake/check` 60 tests OK
- Pull request feedback at be21f71: CodeRabbit's three findings fixed in be21f71, both threads resolved. A review requested at 432257a had not answered when CI passed

- Approval of 432257a (the owner, 2026-12-20: "approved") went stale: d687a5c landed after that review, stopping the index check when it can list `sources/` but not enter a source folder
- Review pass 2 (fresh-context subagent, at d687a5c): clean, two notes. A broken symlink in `sources/` now exits 2 instead of being skipped, which the design's exit-2 row allows; the new test catches the regression only on Python 3.14 and later, which CI does not run
- CI at d687a5c: passed (Tests 3.9, Tests 3.13, Ruff); locally on 3.9, `stages/01-intake/check` 61 tests OK

- Approved by the owner in chat, 2026-12-20: "Approve d687a5c"; merge readiness passed at d687a5c

### Result
- Status: complete
- Reviewed implementation commit: d687a5ce93a435739aba7a3c8f43e57e480d0c35
- Base commit: cd46227bf253b7362e3931f302b2975bbd1235e5

### Approval
- Decision: approved
- Reviewed implementation commit: d687a5ce93a435739aba7a3c8f43e57e480d0c35
- Confirmed by: human

## Decision Log

Settled with the owner on 2026-12-19:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| When to move | Its own small change, after the intake check plan merges and before the Findings tab | As the first step of the Findings tab, which saves a pull request but mixes the move with new work |
| Index comparison | A separate script in intake's `check/` folder | Kept in the builder: less code, but parsing would print intake's index differences with no instructions for them |

Chosen while writing, for the owner to change if they disagree:

| Default | Why |
| --- | --- |
| A stored source with two index rows keeps one, corrected from its record | Intake's procedure has no instruction for this today, and the record is what the index is built from |
| `_tools/viewer/` rather than a top-level `viewer/` | ICM's own name for workspace scripts, and a place for the next shared script |
| `check_index.py` exits 1 on a difference | It matches the source check beside it. The builder exits 0 today because its main job is the page |
| The builder still names an unreadable index on the page (2026-12-20, while preparing) | Pull request 6 added that note to the page, and this plan does not change the page. Dropping it would leave the page's problem list with nothing to show |
| An unreadable record makes the index check exit 1 with a `Could not read` line (2026-12-20, while preparing) | Today that source is skipped silently; exiting 0 would claim a match the check never made, and exiting 2 would hide the other differences |

Chosen while implementing (2026-12-20):

| Decision | Alternatives | Why |
| --- | --- | --- |
| User decision (owner, 2026-12-20): remove the `recordRead` field from each source's page data, since nothing reads it once the index comparison moved | Keep it, so the old and new pages stay byte-identical | The owner chose to remove unused code. The page is now identical to the old one apart from that field, which the template never read, so it looks and behaves the same (0997cc9) |
| The script rule in `docs/development.md` is one sentence, not the table the plan sketched | A table inside the bullet list | The file is one bullet list; a sentence carries the same three cases |
| The index check names an unreadable index as `The check did not run. Could not read <path>: <reason>` on the error stream | The generic `OSError` text Python gives | It matches the builder's wording for the same file, so the owner reads one message for one problem |
| Python 3.13 was not available locally; the tests ran on 3.9 and 3.15 | Install 3.13 | CI runs 3.9 and 3.13 on every push, which covers it |
| After a pull request review (be21f71): a source folder with no `source.md` is named `Could not read …` (exit 1) instead of compared as an empty record, and a `sources` path that is a file stops the check (exit 2). These are the one exception to acceptance criterion 2: for a folder with no record the old builder printed `INDEX.md:` lines comparing its row with an empty record | Keep the old builder's lines for a folder with no record | A missing record is a record that cannot be read, so the design's exit-1 row applies; comparing with an empty record reports differences the record never had. A `sources` file is an unreadable `sources/` folder, the design's exit-2 row |

## Completion summary

The review page builder now lives in `_tools/viewer/`, so any stage can build or extend the review page without touching intake's folder. Building the page no longer prints index differences. Intake runs a separate index check, `stages/01-intake/check/check_index.py`, which prints the same differences with its own exit codes. Intake's step 8 runs both scripts, and `docs/development.md` and ADR 0014 say where a script that several stages use belongs. The page looks and behaves as before; its only change is the removal of the unused `recordRead` field, which the owner chose.

## Verification

- Absorbing commit: f28b1e3c6237f7089cd660a8263eae7dd5d5f914
- Landed through pull request 8 as a merge commit whose tree equals the approved commit's
- Approved commit: d687a5ce93a435739aba7a3c8f43e57e480d0c35, approved by the owner on 2026-12-20; `roborepo plans approval` reports fresh
- CI on main at f28b1e3: passed (Tests on Python 3.9 and 3.13, and Ruff)
- Plan tests, run locally on Python 3.9 on 2026-12-20 against the landed tree: `python3 -m unittest discover -s _tools/viewer` → OK; `python3 -m unittest discover -s stages/01-intake/check` → OK
- Docs of record checked against the landed code: root `AGENTS.md`, `stages/01-intake/AGENTS.md` step 8, `docs/development.md`, ADR 0014 with its Amends links in ADR 0009 and 0012 and `docs/adr/README.md`, and `CHANGELOG.md`. They match the code; the review's Validator passes at be21f71 and d687a5c checked the same files, and the landed tree is identical
- A search for `01-intake/viewer` outside `archive/` finds only ADR 0012, ADR 0014 and the changelog line that describes the move
- Implementation review: the review's Validator passes covered the whole change (at be21f71, then d687a5c). The landed tree is the same as d687a5c, so no new pass was needed
- `roborepo plans validate`: no findings
- Not verified: Ruff was not run locally (uvx is not installed on this machine); CI's Ruff job passed at f28b1e3
