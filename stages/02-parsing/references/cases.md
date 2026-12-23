# Unusual cases in parsing

What to do when a request is not the plain case: one indexed source, never parsed, whose stored text is all there.

## Choosing the source

| What you find | What to do |
| --- | --- |
| The request matches one row of `<subject folder>/01-intake/INDEX.md` | Parse that source |
| It matches several rows, such as a video taken in again under its own id | Parse the newest, by `Taken in` and then by id, unless the owner names another. Tell the owner which copy was read, and whether another copy already has findings. Each id has its own findings |
| It matches no row, but a folder in `<subject folder>/01-intake/failed/` | If its `check.md` starts with `fail` and its `source.md` has no `Accepted` line, give the reason from `check.md` and say that intake can accept it, try again or delete it. Otherwise say that intake has not finished with it, and to ask intake for that source again. If another copy of the same source has a row, its `Earlier copy` line or the same URL or video id shows it: name it as one that can be parsed. Write nothing |
| It matches nothing | Say so and stop |

A row in intake's `INDEX.md` is the only mark that a source is ready. Look for no other, and parse only a source the owner names. A copy in `failed/` never stops an indexed copy of the same source from being parsed.

## Findings already there

Look in `<subject folder>/02-parsing/findings/<source id>/`, not only in the index. `findings.md` is the first file; a dated one is later by its date, then by its `-2`, `-3`.

| What you find | What to do |
| --- | --- |
| A row naming the newest file there, and the owner did not ask to parse again | Say so, give the path the row names, and stop. Any older file is an earlier parse: leave it alone |
| Files, but no row for the source, or a file newer than the one the row names | The newest is left from a run that stopped early. Tell the owner, and never write over it. Ask whether to check its quotes and point the row at it, or parse again |
| The owner asked to parse again | Write a new file, as "Parsing a source again" says |

## Parsing a source again

Only when the owner asks. Write `findings-<YYYY-MM-DD>.md` beside the earlier file, with `-2`, `-3` added if that name is taken, as intake names copies. Number its claims from 1. Once its quotes pass, change the row's `Findings`, `Claims` and `Parsed` to the new file. Never change the earlier file. The owner can ask to point the row back.

Corrections from the owner's review are different: make them in the findings file under review, keep its claim numbers, and run the quote check again. Then update the row's `Claims` if the count changed.

## What the stored text lost

- If the source has a `check.md`, read it before the text. Its notes and `## Missing` list say what the stored text has lost. Never quote from it: its words are only the first words of each lost block.
- If its first line starts with `fail`, the owner accepted the copy anyway, with the reason on the `Accepted` line of `source.md`. Parse it, and repeat that reason in the report.
- With no `check.md`, carry on.
- If `check.md` lists a loss that affects a claim, or the text introduces an example, table or list that is not there, say so in the report. Write `Evidence offered` as the field rule says. Do not fill the gap from `page.html`, from `check.md` or from memory.

## When a file cannot be used

| What you find | What to do |
| --- | --- |
| The `File` line of `source.md` names a file that is not `.md` or `.txt`, such as a PDF | Say so and stop. Parsing reads only text |
| The file it names is not in the folder | Say so and stop |
| Reading the whole text, no claim is left once the subject file's `## What it covers` and `## What to skip` are both applied | Tell the owner why and stop. Write no findings file and no row |

## When a quote fails

The check lists each quote it could not find once. For each one:

- **Not found:** copy the words again from the stored file. If the claim has no words in the file that make it, drop the claim.
- **Found more than once:** add the sentence before or after it, on the same line, until it is found once.
- **Any other line:** correct the heading or field the line names.

Run the check again until it passes. If dropping claims would leave none, stop and tell the owner. Keep the file, and add or change no row. If a row already names this file, ask the owner what it should name.
