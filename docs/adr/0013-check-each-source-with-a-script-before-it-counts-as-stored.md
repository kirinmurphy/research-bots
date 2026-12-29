# 0013. Check each source with a script before it counts as stored

- Status: Accepted
- Date: 2026-12-18
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (who approves a stage's output, and the sections of a contract) and [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) (the review page shows check results, not guessed gaps)

## Context

[0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) had the owner review every stage's output before the next stage used it. For intake that cost time and caught little: nothing in an extracted text shows that something is missing. The failures that matter are mostly ones a script can see, such as an empty file, a sign-in page stored in place of the article, or a page whose code is all gone.

The rules were tried on 21 pages. Two documentation pages lost every code block and data table and still kept over 75% of their words, so one overall share is not enough. Menus and notices built as tables were lost too, without being content.

[0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) allows a script only where a procedure cannot meet a need. Here the need is an independent answer: the agent that stored a source should not be the one to vouch for it, and it would have to compare two long files word by word.

## Options considered

Who approves a source:

- **The owner reads everything** (0009): slow, and a loss does not show in the text.
- **The agent judges its own work**: no code, but nothing independent, and the answer varies.
- **A script checks, the owner decides on failures (chosen)**: the same file always gets the same answer.

Where a failed copy goes:

- **In `sources/`, marked as failed**: one folder, but every later stage must remember to look at the mark.
- **In `failed/`, where every new copy also starts (chosen)**: a run that stops early cannot leave an unchecked copy where a later stage reads.

A source taken in again:

- **Dated files in the first copy's folder** (before): one record and one result would have to describe several copies.
- **Its own id, folder, record, result and index row (chosen)**: filing or deleting one copy cannot touch another.

## Decision

- `stages/01-intake/check/check_source.py` checks each new copy and writes `check.md` beside it: `pass`, or `fail:` with the reasons, then notes on small losses. It uses only the Python standard library and never goes online.
- A web page fails when under 75% of its words were kept, or under half of its code or its data tables. The code and table limits each apply from 50 such words; a smaller loss is a note. A data table has header cells, and fewer than half of its words are links. The limits are constants at the top of the script.
- New copies are stored in `<storage>/01-intake/failed/`. The agent moves one to `sources/` and adds its index row only when it passed or the owner accepted it. The script moves nothing, so running it cannot lose anything.
- Each copy has its own id and folder. A later copy's record names an earlier one, filed if there is one, on an `Earlier copy` line; the earlier record is never edited. The review page works out the link back, so nothing is stored twice.
- Every stage contract gains a fourth section, `## Check`, after Outputs, as [ICM's guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md) has. It says how the stage's output is checked. The next stage uses only output that passed or that the owner accepted; a stage can still ask the owner to review everything.
- The review page shows each copy's check result. Its guess at gaps, a line ending in a colon with nothing after it, is gone.

## Consequences

- An index row means a source is ready to use. Anything that adds a row must keep that true.
- Later stages can rely on the first line of `check.md`, its notes, and its `## Missing` list. Changing that shape changes what they read.
- A pass does not promise a word-for-word match. A long wrong page, or a transcript that stops early, still passes.
- Two kinds of loss do not show. Blocks under six words are left out of every count, because such short text matches by accident, so a page can lose its one-line commands without a note. A block counts as kept when at least half of its four-word runs are found, so part of a long paragraph can be lost.
- The comparison counts words separated by spaces. For a page in a language written without them, such as Japanese or Chinese, the share of words kept means little, and the copy can pass or fail wrongly.
- No page in the trial fell below 75% of words kept, so that limit is a starting value. Repeated false failures mean a limit needs changing.
- Failed copies stay until the owner decides, so every intake report ends by naming them.

## Links

- `stages/01-intake/CONTEXT.md`: filing, failures, and `## Check`
- `stages/01-intake/references/records.md`: the shape of `check.md`
