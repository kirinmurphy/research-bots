---
id: m4t8zq2v
next_action: Approved and merged in pull request 5; run /plan-close on this plan to confirm the merge, mark it completed and clean up its worktree
blocked_by: []
depends_on: []
related: [p7w3kd9x, ruqf4113]
reviewed_commit: c652a506c139227e141fd8487653280fb212ba96
worktree: suspicious-babbage-89ddd5
case_study: write
---

# Check each source as it is stored, so the owner reviews only failures

## Summary

research-bots turns software videos and documentation into findings, in numbered stages that an agent follows. The first stage, intake, stores each source. Today the owner is meant to read every stored source before a later stage uses it.

After this change, a small script checks each source when intake stores it and answers one question: did intake finish properly? A source that passes is ready to use. One that fails stays in a separate folder, and the owner decides what to do with it.

The check does not promise a word-for-word match with the original. Small losses, such as missing captions, are listed as notes on a pass.

## Terms

| Term | Meaning here |
| --- | --- |
| Stage contract | The `AGENTS.md` in a stage's folder: what the stage reads, does and writes |
| Parsing | The second stage, planned but not built, which pulls claims and quotes out of a source |
| Source | One video, page, document or pasted text stored by intake, named by its source id |
| Storage folder, `<storage>` | The owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |
| Record | A source's `source.md`, which says where it came from and how |
| Extraction | Turning a web page's `page.html` into the readable `page.md`, done by the tool trafilatura |
| Copy | One folder of stored files with its own id and record. Taking a source in again makes another copy |
| Block | One piece of a page: a paragraph, heading, list item, caption, code block or table |
| Review page | `<storage>/viewer.html`, which intake's script builds so the owner can read stored sources |
| ICM | Interpretable Context Methodology, the folder layout this repository follows |

## Context

Reading every source by hand costs the owner time and catches little: nothing in an extracted text shows that something is missing. The failures that matter are mostly ones a script can see, such as an empty file, a sign-in page stored instead of the article, or a page whose code is all gone.

### Current state

- `stages/01-intake/AGENTS.md` has the agent store the content, write the record, add a row to `INDEX.md`, rebuild the review page, and tell the owner if the result "looks wrong". No script checks anything.
- If `page.md` is empty or only a few lines long, the agent deletes both files it just made, without asking.
- `GOALS.md`, the root `AGENTS.md` and the stage contract all say the owner reviews each output before the next stage uses it. The root `AGENTS.md` and `docs/development.md` also say a contract has three parts.
- The review page guesses at gaps. It marks a line ending in a colon when no list, code or table follows.
- A source taken in again goes into the same folder, with the date in its file names, under the same index row. No stored source has used this rule yet.
- Two sources are stored: one web page and one video.

### What a trial showed

On 2026-12-18 the proposed web page rules were run on 21 pages: the stored paper, 18 ordinary public pages, one page that came back empty (Reddit), and one sign-in page (GitHub).

| Pages | Words kept | Result under these rules |
| --- | --- | --- |
| The stored paper | 95% | Pass. All 7 captions and 13 of the 205 other blocks are missing, including a code example |
| 15 ordinary pages | 82% to 99% | Pass |
| Hacker News front page | Nothing to compare: the whole page is one layout table | Pass, with a note |
| 2 Claude Code documentation pages | 76% and 78% | Fail. Every code block and every data table was gone |
| The empty page | None | Fail: no words |
| The sign-in page | 91% | Fail: a short page that says "Sign in" |

A second, separately written script gave the same numbers for the stored paper. The other 20 pages were measured once.

Three lessons shaped the design:

- **Word share alone is not enough.** The two pages that lost all their code still kept over 75% of their words.
- **Many lost tables are not content.** Wikipedia and GitHub pages lose menus, notices and file lists built as tables. Two signs separate them from data tables: a data table has header cells, and fewer than half of its words are links.
- **No sample fell below 75% kept**, so that limit is a starting value, not a measured boundary.

## Goals

- Every source gets a pass or a fail when it is stored, with the reason written beside it.
- `sources/` and `INDEX.md` only ever gain copies that passed or that the owner accepted, even when a run stops early.
- The owner is asked only about failures, and nothing stored is deleted without their yes.
- The owner can see what a passing source lost without comparing files.
- A failed source is not forgotten: every intake report names the copies still in `failed/`.

