# Unusual cases in parsing

What to do when a request is not the plain case: one indexed source, never parsed, whose stored text is all there.

## Choosing the source

| What you find | What to do |
| --- | --- |
| The request matches one row of `<storage>/01-intake/INDEX.md` | Parse that source |
| It matches several rows, such as a video taken in again under its own id | Parse the newest, by `Taken in` and then by id, unless the owner names another. Tell the owner which copy was read, and whether another copy already has findings. Each id has its own findings |
| It matches no row, but a folder in `<storage>/01-intake/failed/` | If its `check.md` starts with `fail` and its `source.md` has no `Accepted` line, give the reason from `check.md` and say that intake can accept it, try again or delete it. Otherwise say that intake has not finished with it, and to ask intake for that source again. If another copy of the same source has a row, its `Earlier copy` line or the same URL or video id shows it: name it as one that can be parsed. Write nothing |
| It matches nothing | Say so and stop |

A row in intake's `INDEX.md` is the only mark that a source is ready. Look for no other, and parse only sources the owner names, one or several. A copy in `failed/` never stops an indexed copy of the same source from being parsed.

## All the new ones

A source is new when it has a row in intake's `INDEX.md` and no subject has a row for it, even one marked ` (rejected)`. Read `02-parsing/INDEX.md` in every subject folder, which step 2 of "Find the subject folder" in `setup/AGENTS.md` finds.

Before starting, give the owner two lists. Show each source's id and title, with the `Notes` line of its `source.md` when it has one, which may name the subject it was taken in for:

- **To parse now:** every new source, except one whose `Notes` line names only a subject you are not parsing for, even one that does not exist yet.
- **Set apart:** those new sources, and the ones already parsed for some subject but not for every one you are parsing for. Name that subject for each. Parse one of these only when the owner names it.

When the owner names several subjects, make the lists once, before parsing for the first, and parse every source on the first list for each of them. When the first list is empty, say so, give the second and stop.

## Findings already there

Look in `<subject folder>/02-parsing/findings/<source id>/`, not only in the index. Count only the files whose names start with `findings`; `check` and `recheck` files belong to them. `findings.md` is the first file; a dated one is later by its date, then by its `-2`, `-3`.

| What you find | What to do |
| --- | --- |
| A row naming the newest file there, and the owner did not ask to parse again | Say so, give the path the row names, and stop. When its `Parsed` cell ends with ` (rejected)`, say that the owner rejected those findings, and offer to parse the source again. When the newest check of that file starts with `fail: pass`, say too that it stopped partway, and ask whether to finish it, as "Finishing a run that stopped" says. Any older file is an earlier parse: leave it alone |
| Files, but no row for the source, or a file newer than the one the row names | The newest is left from a run that stopped early. Tell the owner, and never write over it. Ask whether to finish it, as "Finishing a run that stopped" says, or parse again |
| The owner asked to parse again | Write a new file, as "Parsing a source again" says |

## Finishing a run that stopped

When the owner wants the newest findings file finished, read the source as step 4 of Process says, then run the quote check on the file and correct what fails; for a file that has `Evidence offered`, "Older findings" under "When a quote fails" says how. Then look at the newest check file whose `Findings` line names it, and carry on:

| What the check file shows | Carry on by |
| --- | --- |
| There is no check file | Starting the coverage check at pass 1 |
| `fail: pass <n> not yet answered`, and that pass has a suggestion without an outcome | Answering those suggestions, then going on with the loop. First look in the findings for a claim already added for one, so that it is not added twice |
| The same line, and no section for that pass, or only its heading | Starting that pass again with a new reader. Remove a heading left without suggestions first. The pass counts once, so leave `Passes` as it is |
| The same line, and that pass says `Nothing to add.` or has an outcome on every suggestion | Going on from the quote check in the loop, then its last step |
| A first line that starts with `pass`, or any other `fail:` | Nothing more: the loop has ended |

Then do steps 8 and 9 of Process; for a file that is not the newest, leave out `--replace`. Leave the findings file's `Parsed` and `Procedure` lines as the first run wrote them. The report's counts cover the whole check, not only what this run did.

## When the third pass still changed the findings

The loop ends all the same, with `fail` when that pass added or dropped a claim. Never start a fourth pass. Go on to the index row, and say in the report that the last changes were not read by a fresh reader. The owner may ask for another check, which is a new check file with its own three passes.

## Checking findings already there

When the owner asks to check findings that are already there, such as ones parsed before this check existed, that request also allows you to correct that file. Use the file the index row names, or the newest findings file when there is no row, unless they name another. If its newest check file starts with `fail: pass`, a run stopped partway: finish that one instead, as "Finishing a run that stopped" says.

1. Run the quote check on the findings file, with `--older` when it has `Evidence offered`. If it fails, tell the owner and correct it as "When a quote fails" says.
2. Run the Coverage check loop in `stages/02-parsing/CONTEXT.md`, adding `--again` to its `start` command when these findings already have a check file. Never change an earlier check file.
3. Do steps 8 and 9 of Process, without `--replace`: a row that names another file stays as it is.

Findings written under older rules can draw suggestions those rules never asked for. Answer them by today's rules, but write any change in the file's own fields, as "Older findings" under "When a quote fails" says.

## Parsing a source again

Only when the owner asks. Write `findings-<YYYY-MM-DD>.md` beside the earlier file, with `-2`, `-3` added if that name is taken, as intake names copies. Number its claims from 1. Once its quotes pass and its coverage check has ended, do step 8 with `--replace`, which also removes a ` (rejected)` mark. The new file gets its own check file. Never change the earlier findings or their check file. The owner can ask to point the row back to an earlier file: do the same with that file, which accepts it.

Corrections from the owner's review are different: make them in a temporary copy, as Process in `stages/02-parsing/CONTEXT.md` says, and keep the claim numbers.

## When a file cannot be used

| What you find | What to do |
| --- | --- |
| The `File` line of `source.md` names a file that is not `.md` or `.txt`, such as a PDF | Say so and stop. Parsing reads only text |
| The file it names is not in the folder | Say so and stop |
| Reading the whole text, no claim is left once the subject file's `## What it covers`, its `## What to skip` and the test in "What to take" in `references/findings.md` are all applied | Tell the owner why and stop. Write no findings file and no row |

## When a quote fails

The check lists each quote it could not find once. For each one:

- **Not found:** copy the words again from the stored file. If the claim has no words in the file that make it, drop the claim.
- **Found more than once:** add the sentence before or after it, on the same line, until it is found once.
- **Any other line:** correct the heading or field the line names.

**Older findings.** Findings written before `Basis` have `Evidence offered` in its place, and keep that shape. When the owner asks to correct, check or finish such a file, run the quote check with `--older` before the two paths, and give any claim you add `Evidence offered`: what the source gives to support the claim, or `none`. Add none of the newer fields. Never use `--older` on findings this run parsed; a temporary copy made to correct an older file is allowed.

Run the check again until it passes. If dropping claims would leave none, stop and tell the owner. Keep the file, and add or change no row. If a row already names this file, ask the owner what it should name.
