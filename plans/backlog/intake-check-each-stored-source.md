---
id: m4t8zq2v
next_action: Review this plan, then run /plan-promote on it to prepare the intake check for development
blocked_by: []
depends_on: []
related: [p7w3kd9x]
reviewed_commit:
worktree:
---

# Check each source as it is stored, so the owner reviews only failures

## Summary

Today the owner is meant to read every stored source before a later stage uses it. After this change, a small script checks each source when intake stores it and answers one question: did intake finish properly? A source that passes is ready to use. One that fails moves to a separate folder, and the owner decides what to do with it.

The check does not promise a word-for-word match with the original. Small losses, such as missing captions, are listed as notes on a pass.

## Terms

| Term | Meaning here |
| --- | --- |
| Source | One video, page, document or pasted text stored by intake, named by its source id |
| Storage folder, `<storage>` | The owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |
| Record | A source's `source.md`, which says where it came from and how |
| Extraction | Turning a web page's `page.html` into the readable `page.md`, done by the tool trafilatura |
| Copy | One set of stored files. A source taken in again keeps the old copy and adds one with the date in its file names |
| Review page | `<storage>/viewer.html`, which intake's script builds so the owner can read stored sources |
| ICM | Interpretable Context Methodology, the folder layout this repository follows |

## Context

Reading every source by hand costs the owner time and catches little: nothing in an extracted text shows that something is missing. The failures that matter are mostly ones a script can see, such as an empty file, a sign-in page stored instead of the article, or a page whose code is all gone.

### Current state

- `stages/01-intake/AGENTS.md` has the agent store the content, write the record, add a row to `INDEX.md`, rebuild the review page, and tell the owner if the result "looks wrong". No script checks anything.
- If `page.md` is empty or only a few lines long, the agent deletes both files it just made, without asking.
- `GOALS.md`, the root `AGENTS.md` and the stage contract all say the owner reviews each output before the next stage uses it.
- The review page guesses at gaps. It marks a line ending in a colon when no list, code or table follows.
- Two sources are stored: one web page and one video.

### What a trial showed

On 2026-12-18 the proposed web page rules were run on 21 pages: the stored paper, 18 ordinary public pages, one page that came back empty (Reddit), and one sign-in page (GitHub).

| Pages | Words kept | Result under these rules |
| --- | --- | --- |
| The stored paper | 95% | Pass. All 7 captions and 13 of 205 text blocks are missing, including a code example |
| 16 ordinary pages | 82% to 100% | Pass |
| 2 Claude Code documentation pages | 76% and 78% | Fail. Every code block and every data table was gone |
| The empty page | None | Fail: no words |
| The sign-in page | 91% | Fail: a short page that says "Sign in" |

Three lessons shaped the design:

- **Word share alone is not enough.** The two pages that lost all their code still kept over 75% of their words.
- **Many lost tables are not content.** Wikipedia and GitHub pages lose menus, notices and file lists built as tables. Two signs separate them from data tables: a data table has header cells, and fewer than half of its words are links.
- **No sample fell below 75% kept**, so that limit is a starting value, not a measured boundary.

## Goals

- Every source gets a pass or a fail when it is stored, with the reason written beside it.
- `sources/` and `INDEX.md` hold only sources that passed or that the owner accepted, once an intake run has finished.
- The owner is asked only about failures, and nothing stored is deleted without their yes.
- The owner can see what a passing source lost without comparing files.

## Non-goals

- Proving that the stored text matches the original word for word.
- Repairing a source, or filling in missing text from `page.html`.
- Judging whether a source is true or worth keeping.
- Storing video timestamps. See Follow-ups.
- Repository tests for stage structure, the changelog or decision records. Separate work covers those.

## Proposed design

### Files