## Non-goals

- Proving that the stored text matches the original word for word.
- Repairing a source, or filling in missing text from `page.html`.
- Judging whether a source is true or worth keeping.
- Storing video timestamps. See Follow-ups.
- Repository tests for stage structure, the changelog or decision records. The open plan "Every pull request is checked for stage structure, a changelog line and sound decision records" covers those, and waits for this one because it enforces the `## Check` section.

## Proposed design

### Files

```text
stages/01-intake/                  in this repository
  AGENTS.md                        gains a ## Check section
  references/records.md            gains the shape of check.md and the Accepted line
  references/source-ids.md         gains the id of a second copy
  check/
    check_source.py                checks one source; writes only its check.md
    test_check_source.py

<storage>/01-intake/               in the owner's storage folder
  INDEX.md                         sources that passed or were accepted
  sources/<id>/
    check.md                       the result, beside the files it describes
  failed/<id>/                     new: a copy waits here, with its source.md and check.md,
                                   until it passes or is accepted
```

### Flow

Every new copy is stored in `failed/` first and moves to `sources/` only when it passes or the owner accepts it. A run that stops early therefore leaves nothing in `sources/` that was not checked.

```mermaid
flowchart TD
    A[New copy in failed/] -->|agent runs| B[check_source.py]
    B -->|passes it| C[Copy filed in sources/]
    B -->|fails it| D[Owner's decision]
    D -->|agent rebuilds before asking| F
    D -->|accepts it| C
    D -->|asks to try again| A
    D -->|confirms deletion| E[Copy deleted]
    C -->|agent rebuilds| F[Review page]
    E -->|agent rebuilds| F
```

The agent, step by step:

1. Looks in `sources/` and `failed/` for a record with the same video id, URL or file path. If it finds one, it follows "When the source is already there" below. Two cases never match, so the request carries on as a new copy: pasted text, which has nothing to match on, and a leftover folder in `failed/` with no record. The reminder names such a folder.
2. Picks an id that is not used in `sources/`, `failed/` or `INDEX.md`, then stores the content and `source.md` in `failed/<id>/`. This holds for every new copy, not only a repeat: if the id is taken, it adds the date when the id has none, then `-2`, `-3` and so on.
3. Runs the check.
4. On a pass, files the copy: moves the folder to `sources/<id>/`, then adds its index row.
5. Rebuilds the review page and reports the result and any notes. On a fail, it asks the owner what to do, and rebuilds the page again after an acceptance or a deletion.
6. Ends the report with the reminder below, even when it stopped at an earlier step.

If a download or extraction tool fails with an error, the agent stops and reports it. Whatever the tool wrote stays in `failed/<id>/`, where the owner can have it tried again or deleted. It has no result, so it cannot be accepted.

A document named `source.md` or `check.md`, in any mix of capitals, is stored as `original-<name>`, so it cannot replace the record or the result.

### When the source is already there

A source can have copies in both folders. The agent deals with every match in `failed/` first, then `sources/`. When the owner has asked to take the source in again, a failed copy or an indexed one does not stop it.

| What the agent finds | What it does |
| --- | --- |
| In `sources/` with an index row | Says so and stops |
| In `sources/` without an index row | Adds the row: an earlier run stopped between the two filing steps. Without a `check.md` it was never checked, so it moves to `failed/` and is checked first |
| In `failed/` with a record but no `check.md` | Runs the check if the content is there; otherwise offers to try again or delete it |
| In `failed/` with a pass, or with an `Accepted` line | Files it: an earlier run stopped before filing |
| In `failed/` with a fail and no `Accepted` line | Offers the choices under "When a copy fails" |

**Taking a source in again** makes a separate copy with its own id, folder, record, result and index row. Its id follows step 2, so a second copy of `yt-INVENTEDvid` is `yt-INVENTEDvid-2026-12-18`. Its record names an earlier copy on an `- Earlier copy: <id>` line: the newest in `sources/`, or the newest in `failed/` when there is none; a first copy has no such line, and pasted text has one only when the owner says it is the same source. The earlier record is not edited. No copy ever shares a folder with another, so filing or deleting one cannot touch the rest.

### What the script checks

```bash
python3 -I stages/01-intake/check/check_source.py <storage>/01-intake/failed/<id>
```

