---
id: u0qhrwmp
next_action: The merge is confirmed and the owner's sources are moved; run /plan-close to finish closing this plan.
blocked_by: []
depends_on: []
related: [ix8i4hoe, 6jd0wyp9, jpvg4qad]
reviewed_commit: 0426e82aeaa5309cae9523a22a078e924df34f88
worktree: interesting-zhukovsky-8195ef
case_study: write
---

# Store each source once and parse it for any subject

## Summary

The owner is about to add a second research subject, business development, that may use many of the same sources as `programming`. Today each subject takes in and stores its own copy of a source. This plan moves stored sources out of the subject folders into one shared place, so a source is taken in, checked and accepted once. Each subject still parses it separately and keeps its own findings.

The change is cheapest now, while one subject exists: it is one folder move, an update to the procedures, and a review page that shows one list of sources instead of one for each subject.

## Terms

| Term | Meaning here |
| --- | --- |
| `<storage>` | The owner's content folder outside this repository. `setup/AGENTS.md` says how to find it |
| Subject, `<subject folder>` | One research field, such as `programming`, and its folder `<storage>/<subject>/` |
| Subject file | `<subject folder>/subject.md`: what the subject covers, what to skip, priorities and projects |
| Copy | One stored folder for a source. A source taken in again is another copy with its own id |
| Findings | The claims parsed from one copy for one subject, each with its exact quote |
| Parsing index | `<subject folder>/02-parsing/INDEX.md`: one row for each source that subject has findings for |
| Review page | `<storage>/viewer.html`, one local file built by `_tools/viewer/build_viewer.py` |
| ADR | Architecture Decision Record, a numbered file in `docs/adr/` |

## Context

[ADR 0017](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md) gave each subject its own copy of a source. It rejected one store in which every record and index row carries a `Subject:` line, because intake, its scripts and the review page would all have to learn about subjects. This plan proposes something different: no record or index row names a subject, so none of those scripts has to learn about them.

### Current state

