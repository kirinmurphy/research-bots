---
id: u0qhrwmp
next_action: Merge the open pull request that lets the owner add or choose a research subject (number 22), then run /plan-promote on this plan to prepare it; take in nothing for a second subject until this plan is done.
blocked_by: []
depends_on: []
related: [ix8i4hoe, 6jd0wyp9]
reviewed_commit: 91621ce2dd756e539d629ddf55917ed516174d53
worktree:
---

# Store each source once and parse it for any subject

## Summary

The owner is about to add a second research subject, business development, that may use many of the same sources as `programming`. Today each subject takes in and stores its own copy of a source. This plan moves stored sources out of the subject folders into one shared place, so a source is taken in, checked and accepted once. Each subject still parses it separately and keeps its own findings.

The change is cheapest now, while one subject exists: it is one folder move and a small update to the procedures and the review page.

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

[ADR 0017](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md) gave each subject its own copy of a source. It rejected one store in which every record and index row carries a `Subject:` line, because intake, its scripts and the review page would all have to learn about subjects. This plan proposes something different: intake knows nothing about subjects at all.

### Current state

Read at the commit in `reviewed_commit`, the head of [pull request 22](https://github.com/kirinmurphy/research-bots/pull/22), and in the owner's storage folder on 2026-12-29:

- **Intake uses the subject only as a location.** `stages/01-intake/` reads no part of the subject file.
- **Parsing depends on the subject.** It takes the claims that fall within the subject file's scope.
- **Most scripts already work with a shared folder.** In a scratch copy with `01-intake/` moved to the top, `build_index.py` given `<storage>` left the index of 16 sources unchanged, and `check_quotes.py` passed all 16 findings files. `update_index.py` left the parsing index unchanged when run on one of them.
- **The review page does not.** In the same copy, `build_viewer.py` finished without an error and showed 0 sources.
- **Stored files do not point into `01-intake/`.** Findings, recommendations, shortlists and the research answer name a source by its id, so the move breaks none of them.
- **The owner has one subject,** with 16 copies in `sources/` and none in `failed/`.

### Why findings stay separate

On 2026-12-29, fresh readers parsed three stored sources without seeing the existing findings. One used a provisional business-development scope; one used no scope and no limit on claims.

| Source | Programming claims now | Business claims found | Of those, clearly in the programming findings | Claims with no scope |
| --- | --- | --- | --- | --- |
| `yt-KLRIjQHptxo` | 25 | 11 | 3 | 31 |
| `yt-956DPSPX4wg` | 10 | 5 | 0 | 24 |
| `yt-yeigEJPhag0` | 20 | 4 | 0 | 97 |
| Total | 55 | 20 | 3 | 152 |

The parse without a scope was almost three times as long and still held only 11 of the 20 business claims. One agent judged which claims matched, from one run of each kind, so the numbers show a direction and not a rate.

## Goals

- A source is stored, checked and accepted once, whichever subjects use it.
- Taking in a source never asks for a subject.
- Any subject can parse any stored source, and its findings, rejections and re-parses affect no other subject.
- The review page shows every stored source, and which of them each subject has findings for.
- The owner's 16 sources, their findings and everything that refers to them survive the move unchanged.
- Someone with the old layout is told, and does not start an empty store beside it without noticing.

## Non-goals

- Sharing findings, or labelling claims with subjects.
- Creating the business-development subject, or parsing anything for it.
- Letting ranking read another subject's findings.
- Making ranking suggest consulting services. It matches claims to projects, which may not fit that goal; try the second subject first.
- Showing findings on the review page. "See how each recommendation was reached, from source to decision" (`ix8i4hoe`) covers that.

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
| "Take this in and parse it" | The subject is settled before anything is taken in, then intake runs, then parsing |
| "Take this in and parse it for programming and business development" | Taken in once, parsed once for each |
| "Parse yt-INVENTEDvid" | The subject is chosen as `setup/AGENTS.md` says. An id no longer settles it, because every subject can parse every source |
| "Parse all the new ones" | "New" means no subject has a row for it. Sources that only another subject has parsed are listed apart, for the owner to name if they want them |

Without the last rule, all 16 programming sources would count as new for business development.

### Rules that change meaning

| Case | Rule |
| --- | --- |
| A copy fails its check, or is accepted anyway | One decision, for every subject |
| A source is taken in again | A new copy with its own id, as now. Findings keep naming the copy they were parsed from |
| Findings are rejected, or parsed again | Only that subject's index row and files change |
| The owner asks to delete a copy in `sources/` | Before asking for the final yes, name every subject whose parsing index has a row for it, because their quotes could no longer be checked |
| A subject is listed | A folder directly inside `<storage>` that holds `subject.md` or `02-parsing/`. Today the second mark is `01-intake/` |

### The review page

The page keeps its opening list, which the owner asked for. Its first entry becomes **All sources**: every copy, including those not ready to use. Each subject below it shows the sources in its parsing index.

- The builder embeds each copy once and gives each subject a list of ids, so the page does not grow with every subject that uses a source.
- Links between copies look an id up in all sources, not only in the open subject, because the other copy may not be parsed for it.
- A subject with no rows says "No findings yet". A parsing index that cannot be read is named on that subject, as an unreadable intake file is named under All sources.
- A folder that holds only `01-intake/` is now valid storage, since a source can be taken in before any subject exists.

### Finding the old layout

If a folder inside `<storage>` still has its own `01-intake/`, a run would find no sources and start an empty store. **Read the settings** in `setup/AGENTS.md`, which every action follows, gains one step:

- **One subject has it, and `<storage>/01-intake/` does not exist:** show the owner the move, do it on their yes, then rebuild the index and the page.
- **Anything else:** stop, name the folders and ask. Two stores can hold different copies under one id, so they are never merged by rule.

[ADR 0017](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md) turned down such a step for its own move and accepted that a run would start afresh without an error. One listing of the storage folder is worth avoiding that here, because sources would then be split between two places.

## Implementation plan

Work starts from `main` once pull request 22 has merged.

- [ ] Write the ADR with `scripts/new-adr.sh`. It amends 0017 (where sources are stored), 0018 (what a subject on the page shows) and the record pull request 22 adds, 0027 (how a subject is recognised and chosen). It gives the reason 0017's objection does not apply and what the trial above found
- [ ] Update `setup/AGENTS.md`: the old-layout step; which folders are subjects; the subject-choice table, where a source id no longer decides; that intake alone needs no subject; and the two passages that say each subject keeps its own copy
- [ ] Update `stages/01-intake/`: `CONTEXT.md` and `references/` use `<storage>/01-intake/` throughout, step 1 finds only storage, a request that also parses settles the subject first, and the deletion rule. `references/source-ids.md` needs no change
- [ ] Update the usage text and the "no 01-intake folder" message in `check_source.py` and `build_index.py`. Their behavior does not change
- [ ] Update `stages/02-parsing/`: `CONTEXT.md`, `references/cases.md` and `references/coverage-check.md` read sources from `<storage>/01-intake/`. Put the meaning of "all the new ones" in `cases.md`, and add other subjects' parsing indexes to the Inputs for that case only. The contract is at 1,999 words against a guideline of 2,000, so move out as many words as go in
- [ ] Update "With intake or parsing in the same request" in `stages/03-ranking/CONTEXT.md` if its order of questions needs it. Nothing else in ranking or research names intake's folder
- [ ] Change `_tools/viewer/build_viewer.py` and `template.html` as The review page describes, tests first
- [ ] Update the documents under Documentation impact
- [ ] Run the trial below and fix what it shows

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass. New or changed cases in `_tools/viewer/test_build_viewer.py`:

| Case | Expected |
| --- | --- |
| Two subjects have findings for one source | It is embedded once and listed under both |
| A source no subject has parsed, and a copy in `failed/` | Only under All sources |
| Storage with `01-intake/` and no subject | The page builds and shows All sources |
| A subject with no parsing index | Listed with 0 sources |
| A parsing index that cannot be read | Named on that subject; the rest builds |
| An earlier copy not parsed for the open subject | Its link still works out as stored |
| A subject folder given instead of storage | Refused, as today |

`build_index.py` and `check_source.py` keep their existing tests, which must pass without a change to what they assert.

### Trial on a copy of real content

Copy the storage folder to a scratch folder and give each session that copy as `<storage>`, not the one in the settings.

1. Start a fresh session with the old layout and ask it to list what has been taken in. It stops, shows the move and waits.
2. After a yes, every file that was in `programming/01-intake/` except `INDEX.md` has the same hash at its new path. `INDEX.md` has the same 16 rows. No file in `02-parsing/`, `03-ranking/` or `04-research/` changed.
3. Every findings file passes the quote check against the source at its new path.
4. Add an invented second subject. Ask a fresh session to take in a short pasted text without naming a subject: it asks for none.
5. Ask it to parse all the new ones for the second subject. It proposes the pasted text, and lists the 16 programming sources apart.
6. Parse one programming source for the second subject, then reject those findings. The programming row and findings are unchanged.
7. Open the page in a browser: All sources, both subjects, a source that both share, and the way back all work, and the console shows no errors.

The owner's real storage folder is unchanged at the end.

## Post-merge checks

- [ ] Move the owner's real sources, with their yes. Record a hash of every file, run `mv <storage>/programming/01-intake <storage>/01-intake`, then `python3 -I stages/01-intake/index/build_index.py <storage>` and `python3 -I _tools/viewer/build_viewer.py <storage>`. Expected: 16 rows and no `Ask the owner` line; all 16 findings files pass `check_quotes.py`; every file except `viewer.html` has the hash it had before; the page lists All sources and `programming` with 16 each. The counts are higher if sources were added since 2026-12-29. Needs the merge: the owner's sessions run the procedures from the main checkout, which expects the old place until then.

## Rollback

Move `<storage>/01-intake/` back into `programming/` and revert the pull request. This works only until a second subject has parsed a source: its findings would then have no source beside them.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | The new record, its index row, and the "amended by" notes on the three it amends |
| `AGENTS.md` | The rule that says where content is stored |
| `GOALS.md` | Sources are shared; findings belong to a subject |
| `README.md` | The subject is asked for at parsing, not at the first intake; the example "Take this in for home energy" becomes a parsing request; step 3 and the words "Subject" and "Findings" |
| `docs/development.md`, `docs/icm.md` | Stage output is in the subject folder, except intake's |
| `CHANGELOG.md` | One line under Changed, with the move to make. Reword pull request 22's line if it still says that each subject keeps its own sources |

`docs/workflow.html` was searched for subjects and storage locations. It says only "your folder", so it needs no change.

## Risks

| Risk | What limits it |
| --- | --- |
| Another session takes in a source between the merge and the move | The old-layout step stops it before it stores anything |
| "See how each recommendation was reached" (`ix8i4hoe`) changes the same page and assumes each subject has its own intake folder | Build this one first, then check that plan against it when it is promoted. Its item addresses start with a subject, which still works |
| "Find out whether a cheaper model can look for missed claims" (`6jd0wyp9`) lays out its trial folders in the old way | Its layout needs `01-intake/` beside the subject folder. Sync that plan once this one merges |
| The owner forgets which stored sources might suit a new subject | All sources shows every one. A list of suggestions is not built until it is missed |

## Open questions

None.