The script checks the one copy in the folder it is given. It uses only the Python standard library, runs on Python 3.9, never goes online, and writes nothing but `check.md`. It reads the record first, then looks for the content, then applies the rest of the table.

| Applies to | Check | If not |
| --- | --- | --- |
| Every source | `source.md` exists and has a known `Kind` | The check does not run; the agent corrects the record and runs it again |
| Every source | The folder holds a content file, and it is not empty. A web page needs both its `.html` and its `.md` file | Fail |
| Every source | The `File` line names the content file that is there | The check does not run, as above |
| Web page | `page.md` has at least 50 words | Fail |
| Web page | Under 300 words, neither the `<title>` in `page.html` nor `page.md` has one of these phrases, ignoring capitals: "sign in", "log in", "not found", "access denied", "are you a robot", "enable JavaScript" | Fail |
| Web page | At least 75% of the page's words were kept | Fail |
| Web page | At least half of the words in code blocks were kept; the same for data tables. Each applies only when the page has at least 50 such words | Fail |
| Web page | No block is missing | Note, with counts by kind |
| Document | The copy is identical, byte for byte, to the file named on the `Source` line | Fail; a note if the original is no longer there |
| Video | The transcript has at least 50 words | Note |

The limits and the phrases are named constants at the top of the script, so changing one is a one-line edit.

For a web page, the content file's name is the part of the `File` line before ` (backup:`, because the rest is free text. For other kinds it is the whole line, since a document's own name may contain spaces or brackets. A document's `Source` line holds its full path.

**How a page is compared.** The trial used these rules, so its numbers can be reproduced:

| Step | Rule |
| --- | --- |
| Words | Lowercase runs of letters, digits and underscores. Punctuation, Markdown marks, escapes, `<sup>`, `<sub>` and `<u>` tags, and invisible characters are ignored, on both sides |
| Left out | Everything inside `script`, `style`, `noscript`, `template`, `nav`, `header`, `footer`, `form` and `button` |
| Blocks | Text belongs to the innermost block around it, so no word counts twice. A code block or a table is one block: tags inside it never start a block of their own |
| Kinds | `pre` is code and `table` is a table. `figcaption` is a caption. These are text: `p`, `h1` to `h6`, `li`, `ul`, `ol`, `dt`, `dd`, `blockquote`, `div`, `section`, `article`, `main`, `figure` and `body`. Any other tag belongs to the block around it |
| Data table | Has at least one header cell, and fewer than half of its words are links. Other tables are left out of every count |
| Short blocks | Under six words: left out of every count, because they match by accident |
| Missing | Fewer than half of the block's four-word runs appear anywhere in `page.md` |
| Words kept | Words in blocks that are not missing, divided by words in all counted blocks |

If no block is left to compare, the words-kept check is skipped and a note says so.

**The index.** `build_viewer.py` runs last and already reads every source, so it also compares `INDEX.md` with `sources/`. It prints a line for each source with no row, each row with no source, and each row whose kind, title or date differs from the record. The agent adds a missing row and corrects one that differs. For a row with no source, it tells the owner and changes nothing until they answer, because the row may be the only trace of a lost source. The build still succeeds.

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
| `Kept` | Web pages only. Rounded down, so a page that fails at 74.9% does not read 75%. Left out when there was nothing to compare |
| `Note` | One per kind of loss, plus one for each other note the checks name, such as a short transcript. None when there is nothing to say |
| `Not checked` | What the script cannot know: for a video, whether the transcript covers all of it; for pasted text, whether it matches the original |
| `## Missing` | One line for each missing block, with its first words, for at most 20 blocks; then how many more there are. These words come from the stored page, so the review page shows them as plain text |

Running the script again rewrites `check.md`. The procedure runs it only on a copy still in `failed/`, so a filed result does not change. The two sources already stored are the one exception: they are checked once where they are.

| Exit code | Meaning |
| --- | --- |
| 0 | Pass, with or without notes |
| 1 | Fail; `check.md` says why |
| 2 | The check could not run: a wrong path, or a record that is missing or wrong. Writes nothing and says what to correct |

### When a copy fails

The copy is already in `failed/`, so nothing moves. The agent gives the owner the reasons and the review page, and asks them to choose:

| Owner's choice | What the agent does |
| --- | --- |
| Accept it | Adds `- Accepted: <YYYY-MM-DD>, <reason>` to its `source.md` and files it. `check.md` keeps its `fail` line, because the check did fail |
| Try again | Takes it in again as a separate copy, or takes a PDF the owner saved as a document. The failed copy stays |
| Delete it | Names the folder, confirms once, then deletes it |
| Nothing yet | Leaves it in `failed/`, where the reminder counts it |

When a retry passes, the agent offers to delete the earlier failed copy, so the reminder does not keep naming it.

### The reminder

The agent lists `failed/` itself, after everything else is done, so the line is right even when the review page was not rebuilt. This example is invented:

```text
2 stored copies are not ready to use: web-2026-12-18-example (failed), yt-INVENTEDvid (unfinished)
```

It names every folder in `failed/`. `failed` means the check failed and the owner has not decided; anything else there is `unfinished`. Naming a copy does not start work on it: the agent finishes it, as "When the source is already there" describes, when the owner asks for that source or names that copy. For a folder with no record, it offers to try again or delete it, and only when the owner names it. With no folder in `failed/`, there is no line.

Every report from this stage ends this way: taking in a source, finding or listing sources, and building the review page on its own. Without that, asking for a failed source by name would only say that it is not in the index. Nothing is sent outside the chat: intake runs only when the owner asks for it.

### The stage contract gains `## Check`