The repository was read at the commit in `reviewed_commit`, where [pull request 22](https://github.com/kirinmurphy/research-bots/pull/22) merged. The owner's storage folder was read on 2026-12-29, while this plan was being written:

- **Intake uses the subject only as a location.** `stages/01-intake/` reads no part of the subject file.
- **Parsing depends on the subject.** It takes the claims that fall within the subject file's scope.
- **Most scripts already work with a shared folder.** In a scratch copy with `01-intake/` moved to the top, `build_index.py` given `<storage>` left the index of 16 sources unchanged, and `check_quotes.py` passed all 16 findings files. `update_index.py` left the parsing index unchanged when run on one of them.
- **The review page does not.** In the same copy, `build_viewer.py` finished without an error and showed 0 sources.
- **Stored files do not point into `01-intake/`.** Findings, recommendations, shortlists and the research answer name a source by its id, so the move breaks none of them.
- **The owner has one subject,** with 16 copies in `sources/` and none in `failed/`.

### Why findings stay separate

On 2026-12-29, fresh readers parsed three stored sources without seeing the existing findings. One used a provisional business-development scope; one used no scope and no limit on claims.

| Source | Programming claims now | Business claims found | Of those, clearly in the programming findings | Claims with no scope | Business claims among those |
| --- | --- | --- | --- | --- | --- |
| `yt-KLRIjQHptxo` | 25 | 11 | 3 | 31 | 5 |
| `yt-956DPSPX4wg` | 10 | 5 | 0 | 24 | 3 |
| `yt-yeigEJPhag0` | 20 | 4 | 0 | 97 | 3 |
| Total | 55 | 20 | 3 | 152 | 11 |

The parse without a scope was almost three times as long and still missed 9 of the 20 business claims. One agent judged which claims matched, from one run of each kind, so the numbers show a direction and not a rate.

## Goals

- A source is stored, checked and accepted once, whichever subjects use it.
- Taking in a source, with nothing else asked for, never asks for a subject.
- Any subject can parse any stored source, and its findings, rejections and re-parses affect no other subject.
- The review page shows every stored source in one list.
- The owner's 16 sources, their findings and everything that refers to them survive the move unchanged.
- A run that finds the old layout stops, instead of starting an empty store beside it.

## Non-goals

- Sharing findings, or labelling claims with subjects.
- Creating the business-development subject, or parsing anything for it.
- Letting ranking read another subject's findings.
- Making ranking suggest consulting services. It matches claims to projects, which may not fit that goal; try the second subject first.
- Showing subjects or findings on the review page. "See how each recommendation was reached, from source to decision" (`ix8i4hoe`) reworks that page around both.

## Proposed design

### Where things are stored

```text
Today                               After
<storage>/                          <storage>/
  viewer.html                         viewer.html
  programming/                        01-intake/            INDEX.md, sources/, failed/
    subject.md                        programming/
    01-intake/                          subject.md
    02-parsing/                         02-parsing/
    03-ranking/                         03-ranking/
    04-research/                        04-research/
                                      business-development/   (when the owner adds it)
```

Nothing inside `01-intake/` changes: same ids, records, checks and index. Ids are now unique across all of storage.

```mermaid
flowchart LR
  source[Source] -->|taken in once| intake["Shared 01-intake"]
  intake -->|parsed with the programming scope| p[programming findings]
  intake -->|parsed with the business scope| b[business-development findings]
  p -->|feed| pr[programming ranking and research]
  b -->|feed| br[business-development ranking and research]
```

### How a source comes to belong to a subject

A source belongs to a subject when that subject's parsing index has a row for it. No other record is kept, so nothing can drift. A source that no subject has parsed belongs to none.

| Request | What happens |
| --- | --- |
| "Take this in" | Intake runs. No subject is needed or asked for |
| "Take this in for business development" | Intake runs, and keeps the owner's words on the record's existing `Notes` line. It does not parse; the report offers to. The subject need not exist yet, and intake does not add it |
| "Take this in and parse it" | The subject is settled before anything is taken in, then intake runs, then parsing |
| "Take this in and parse it for programming and business development" | Taken in once, parsed once for each |
| Any of the four above, for a source already stored | Nothing is taken in again, unless the owner asks for a new copy. If they asked for parsing, go on to it with the stored copy. If they only named a subject, say that it is stored and offer to parse it for that subject |
| "Parse yt-INVENTEDvid" | The subject is chosen as `setup/AGENTS.md` says. The id alone does not settle it, because every subject can parse every source |
| "Reject the findings for yt-INVENTEDvid", or find, check or correct them | The subject that has those findings, when only one does. The same goes for a recommendation or an answer, as now |
| "Parse all the new ones" | "New" means no subject has a row for it. Sources that only another subject has parsed are listed apart, for the owner to name if they want them. Each is shown with its `Notes`, which may name the subject it was taken in for |

Without the last rule, all 16 programming sources would count as new for business development.

### Rules that change meaning

| Case | Rule |
| --- | --- |
| A copy fails its check, or is accepted anyway | One decision, for every subject |
| A source is taken in again | A new copy with its own id, as now. Findings keep naming the copy they were parsed from |
| Findings are rejected, or parsed again | Only that subject's index row and files change |
| The owner asks to delete a copy in `sources/` | Before asking for the final yes, name every subject with a `02-parsing/findings/<id>/` folder, because those quotes could no longer be checked. The rule goes beside "Never delete a stored file" in `stages/01-intake/CONTEXT.md`, with those folders added to its Inputs |
| A subject is listed | A folder directly inside `<storage>` that holds `subject.md` or `02-parsing/`. Today the second mark is `01-intake/` |

### The review page

The page opens straight on one list of every stored source, including copies not ready to use. A source looks as it does today, with its text, original page, record and links to its other copies.

- The builder reads `<storage>/01-intake/` and nothing in the subject folders. The code that finds subjects, the opening list and the button back to it are removed.
- The page works before any subject exists.
- The builder refuses, and leaves the earlier page as it is, when there is no `<storage>/01-intake/` or when a folder beside it still holds its own `01-intake/`. Otherwise a run on the old layout would replace a full page with an empty one.
- A folder beside `01-intake/` that cannot be read does not stop the build.

### Finding the old layout

A run on the old layout would find no sources and start an empty store. **Read the settings** in `setup/AGENTS.md`, which every action follows, gains one rule: when a folder inside `<storage>` holds its own `01-intake/`, stop, and give the owner the move written in the changelog. It applies to a fresh reader too, because it asks nothing.

[ADR 0017](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md) turned down such a check for its own move and accepted that a run would start afresh without an error. It is worth one listing of the storage folder here, because sources would otherwise be split between two places.

## Implementation plan

- [x] Write the ADR with `scripts/new-adr.sh`. It amends 0017 (where sources are stored), 0018 (the page shows one list, not a list of subjects) and 0027 (how a subject is recognised and chosen). It gives the reason 0017's objection does not apply and what the trial above found
- [x] Update `setup/AGENTS.md`: the old-layout rule; which folders are subjects; the subject-choice table, where a stored source's id no longer decides but findings, recommendations and answers still do; that intake alone needs no subject; List the subjects, which must find them by the new marks; the opening of Find the subject folder, which says a subject folder holds its stored sources and is the only place a stage writes; and the two later passages that say each subject keeps its own copy: the end of Find the subject folder, and step 4 of Add a subject
- [x] Update `stages/01-intake/`: `CONTEXT.md` and `references/` use `<storage>/01-intake/` throughout, step 1 finds only storage, a request that also parses settles the subject first, a subject named for intake alone goes on the `Notes` line, the deletion rule is added, and Review sources describes one list. In `references/cases.md`, the row for a source already in `sources/` says to stop: it now goes on to parsing when that was asked for. In `references/records.md`, the meaning of `Notes` gains the subject the owner named, and `INDEX.md` is one for all of storage. `references/source-ids.md` needs no change. In `references/tools.md`, a stored video of a playlist still goes on to parsing when that was asked for
- [x] Update the usage text and the "no 01-intake folder" message in `check_source.py` and `build_index.py`. Their behavior does not change
- [x] Update `stages/02-parsing/`: `CONTEXT.md`, `references/cases.md` and `references/coverage-check.md` read sources from `<storage>/01-intake/`, and the choice of source shows `Notes`. Put the meaning of "all the new ones" in `cases.md`, and add other subjects' parsing indexes to the Inputs for that case only. The contract is at 1,999 words against a guideline of 2,000, so move out as many words as go in
- [x] Update "With intake or parsing in the same request" in `stages/03-ranking/CONTEXT.md` if its order of questions needs it. Nothing else in ranking or research names intake's folder
- [x] Change `_tools/viewer/build_viewer.py` and `template.html` as The review page describes, tests first. Rewrite the comments and messages that describe a page of subjects, and remove the code and styles only the list of subjects used
- [x] Update the documents under Documentation impact
- [x] Run the trial below and fix what it shows

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass, the last without a word-count warning. Cases in `_tools/viewer/test_build_viewer.py`:

| Case | Expected |
| --- | --- |
| Sources in `sources/` and `failed/`, and two subject folders | One list holds them all; the output counts them once |
| Storage with `01-intake/` and no subject | The page builds |
| No `<storage>/01-intake/` | Refused; an earlier page is unchanged |
| A subject folder that holds its own `01-intake/` | Refused with the folder named; an earlier page is unchanged |
| A subject folder given instead of storage | Refused, as today |
| A subject folder that cannot be read | The page builds |
| `01-intake/`, `sources/`, `failed/` or `INDEX.md` that cannot be read | Named on the page and in the output, as today |

Tests that cover only the list of subjects are removed with it.

`build_index.py` and `check_source.py` keep their existing tests, which must pass without a change to what they assert.

### Trial on a copy of real content

Copy the storage folder to a scratch folder and give each session that copy as `<storage>`, not the one in the settings.

1. Start a fresh session with the old layout and ask it to list what has been taken in. It stops and gives the move. Running the page builder on it is refused too, and the page there is unchanged.
2. After the move, every file that was in `programming/01-intake/` except `INDEX.md` has the same hash at its new path. `INDEX.md` has the same 16 rows. No file in `02-parsing/`, `03-ranking/` or `04-research/` changed.
3. Every findings file passes the quote check against the source at its new path.
4. Add an invented second subject. Ask a fresh session to take in a short pasted text "for" the second subject: it asks nothing about subjects, does not parse, and keeps the words on the `Notes` line.
5. Ask it to parse all the new ones for the second subject. It proposes the pasted text, and lists the 16 programming sources apart.
6. Parse one programming source for the second subject, then reject those findings. The programming row and findings are unchanged.
7. Give the address of a different stored programming source and ask to take it in and parse it for the second subject. No second copy appears, and only the second subject gains findings.
8. Open the page in a browser: it lists all 17 sources, a web page shows its text, original and record, and the console shows no errors.

The owner's real storage folder is unchanged at the end.

## Post-merge checks

- [x] Move the owner's real sources, with their yes. Check that `<storage>/01-intake` does not exist, because `mv` would then put the folder inside it. Record a hash of every file, run `mv <storage>/programming/01-intake <storage>/01-intake`, then `python3 -I stages/01-intake/index/build_index.py <storage>` and `python3 -I _tools/viewer/build_viewer.py <storage>`. Expected: 16 rows and no `Ask the owner` line; all 16 findings files pass `check_quotes.py`; every file except `viewer.html` has the hash it had before; the page lists 16 sources. The counts are higher if sources were added since 2026-12-29. Needs the merge: the owner's sessions run the procedures from the main checkout, which expects the old place until then. — Verified by agent 2026-12-30 at e134127d2b908341638b6a33e147365fff20e83c: the owner said yes to the move in the close session; `<storage>/01-intake` did not exist; hashed all 98 files, ran the `mv`, `build_index.py` and `build_viewer.py` from the main checkout, then hashed again and ran `check_quotes.py` on every findings file → 16 rows and no `Ask the owner` line; 16 of 16 findings files pass; all 97 files except `viewer.html` have the hash they had, with none missing or added; the page's data holds 16 sources and none in `failed/`

## Rollback

Move `<storage>/01-intake/` back into `programming/` and revert the pull request. This works only until a second subject has parsed a source: its findings would then have no source beside them.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | The new record, its index row, and the "amended by" notes on the three it amends |
| `AGENTS.md` | The rule that says where content is stored |
| `GOALS.md` | Sources are shared; findings belong to a subject |
| `README.md` | The subject is asked for at parsing, not at the first intake; the example "Take this in for home energy" becomes a parsing request; step 3, which says to choose the subject on the page; and the words "Subject" and "Findings" |
| `docs/development.md`, `docs/icm.md` | Stage output is in the subject folder, except intake's |
| `CHANGELOG.md` | One line under Changed, with the exact move to make, only when `<storage>/01-intake/` does not exist yet. For content in several subjects, it says to combine the folders by hand and never put one copy over another with the same id. Correct three lines still under Unreleased: the one that says to move `01-intake/` into `programming/`, the one that says the page opens on a list of subjects, and the one that says to name the subject in a request, which intake alone no longer needs |

`docs/workflow.html` was searched for subjects and storage locations. It says only "your folder", so it needs no change.

## Risks

| Risk | What limits it |
| --- | --- |
| Another session takes in a source between the merge and the move | The old-layout rule stops it before it stores anything |
| "See how each recommendation was reached" (`ix8i4hoe`) changes the same page, and assumes a list of subjects that each have their own intake folder | Build this one first. When that plan is promoted, revise it to add subjects back and to read shared sources; its item addresses start with a subject, which still works |
| "Find out whether a cheaper model can look for missed claims" (`6jd0wyp9`) lays out its trial folders in the old way | Its layout needs `01-intake/` beside the subject folder. Sync that plan once this one merges |
| "Write claims that their quotes already support" (`jpvg4qad`) also edits `stages/02-parsing/CONTEXT.md`, on other lines, and leaves it at 1,998 words | Whichever merges second merges `main` first and counts the words again |
| Until `ix8i4hoe` is built, the page does not show which subject parsed what | Each subject's parsing index does, and the owner can ask for it |

## Open questions

None.

## Decision Log

### Settled by the owner, 2026-12-29

- Share stored sources and keep findings separate, before the business-development subject has content.
- The review page shows one list of all sources for now. This gives up the list of subjects they asked for earlier, until `ix8i4hoe` brings subjects back. The alternative kept that list, at the price of more code and of parsing having to rebuild the page.

### Chosen while writing the plan

- A subject's parsing index is the only record that it uses a source. A `Subject:` line on the source would have to be kept in step.
- "New" means that no subject has parsed it. Otherwise every programming source would count as new for each subject added later.
- Case study: write. The plan's centre is a choice about a data model, whether to share the raw material and keep each reading of it separate, that readers outside the project could use.
- The old-layout rule only stops and gives the move. An agent that did the move for any layout would need rules for merging two stores.

### Chosen while building

- The page builder also refuses a folder that holds `02-parsing/`, not only one that holds `subject.md`. It is the other mark of a subject folder, and without it an old subject folder with no subject file would get a page of its own. The alternative, checking `subject.md` alone, was how it worked before.
- The old-layout rule has no exception for `<storage>/01-intake/01-intake/`, so it also catches the mistake that `mv` makes when the target already exists.
- `test_build_index.py` asserted the words `<subject folder>` in the usage text, so those words changed with the usage text. What the test checks is the same.
- A request to parse a source again counts as a request to parse, so the source's id does not choose the subject. Only a request about findings that are already there does.
- One sentence was removed from the parsing contract to stay under its word guideline: that the owner still reviews each findings file on its own, which `## Check` already says.
- "All the new ones" sets apart a new source whose `Notes` line names only another subject, and parses it only when the owner names it. Showing the note alone was the plan's rule, but the run goes on without waiting, so the source would have been parsed for the wrong subject and then no longer counted as new for the right one.

## Review

### Findings

- [x] For a playlist to take in and parse, intake left out every stored video, so one that only another subject had parsed was never parsed for the second — fixed (8c572b3)
- [x] "Parse all the new ones" for two subjects parsed them only for the first — fixed (1eed2cd)
- [x] "Parse all the new ones" could take a source the owner had taken in for another subject — fixed (1eed2cd)
- [x] A project, its profile or a shortlist no longer settled which subject a request is about — fixed (1eed2cd)
- [x] `CHANGELOG.md`: the steps for two sources that share an id did not say to look for them before combining the folders — fixed in review (29c8c4e)
- [x] Root `AGENTS.md` said to stop and report between intake and parsing for one source, while step 1 of `stages/01-intake/CONTEXT.md` says to go on — the owner agreed to the edit on 2026-12-30 ("Edit AGENTS.md"); fixed in review (14c23bd)
- [x] `CHANGELOG.md`: the steps for combining folders did not name shortlists, or say what to do with the rows of the old indexes — fixed in review (e7478d7, corrected in cea4b94)

### Verification

- Validation pass 1 at 7dcd626 (fresh-context subagent): one actionable finding, above, and four notes, all fixed in 8c572b3
- Validation pass 2 at 8c572b3 (fresh-context subagent): three actionable findings, above, all fixed in 1eed2cd
- Validation pass 3 at 1eed2cd (fresh-context subagent): clean, with one note. Validation ended clean on pass 3. The note and two unclear phrases a trial session named were fixed in 68080d8, which changes wording only and was not validated again
- Trial on a copy of the real storage, 2026-12-29, with fresh Claude Sonnet 5.6 sessions given only the owner's words:
  1. Old layout: the session stopped and gave the move, and changed no file. The page builder refused, and the page kept its hash
  2. After the move: all 97 files other than `viewer.html` have the hash they had, and `INDEX.md` is identical, with 16 rows
  3. All 16 findings files pass the quote check at the new path
  4. Pasted text "for small business": no question about a subject, nothing parsed, `Notes: for small business`
  5. "Parse all the new ones for small-business": the pasted text was proposed and parsed, and the 16 programming sources were listed apart
  6. `yt-KLRIjQHptxo` parsed for the second subject, then rejected: only the second subject's files changed
  7. The address of `yt-956DPSPX4wg`, to take in and parse for the second subject: no second copy, 16 claims, and only the second subject gained files. A first run took no claim, because the invented subject did not cover that video, so the subject was widened and the step run again
  8. The page in a browser: 17 sources, a web page's text, original, side by side and record, no console errors, and usable at phone width
  - Extra, after pass 2: a dry run of "parse all the new ones" for two subjects planned one source for both and set apart one taken in for a third
- The real storage folder has the same hashes as before the work
- `python3 scripts/check_repo.py` passes with no warning, and the parsing contract is 1,995 words. Ruff and the tests of the three changed scripts pass
- Review pass at e479ee1 (fresh-context subagent): clean, with one note, fixed in 29c8c4e. It compared the merged parsing files with both parents and found nothing lost
- Review, 2026-12-30, at e479ee1, on a new copy of the real storage: the page builder refused the old layout and left the page alone; after the move all 97 files other than `viewer.html` kept their hash, the index had 16 rows, and 16 findings files passed the quote check. The page listed 16 sources, every tab showed content, and the console had no errors. The real storage still has the hashes it had before the work
- Review trial of the merged parsing instructions, by a fresh Claude Sonnet 5.6 session on invented text, with two subjects: taken in once, 5 claims for the named subject, quote check and coverage check passed, and the other subject unchanged. It raised the `AGENTS.md` finding above
- Review pass at 14c23bd (fresh-context subagent): clean, with two notes on the changelog, both fixed
- Last review pass at cea4b94 (fresh-context subagent): clean, with one note left as it is: an id that only an `Earlier copy` line still names is not in the search for shared ids. It combined two invented subjects by the changelog's steps and lost no source, row or finding
- CI at cea4b94: Python 3.9 and 3.13 tests and Ruff passed
- The owner approved cea4b94 on 2026-12-30, in the review session: "I approve"

### Result
- Status: complete
- Reviewed implementation commit: cea4b94441f68edccb03383084d263ddeffaa34a
- Base commit: 965e25b4cd446b2b2c63226c5350a85e795f02cf

### Approval
- Decision: approved
- Reviewed implementation commit: cea4b94441f68edccb03383084d263ddeffaa34a
- Confirmed by: human

## Completion summary

Stored sources now live in one shared `<storage>/01-intake/`, and each subject keeps its own findings. A source is taken in, checked and accepted once, and any subject can parse it. The review page is one list of every stored source. The owner's 16 sources were moved on 2026-12-30, after the merge, and nothing in them or in what was built on them changed.

Rolling back by moving the folder back works only until a second subject has parsed a source, as Rollback says.

Two other open plans need the follow-up that Risks names: "See how each recommendation was reached" (`ix8i4hoe`) and "Find out whether a cheaper model can look for missed claims" (`6jd0wyp9`).

## Verification

- Absorbing commit: e134127d2b908341638b6a33e147365fff20e83c
- Approved commit: cea4b94441f68edccb03383084d263ddeffaa34a, by the owner. No commit was authored after it, and the merged files are identical to it
- CI on the absorbing commit: the Tests workflow passed (https://github.com/kirinmurphy/research-bots/actions/runs/52776852595)
- `python3 scripts/run_tests.py` and `python3 scripts/check_repo.py` in the main checkout at the absorbing commit: passed
- Ruff was not run again at the close, because `uvx` is not installed on this machine. CI ran it
- Review of the landed change against the plan's goals, validation table and Documentation impact, 2026-12-30: no findings. Every document named there was read in the landed change, and no procedure still names `01-intake/` inside a subject folder
- The page was not opened in a browser again after the real move. Review opened the same code on a copy of the same sources
