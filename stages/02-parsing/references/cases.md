# Unusual cases in parsing

What to do when a request is not the plain case: one indexed source, never parsed, whose stored text is all there.

## Choosing the source

| What you find | What to do |
| --- | --- |
| The request matches one row of `<subject folder>/01-intake/INDEX.md` | Parse that source |
| It matches several rows, such as a video taken in again under its own id | Parse the newest, by `Taken in` and then by id, unless the owner names another. Tell the owner which copy was read, and whether another copy already has findings. Each id has its own findings |
| It matches no row, but a folder in `<subject folder>/01-intake/failed/` | If its `check.md` starts with `fail` and its `source.md` has no `Accepted` line, give the reason from `check.md` and say that intake can accept it, try again or delete it. Otherwise say that intake has not finished with it, and to ask intake for that source again. If another copy of the same source has a row, its `Earlier copy` line or the same URL or video id shows it: name it as one that can be parsed. Write nothing |
| It matches nothing | Say so and stop |

A row in intake's `INDEX.md` is the only mark that a source is ready. Look for no other, and parse only sources the owner names, one or several. A copy in `failed/` never stops an indexed copy of the same source from being parsed.

## Findings already there

Look in `<subject folder>/02-parsing/findings/<source id>/`, not only in the index. Count only the files whose names start with `findings`; `check` and `recheck` files belong to them. `findings.md` is the first file; a dated one is later by its date, then by its `-2`, `-3`.

| What you find | What to do |
| --- | --- |
| A row naming the newest file there, and the owner did not ask to parse again | Say so, give the path the row names, and stop. When its `Parsed` cell ends with ` (rejected)`, say that the owner rejected those findings, and offer to parse the source again. When the newest check of that file starts with `fail: pass`, say too that it stopped partway, and ask whether to finish it, as "Finishing a run that stopped" says. Any older file is an earlier parse: leave it alone |
| Files, but no row for the source, or a file newer than the one the row names | The newest is left from a run that stopped early. Tell the owner, and never write over it. Ask whether to finish it, as "Finishing a run that stopped" says, or parse again |
| The owner asked to parse again | Write a new file, as "Parsing a source again" says |

## Finishing a run that stopped

When the owner wants the newest findings file finished, read the source as step 4 of Process says, then run the quote check on the file and correct what fails. Then look at the newest check file whose `Findings` line names it, and carry on:

| What the check file shows | Carry on by |
| --- | --- |
| There is no check file | Starting the coverage check at pass 1 |
| `fail: pass <n> not yet answered`, and that pass has a suggestion without an outcome | Answering those suggestions, then going on with the loop. First look in the findings for a claim already added for one, so that it is not added twice |
| The same line, and no section for that pass, or only its heading | Starting that pass again with a new reader. Remove a heading left without suggestions first. The pass counts once, so leave `Passes` as it is |
| The same line, and that pass says `Nothing to add.` or has an outcome on every suggestion | Going on from the quote check in the loop. The pass changed the findings if any outcome is not `Turned down` |
| `pass`, or any other `fail:` | Nothing more: the loop has ended |

Then add or update the index row and report, as Process says; for a file that is not the newest, treat the row as step 3 of "Checking findings already there" says. Leave the findings file's `Parsed` and `Procedure` lines as the first run wrote them, and give the row that `Parsed` date, keeping a ` (rejected)` mark only when the row already named this file: a mark on an earlier file's row does not carry over. The report's counts cover the whole check, not only what this run did.

## No way to start a fresh reader

When your tool can start neither a subagent nor a new session, stop after opening the pass. Give the owner the prompt from `references/coverage-check.md`, filled in, and ask them to paste it into a new session, in this tool or another, and to say when the pass is written. Then answer it.

If the owner declines or cannot, set the check file's first line to `fail: no fresh reader could be run`, and take the pass that did not run off its `Passes` line. The loop has ended: go on to the index row and the report. A pass you do yourself does not count.

## When the third pass still changed the findings

The loop ends with a `fail` line all the same. Never start a fourth pass. Go on to the index row, and say in the report that the last changes were not read by a fresh reader. The owner may ask for another check, which is a new check file with its own three passes.

## Checking findings already there

When the owner asks to check findings that are already there, such as ones parsed before this check existed, that request also allows you to correct that file. Use the file the index row names, or the newest findings file when there is no row, unless they name another. If its newest check file starts with `fail: pass`, a run stopped partway: finish that one instead, as "Finishing a run that stopped" says.

1. Run the quote check on the findings file. If it fails, tell the owner and correct it as "When a quote fails" says.
2. Run the Coverage check loop in `stages/02-parsing/CONTEXT.md`, writing a new check file named as "The check file" in `references/findings.md` says. Never change an earlier check file.
3. If the index row names this file, update its `Claims` when the count changed. If it names another file, leave it alone and say so in the report. If the source has no row, add one, dated by the findings file's `Parsed` line. Then report as Process says.

Findings written under older rules can draw suggestions those rules never asked for. Answer them by today's rules.

## Parsing a source again

Only when the owner asks. Write `findings-<YYYY-MM-DD>.md` beside the earlier file, with `-2`, `-3` added if that name is taken, as intake names copies. Number its claims from 1. Once its quotes pass and its coverage check has ended, change the row's `Findings`, `Claims` and `Parsed` to the new file. The new file gets its own check file. Never change the earlier findings or their check file. Writing the new date in `Parsed` also removes a ` (rejected)` mark. The owner can ask to point the row back to an earlier file, which accepts that file, so its row carries no mark either.

Corrections from the owner's review are different: make them in a temporary copy, as Process in `stages/02-parsing/CONTEXT.md` says, and keep the claim numbers. Then, if the index row names this file, update its `Claims` when the count changed; if it names another, leave it alone and say so.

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