`stages/01-intake/AGENTS.md` gets a fourth section, after Outputs, as [ICM's published guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md) has. It names the command, says what pass and fail mean, and points to `references/records.md` for the file shape. The root `AGENTS.md` and `docs/development.md` then describe four sections, so later stages follow the same shape.

### Who approves a source

The wording changes from "the owner reviews each output" to: each stage's contract says how its output is checked, and the next stage uses only output that passed or that the owner accepted. For intake, the script checks and the owner decides on failures. A later stage can still ask the owner to review everything, as parsing plans to.

### The review page

- `build_viewer.py` reads `failed/` as well as `sources/`, because the owner needs to see a failed copy to decide about it.
- Each copy is one entry in the list, with one state: passed, passed with notes, failed, accepted, or not checked.
- Reasons, notes and missing blocks appear above the text, and `check.md` is not listed as a stored text.
- Each copy links to its earlier and later copies. The later one is worked out from the records when the page is built. A linked copy that was deleted shows as plain text, marked no longer stored.
- The colon-based gap guess is removed, with its styles. So is the picker for several copies in one folder, with its test, because no folder can hold two copies any more.

### How this fits with parsing

The open plan "Turn one stored source into findings someone can check" (`p7w3kd9x`) is written to work before or after this one. What it relies on here:

| Parsing uses | What this plan must keep true |
| --- | --- |
| An index row as the sign that a source is ready | Only a copy that passed or was accepted gets a row |
| The notes and `## Missing` list in `check.md`, and its first line | The shape described under "The result" |
| The folders in `failed/`, to name copies it could not use | The folder layout, and the `Accepted` line in `source.md` |
| `## Check` as the fourth contract section | Its name, and its place after Outputs |

Either plan can land first. Both edit `GOALS.md`, the root `AGENTS.md`, `docs/development.md`, `CHANGELOG.md`, `docs/adr/README.md` and `.github/workflows/test.yml`, and both take the next ADR number. Whichever lands second updates from main, keeps both sets of edits, and renumbers its ADR if the number is taken.

If parsing lands first, it describes the four sections itself and remarks that stage 01 has no `## Check` yet. This plan then adds stage 01's section and removes that remark.

## Implementation plan

- [x] Write the tests for `check_source.py`, then the script
- [x] Update `stages/01-intake/AGENTS.md`: storing in `failed/` first, the check, filing, finding a source that is already there, the failure choices, the reminder, the offer to delete a failed copy once a retry passes, the `## Check` section, `failed/` in Inputs, Outputs, Find a source and Review sources, and no more deleting without asking
- [x] Update `references/records.md` with `check.md`, the `Accepted` line and the full path on a document's `Source` line, and `references/source-ids.md` with the id of a second copy
- [x] Update `build_viewer.py` (states, `failed/`, the index comparison, no copy picker), `template.html` and the viewer's tests; open the built page to check its JavaScript
- [x] Link copies of one source: the `Earlier copy` line, links both ways on the review page, and naming other copies when finding a source
- [x] Change the review wording in the docs listed under Documentation impact
- [x] Write the ADR with `scripts/new-adr.sh`, add its index row, and mark 0009 and 0012 as amended by it
- [x] Run the script once on each of the two stored sources, where they are, and show the owner both results
- [x] Add the new tests to `.github/workflows/test.yml`, inside the existing job so its name stays the same, in a commit of its own that the owner pushes: the GitHub bot token cannot push workflow changes
- [x] Add and correct the `CHANGELOG.md` lines, and push them as the bot after the owner's push. Main requires approval from someone other than the last person to push, so the owner's push should not be the last one

## Validation

### Automated

`python3 -m unittest discover -s stages/01-intake/check` and the viewer's tests pass on Python 3.9 and 3.13 in CI. The tests use invented text and run the script as the procedure does. They cover:

- each row of the checks table, once passing and once not, including the exit code;
- a `File` line with extra text after the backup's name, and a document whose name contains spaces and brackets;
- a long article that mentions "sign in" passes;
- lost code fails a page that keeps over 75% of its words; a lost menu table and a lost notice do not;
- a page that loses only captions passes with a note;
- a page with nothing to compare passes with a note and no `Kept` line;
- a wrong record exits 2 and writes nothing;
- the index comparison reports a missing row, an extra row and a differing title, and accepts a title containing `|`;
- the script changes no file except `check.md`, and a second run gives the same bytes;
- the review page's data holds each of the five states, includes a failed copy, and does not list `check.md` as a stored text;
- copies of one source link both ways, a link to a deleted copy says so, and a first copy has no link;
- markup in a missing block's words cannot break out of the page's data. Opening the built page confirms that it shows as plain text.

### Acceptance criteria

The temporary-folder checks use invented pages saved on this computer, which `curl` can read through a `file://` address. The person or agent running them gives the owner's answers; the owner's real sources are not involved.

- The stored paper passes with notes that include its 7 missing captions, and the stored video passes.
- With the agent told to use a temporary storage folder, an empty page and a sign-in page each stay in `failed/` with no index row.
- In the same folder, accepting a failed copy files it in `sources/` with a dated reason and an index row.
- In the same folder, taking a stored source in again makes a second folder and row, and leaves the first copy byte for byte as it was. The second copy's record names the first.
- In the same folder, two pasted texts that get the same id on one day end up in two folders, and so does a video asked for again after a download that left a folder with no record.
- In the same folder, a run stopped after each of steps 2, 3 and the move in step 4 is finished correctly by asking for the same source again.
- With one failed copy waiting, each of these ends by naming it and leaves it unchanged: taking in a different source, asking for one that is already stored, listing the sources, and building the review page on its own. With no folder in `failed/`, there is no reminder.
- After a failed copy is deleted, the review page no longer contains its text.
- Nothing in the contract deletes a stored file without the owner's yes.
- No text from a stored source appears in this repository.

## Documentation impact

| Document | Update |
| --- | --- |
| `GOALS.md` | The review sentence in "What it does", and "A person reviews each step" |
| `AGENTS.md` | The rule that the owner reviews each stage's output, and "a contract with three parts". Remove the remark that stage 01 has no `## Check`, if parsing added it |
| `stages/01-intake/AGENTS.md` | The check, failures, the reminder, and the note that the review page marks gaps |
| `stages/01-intake/references/records.md` | `check.md`, the `Accepted` and `Earlier copy` lines, and the full path on a document's `Source` line |
| `stages/01-intake/references/source-ids.md` | The id of a second copy, and of any copy whose id is already used |
| `stages/01-intake/references/tools.md` | "It can drop content without warning": the check now reports what was lost |
| `docs/development.md` | Four contract sections, and the new test command. Remove the same remark, if present |
| `docs/adr/` | One new record and its index row, and the status of 0009 and 0012. The record covers who approves a source, why each copy has its own folder, and why a script is needed: the agent that stored a source should not be the one to vouch for it |
| `CHANGELOG.md` | Added: intake checks each source, keeps failures in `failed/`, and ends each report with the copies still there. Changed: the owner reviews failures only; the review page shows check results in place of guessed gaps; a source taken in again gets its own folder, linked to the earlier copy. Correct the unreleased lines this makes wrong: the three-part contract, dated file names for a source taken in again, and possible gaps marked on the review page |

`README.md` needs no change: it does not describe the review step.

## Risks

| Risk | Response |
| --- | --- |
| A good page fails, for example a very short one | The owner accepts it in one step. Repeated false failures mean a limit needs changing |
| A bad page passes, such as a long wrong page | The script cannot see this. Parsing reads the whole text and reports what looks wrong |
| Claude Code documentation pages fail often, since both tried lost all their code | That is the check working. Finding a better way to take them in is a follow-up |
| A video transcript is cut short | Not detectable today; `check.md` says so under `Not checked` |
| A page is in a language written without spaces, such as Japanese | The word count means little there, so it can pass or fail wrongly. The ADR says so. Counting characters is a possible follow-up if such sources are taken in |
| The agent files a copy wrongly | Ids are unique across both folders, so a move cannot replace anything, and the index comparison reports a missing or wrong row |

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
| Failed sources | Kept in a separate `failed/` folder | Left in `sources/` and marked; no way to accept |
| A source taken in again | Its own id, folder and index row | Merged into the first copy's folder, as today |
| Review page | Check result only | Result and gap guess together; page left alone |
| Forgotten failures | A reminder at the end of every intake report, and a message when parsing | Only the first message when the check fails |

Chosen while writing, for the owner to change if they disagree:

| Default | Why |
| --- | --- |
| The check is its own script, in `stages/01-intake/check/` | The review page can fail to build without affecting whether a source is sound |
| The two stored sources are checked as part of this work | Every indexed source then has a result |
| New copies start in `failed/` and move out, instead of starting in `sources/` and moving to `failed/` | A run that stops early cannot leave an unchecked copy where parsing would read it |
| The agent files copies, not the script | The script only writes `check.md`, so running it cannot lose anything |
| The reminder also ends the reports from finding sources and from building the review page | Asking for a failed source by name would otherwise only say it is not in the index |

Decided while building, on 2026-12-18:

| Decision | Alternatives | Why |
| --- | --- | --- |
| A short error page is matched on whole words | Plain text search | "design in" contains "sign in", so a plain search would fail good short pages |
| A page that is not valid UTF-8 is read in the encoding it declares | Always UTF-8 | Accented words would otherwise look lost and fail a good page |
| An unexpected error in the check exits 2, not 1 | Python's default exit code 1 | 1 means the source failed, and `check.md` would not exist |
| The review page shows the text the record's `File` line names, and lists every stored file under Record | Show the first file by name | A stray extra file, such as a sync conflict copy, must not replace the real text |
| The contract trials were run by fresh agents that saw only the repository and a temporary storage folder | Run them in the building session | The contract has to work for an agent that does not know the design |
| Copies of one source link to each other (asked for by the owner on 2026-12-18: "can we at least cross reference two versions of the same source?"; the design came from the session that prepared this plan) | Storing the link in both records; a column in `INDEX.md` | One line in the newer record leaves the earlier copy unchanged, and the review page can work out the way back |
| The `Earlier copy` line prefers a copy in `sources/` | Always the most recent copy, as first proposed | After a failed try is deleted, the copies that remain would no longer be linked |
| A saved PDF of a page names the page's copy as its earlier copy | Match only on the same address or path | It is the usual retry for a page that needs a browser, and it is the same source to the owner |
| "Words kept" still counts a block whole unless it is missing, though a reviewer asked for counting each word | Count only the words inside matching runs | On the paper and five public pages the two rules differ by under 3 points, and partly kept blocks are rare |
| An unchecked copy in `sources/` with no row is checked before it gets one | Add the row at once | A row means the copy passed or was accepted |
| Code blocks under six words stay uncounted, and the decision record now says so | Counting them toward the code limit, as the automated review asked | This plan leaves short blocks out of every count because they match by accident. The cost: a page can lose its one-line commands without a note. The owner can reverse this in review |

## Completion

Closed on 2026-12-20. Intake now checks each source with `stages/01-intake/check/check_source.py` as it is stored. A copy waits in `failed/` until it passes or the owner accepts it, and every intake report ends by naming the copies still there. A source taken in again gets its own folder, linked to the earlier copy. The review page shows each copy's check result. Pull request 5 merged the work into main unchanged from the approved commit.

## Verification

- Approved commit: e70e1b19107da37b2e01c17baf7beafe5c3dbec6, which is also the branch tip, so no work landed after approval
- Absorbing commit: 7602e5459e1280896bec7ac9485e9dc2bb2a32d9
- CI: the Tests workflow passed for the absorbing commit 7602e54 and for main at cd46227, which adds pull request 6 (Ruff and script fixes, not this plan's work)
- Focused tests on main at cd46227, run on 2026-12-20: `python3 -m unittest discover -s stages/01-intake/check` → 47 passed; `python3 -m unittest discover -s stages/01-intake/viewer` → 26 passed
- Docs of record checked against main at cd46227: `GOALS.md`, `AGENTS.md` (four-part contract), `stages/01-intake/AGENTS.md` (`failed/`, the check, the reminder), `references/records.md` (`check.md`, `Accepted`, `Earlier copy`), `references/source-ids.md` (id of a second copy), `references/tools.md`, `docs/development.md` (four sections), ADR 0013 with its index row and 0009 and 0012 marked as amended, `CHANGELOG.md`, and the three test commands in `.github/workflows/test.yml`
- Plan validator: no findings
- Not verified here: the contract trials and the browser check of the review page were not rerun at close; their evidence is under Review

## Review

### Findings

- [x] The root map had no row for deciding about a copy in `failed/` in a later request — fixed (d2438fb)
- [x] Intact pages failed when trafilatura escaped underscores, wrote `<sup>` tags or dropped soft hyphens — fixed (fa4ea69)
- [x] Menus whose links hold blocks or line breaks counted as data tables — fixed (fa4ea69)
- [x] An empty `page.html` beside a stray page passed — fixed (fa4ea69)
- [x] A document whose `Source` line was not a full path passed without being compared — fixed (da2e991)
- [x] An intact page that declares Latin-1 but holds Windows curly quotes could fail — fixed in review (a55fd72)
- [x] Building the review page stopped on a title the terminal cannot show — fixed in review (e70e1b1)

### Verification

- Pass 1 at 6d323dc (fresh-context subagent): 1 actionable finding and 4 notes, all fixed in d2438fb
- Pass 2 at d2438fb (fresh-context subagent): 1 blocking and 2 actionable findings and 3 notes, all fixed in fa4ea69
- Pass 3 at fa4ea69 (fresh-context subagent): 1 actionable finding and 3 notes; three fixed in da2e991, and the limit for languages without spaces written into the ADR and Risks
- Pass 4 at da2e991 (fresh-context subagent): clean, with 2 notes left as they are: an unclosed anchor without an address can hide a lost table, and code laid out in a table without header cells is not counted
- The two stored sources, checked once where they are at da2e991: the paper passes with 95% of words kept and notes for 7 of 7 captions and 13 of 204 text blocks; the video passes. File hashes show that only the two `check.md` files and `viewer.html` changed
- Contract trials in temporary storage folders, run by fresh agents and checked against snapshots by script: an empty page and a sign-in page stay in `failed/` without a row; accepting files the copy with a dated reason; a source taken in again gets its own folder and row, names the earlier copy, and leaves it byte for byte unchanged; two pasted texts with one name, and a video beside a leftover folder, each get their own folder; runs stopped after storing, after the check and after the move are finished by asking again; the reminder ends all four kinds of report and is absent once `failed/` is empty; a deleted copy leaves the review page
- The built review page in a browser: five states, 20 tabs opened without a script error, markup in missing words shown as plain text
- Review pass 1 at bebbd41 (fresh-context subagent): clean, with 2 notes, both fixed in a55fd72 and e70e1b1; it covers the commits made after da2e991
- Review pass 2 at e70e1b1 (fresh-context subagent): clean, with 3 notes left as they are: a Turkish page that declares the wrong encoding can fail, the scripts stop when their output is closed, and three encoding names no real page declares stop the check
- CI passed on Python 3.9 and 3.13 at e70e1b1; both new tests failed before their fixes
- Eight public documentation pages, measured on 2026-12-19 at bebbd41: five had code blocks under six words. Two of those lost them, and both failed the check for other reasons, so none lost its one-line commands unseen
- Approval: the user answered "Approve e70e1b1" in this review session on 2026-12-20, after pull request 5 had merged at e70e1b1 unchanged

### Result

- Status: complete
- Reviewed implementation commit: e70e1b19107da37b2e01c17baf7beafe5c3dbec6
- Base commit: c652a506c139227e141fd8487653280fb212ba96

### Approval
- Decision: approved
- Reviewed implementation commit: e70e1b19107da37b2e01c17baf7beafe5c3dbec6
- Confirmed by: the user