```text
stages/01-intake/                  in this repository
  AGENTS.md                        gains a ## Check section
  references/records.md            gains the shape of check.md and the Accepted line
  check/
    check_source.py                checks one source; writes only its check.md
    test_check_source.py

<storage>/01-intake/               in the owner's storage folder
  INDEX.md                         sources that passed or were accepted
  sources/<id>/
    check.md                       the result, beside the files it describes
  failed/<id>/                     new: sources that failed, with their check.md
```

### Flow

```mermaid
flowchart TD
    A[Agent stores the content] -->|writes| B[Record and index row]
    B -->|runs| C[check_source.py]
    C -->|pass| D[Source stays in sources/]
    C -->|fail| E[Agent moves it to failed/ and removes the index row]
    D -->|rebuild| F[Review page]
    E -->|rebuild| F
    F -->|report a pass| G[Tell the owner the result and any notes]
    F -->|report a fail| H[Ask the owner what to do]
    H -->|accept| I[Move it back, add the Accepted line and the index row]
    H -->|try again| A
    H -->|delete| J[Confirm, then delete the failed copy]
```

If a tool itself fails with an error, intake stops and reports it, as today. There is no finished source to check. Any partial file the tool left moves to `failed/<id>/`.

### What the script checks

```bash
python3 -I stages/01-intake/check/check_source.py <storage>/01-intake/sources/<id>
```

It uses only the Python standard library, runs on Python 3.9, never goes online, and writes nothing but `check.md`. It checks the newest copy: the one with the latest date in its file names, then the highest `-2` style suffix. A copy with no date is the oldest.

| Applies to | Check | If not |
| --- | --- | --- |
| Every source | The content file exists and is not empty | Fail |
| Every source | `source.md` exists, its `Id` matches the folder, and its `File` line names the content file | Fail |
| Every source | `INDEX.md` has exactly one row for the id, with the same kind, title and date as the record | Fail |
| Web page | Both the `.html` and the `.md` file exist | Fail |
| Web page | `page.md` has at least 50 words | Fail |
| Web page | Under 300 words, neither the page title nor the text has a phrase such as "sign in", "not found", "are you a robot" or "enable JavaScript" | Fail |
| Web page | At least 75% of the page's words were kept | Fail |
| Web page | No more than half the words in code blocks are missing; the same for data tables. Each applies only when the page has at least 50 such words | Fail |
| Web page | No block of text, code, caption or data table is missing | Note, with counts |
| Document | The copy is identical, byte for byte, to the file named on the `Source` line | Fail; a note if the original is no longer there |
| Video | The transcript has at least 50 words | Note |

The limits are named constants at the top of the script, so changing one is a one-line edit.

**How a page is compared.** The script splits `page.html` into blocks: paragraphs, headings, list items, captions, and whole code blocks and tables. It leaves out scripts, styles, menus, headers, footers, forms and buttons. A block counts as missing when fewer than half of its four-word runs appear in `page.md`. Blocks under six words are skipped, because they match by accident. Tables that are not data tables count toward nothing. If nothing is left to compare, the result is a note that says so.

### The result: `check.md`

The first line follows ICM: `pass`, or `fail: <why>`. Notes sit below it, so a pass with a note still starts with `pass`. This example is invented:

```markdown
pass

- File: page.md
- Kept: 95% of words (1,900 of 2,000)
- Note: 3 of 3 captions are missing
- Note: 2 of 40 text blocks are missing

## Missing

- caption: "Figure 1. How a request moves through the queue…"
- text: "Install the client before you start the worker…"
```

| Field | Rule |
| --- | --- |
| First line | `pass`, or `fail: ` with every reason, separated by `; ` |
| `File` | The content file that was checked |
| `Kept` | Web pages only |
| `Note` | One per kind of loss. None when nothing was lost |
| `Not checked` | What the script cannot know: for a video, whether the transcript covers all of it; for pasted text, whether it matches the original |
| `## Missing` | The first words of each missing block, at most 20, then how many more there are |

Running the script again rewrites `check.md`. Unlike the content files, it can always be rebuilt.

