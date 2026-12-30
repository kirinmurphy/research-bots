# 0016. Parse each source into one findings file whose quotes are their own pointers

- Status: Accepted; amended by [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md), [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) and [0030](0030-record-the-evidence-behind-each-claim-instead-of-scoring-its-speaker.md)
- Date: 2026-12-21

## Context

Intake stores sources; nothing yet turns them into something a later stage can rank or research. [GOALS.md](../../GOALS.md) sets the bar for parsing: claims stay apart from evidence, and every quote can be traced back to a stored source.

The two sources in storage on 2026-12-18 shaped how a quote can point to its place. The video transcript is one line with no timestamps, so a line number says nothing. A web page's lines move when it is taken in again. Full sentences, though, almost never repeat: 2 of 518 in the page and none of 104 in the transcript, leaving out sentences under six words.

The agent that writes the findings is the one that may misquote, so it cannot vouch for its own quotes. A person checking each one by hand would be slow. [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) allows a script for a need like this.

## Options considered

The output:

- **Separate files for claims, quotes and questions**: each is simple, but a reader joins them by number to see a claim beside its quote.
- **A YAML data file**: easy for a script, hard for a person to review.
- **One Markdown findings file per source, plus an index (chosen)**: the owner reads a claim and its quote together; a later stage reads one file named by the index.

How a quote points to its place:

- **Character positions or line numbers**: break when the stored file is taken in again, and a transcript has one line.
- **The quote's exact words, found exactly once, with the section heading when there is one (chosen)**: nothing has to be kept in step, and a search lands on the one place.

Who checks the quotes:

- **The agent**: not independent.
- **The owner, by spot check**: slow, and misses what it does not sample.
- **A script (chosen)**: the same file always gets the same answer.

Parsing a source again:

- **Replace the old file**: loses findings the owner may have reviewed.
- **Never parse again**: blocks fixing a poor first run.
- **Keep both, the new one dated, and point the index row at it (chosen)**.

## Decision

- Stage 02 writes `<storage>/02-parsing/findings/<source id>/findings.md`: a summary, numbered claims and open questions. Each claim has one or more quotes, a kind, the evidence the source offers and `Status: unverified`. `<storage>/02-parsing/INDEX.md` has one row per source, naming the file later stages read.
- A quote is its own pointer: it must appear exactly once in the stored file named on the findings file's `File` line. When a sentence repeats, the agent quotes the one beside it too.
- `stages/02-parsing/quote-check/check_quotes.py` checks every quote before the owner sees the file. It treats runs of whitespace as one space and curly quote marks as straight ones; capitals, punctuation and words must match, and a match may not start or end inside a word. It also refuses any line under `## Claims` that is not a claim heading or field, so a misspelling cannot hide a quote. It uses only the Python standard library, reads both files only, and never goes online.
- The index row is added only after the check passes. The stage's `## Check` is the owner reading each claim beside its quote.
- Two more differences from [ICM's guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md), beside those [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) records: the contract is about as long as intake's rather than 200 to 500 tokens, and parsing reads a whole source in one step, though the stored web page alone is about 72,000 characters, so that no claim is missed or taken out of context.

## Consequences

- A pass shows that the source says the words, not that the quote supports the claim or that the claim is true. The owner judges the first; research, stage 04, the second.
- An index row means the quotes passed, not that the owner approved the findings.
- The comparison must stay the same for every later reader: a viewer that highlights a quote has to match it the way the script does.
- A claim number never changes once written, so other files can refer to `<source id>` claim `<n>`.
- Reading a whole long source needs a model with a large enough context. A source too long for one would need a new decision.
- The format was settled before any real findings were written. The trials on the two stored sources ran before this record merged and changed none of its decisions; a change now needs a new record.

## Links

- `stages/02-parsing/CONTEXT.md`: the contract
- `stages/02-parsing/references/findings.md`: the findings file and index
- `stages/02-parsing/references/cases.md`: unusual cases
- [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md): the intake check this stage reads