| Exit code | Meaning |
| --- | --- |
| 0 | Pass, with or without notes |
| 1 | Fail; `check.md` says why |
| 2 | The check could not run, for example because the folder does not exist. Writes nothing; the agent stops and reports it |

### When a source fails

The agent moves the folder to `failed/<id>/` and removes its index row, then asks the owner to choose. If `failed/<id>/` already exists, it uses `<id>-2`; it never replaces a failed copy.

| Owner's choice | What the agent does |
| --- | --- |
| Accept it | Moves it back to `sources/<id>/`, adds `- Accepted: <content file>, <YYYY-MM-DD>, <reason>` to `source.md`, and restores the index row. `check.md` keeps its `fail` line, because the check did fail |
| Try again | Takes it in again, or takes a PDF the owner saved as a document. The failed copy stays in `failed/` |
| Delete it | Names the folder, confirms once, then deletes it |
| Nothing yet | Leaves it in `failed/` |

Two cases need their own lines in the contract:

- **A source taken in again, where only the new copy fails.** The new files and `check.md` move to `failed/<id>/` with a copy of `source.md`. The new names come off the original's `File` line, and the script runs again so `check.md` describes the copy that remains. The earlier copy and its index row stay.
- **A request for a source that is already stored.** The agent looks in `failed/` as well as `INDEX.md`. If an indexed source has no `check.md`, an earlier run stopped early, so it runs the check.

A document named `source.md` or `check.md` is stored as `original-<name>`, so it cannot replace the record or the result.

### The stage contract gains `## Check`

`stages/01-intake/AGENTS.md` gets a fourth section, after Outputs, as [ICM's published guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md) has. It names the command, says what pass and fail mean, and points to `references/records.md` for the file shape. `docs/development.md` then describes four sections, so later stages follow the same shape.

### Who approves a source

The wording changes from "the owner reviews each output" to: each stage's contract says how its output is checked, and the next stage uses only output that passed or that the owner accepted. For intake, the script checks and the owner decides on failures. A later stage can still ask the owner to review everything, as parsing plans to.

### The review page

- `build_viewer.py` reads `failed/` as well as `sources/`, because the owner needs to see a failed source to decide about it.
- It reads `check.md` as the result, not as another stored text.
- Each source in the list shows one state: passed, passed with notes, failed, accepted, or not checked. An `Accepted` line counts only when it names the file that `check.md` names.
- Opening a source shows the reasons, notes and missing blocks above its text, for the copy that was checked.
- The colon-based gap guess is removed, with its styles.

### How this fits with parsing

The open plan "Turn one stored source into findings someone can check" needs no change to work with this one. It starts from `INDEX.md`, and a source that failed has no row there. This plan also answers two of its open questions:

| Its question | Answer from this plan |
| --- | --- |
| Will intake mark sources as ready? | An index row is the mark. There is no separate field to read |
| Should contracts gain `## Check`? | Yes. Its quote check could become that section |

When that plan is prepared, it could also have the agent read the notes in `check.md`, so it knows what a source is missing before it parses. Both plans edit `GOALS.md`, the root `AGENTS.md` and `docs/development.md`, so whichever lands second updates from main first.

## Implementation plan

- [ ] Write `check_source.py` and its tests
- [ ] Update `stages/01-intake/AGENTS.md`: the check step, the `## Check` section, `failed/` in Outputs, the failure choices, and no more deleting without asking
- [ ] Update `references/records.md` with `check.md` and the `Accepted` line
- [ ] Update `build_viewer.py`, `template.html` and the viewer's tests; open the built page to check its JavaScript
- [ ] Change the review wording in the docs listed under Documentation impact
- [ ] Write the ADR with `scripts/new-adr.sh`, add its index row, and mark 0009 and 0012 as amended by it
- [ ] Add the `CHANGELOG.md` lines
- [ ] Check the two stored sources and show the owner both results
- [ ] Add the new tests to `.github/workflows/test.yml`, inside the existing job so its name stays the same, in a commit of its own that the owner pushes: the GitHub bot token cannot push workflow changes

## Validation

### Automated

`python3 -m unittest discover -s stages/01-intake/check` and the viewer's tests pass on Python 3.9 and 3.13 in CI. The tests use invented text and run the script as the procedure does. They cover:

- each row of the checks table, once passing and once not, including the exit code;
- a long article that mentions "sign in" passes;
- lost code fails a page that keeps over 75% of its words; a lost menu table and a lost notice do not;
- a page that loses only captions passes with a note;
- the newest of several copies is the one checked;
- a title containing `|` matches its index row;
- the script changes no file except `check.md`, and a second run gives the same bytes;
- the review page shows each of the five states, lists a failed source, and does not show `check.md` as a stored text.

### Acceptance criteria

- The stored paper passes with notes that include its 7 missing captions, and the stored video passes.
- In a temporary storage folder, an empty page and a sign-in page each end in `failed/` with no index row.
- In the same folder, accepting a failed source puts it back in `sources/` with a dated reason and an index row.
- Nothing in the contract deletes a stored file without the owner's yes.
- No text from a stored source appears in this repository.

## Documentation impact

| Document | Update |
| --- | --- |
| `GOALS.md` | The review sentence in "What it does", and "A person reviews each step" |
| `AGENTS.md` | The rule that the owner reviews each stage's output |
| `stages/01-intake/AGENTS.md` | The check, failures, and the note that the review page marks gaps |
| `stages/01-intake/references/records.md` | `check.md` and the `Accepted` line |
| `docs/development.md` | Four contract sections, and the new test command |
| `docs/adr/` | One new record and its index row. It covers who approves a source and why a script is needed: the agent that stored a source should not be the one to vouch for it |
| `CHANGELOG.md` | Added: intake checks each source and keeps failures in `failed/`. Changed: the owner reviews failures only; the review page shows check results in place of guessed gaps |

`README.md` needs no change: it does not describe the review step.

## Risks

| Risk | Response |
| --- | --- |
| A good page fails, for example a very short one | The owner accepts it in one step. Repeated false failures mean a limit needs changing |
| A bad page passes, such as a long wrong page | The script cannot see this. Parsing reads the whole text and reports what looks wrong |
| Claude Code documentation pages fail often, since both tried lost all their code | That is the check working. Finding a better way to take them in is a follow-up |
| A video transcript is cut short | Not detectable today; `check.md` says so under `Not checked` |
| The agent moves files wrongly after a failure | The contract lists the exact moves and never replaces an existing folder |

## Follow-ups

Not part of this plan:

- **Video timestamps.** `yt-transcript-cli` 0.2.0, the version installed now, has `--format json`, which saves each line's text, start time and duration. This was read in the tool's code, not run against YouTube. It would show long gaps inside a transcript. Showing that one stops early also needs the video's length, and YouTube blocked that lookup.
- **Pages that lose all their code.** Look for another way to take in pages like the Claude Code documentation.

## Open questions

None block this plan.

## Decision Log

Settled with the owner on 2026-12-18:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| When a web page fails | Under 75% of words kept, or most code or tables lost | Words only; under 50% only |
| Which tables count | Data tables only. The owner asked whether menus could be told apart, and the trial showed they can | Every table; tables as notes only |
| Where the result goes | `check.md` beside the source | Also a column in `INDEX.md`; a line in `source.md` |
| Failed sources | Moved to `failed/` | Left in place and marked; no way to accept |
| Review page | Check result only | Result and gap guess together; page left alone |

Chosen while writing, for the owner to change if they disagree:

| Default | Why |
| --- | --- |
| The check is its own script, in `stages/01-intake/check/` | The review page can fail to build without affecting whether a source is sound |
| The two stored sources are checked as part of this work | Every indexed source then has a result |
| The agent moves failed files, not the script | The script stays safe to run at any time, because it only writes `check.md` |
