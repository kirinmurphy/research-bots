# 0026. Keep the coverage check's file with a script and fail it only for a late claim

- Status: Accepted
- Date: 2026-12-29
- Amends: [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) (when the check passes, and who writes its file)

## Context

[0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) fails a check whose third pass changed anything at all. The first seven checks run under the current rules all ended in `fail`. In five, pass 3 still added a claim. In the other two it only corrected the wording or quotes of claims already there. A verdict that is always `fail` tells the owner nothing about which list of claims may be incomplete.

The agent also wrote the check file by hand: its name, its first line, its pass count, and an outcome at the end of each suggestion. Both sessions that ran those checks wrote throwaway scripts to do it.

## Options considered

What the verdict means:

- **Any change in pass 3 fails (as before)**: always `fail` in practice.
- **More passes**: each costs about 90,000 tokens, and pass 3 already finds little.
- **Fail only when pass 3 added or dropped a claim (chosen)**: that is when the list itself was still moving. A corrected claim is named beside `pass`, because no reader has read the correction.

Who writes the file:

- **The agent, by hand**: every run repeats the same edits, and nothing notices a wrong count or an outcome that is not true.
- **A script (chosen)**: each step has one right answer once the outcomes are known.

## Decision

- `stages/02-parsing/coverage-check/update_check.py` creates the check file, prints each fresh reader's prompt, records the outcomes, and opens the next pass or writes the verdict. The fresh reader still writes its own pass, and judging a suggestion stays with the parsing agent.
- A check whose third pass only narrowed claims or added quotes ends with `pass: no reader has read pass 3's corrections to claims <n>`. One that added or dropped a claim ends with `fail`. Passes 1 and 2 go on after any change, as before.
- The script refuses an outcome that names a claim the findings do not have, or one dropped that is still there.

## Consequences

- A `fail` now says that the list of claims may be incomplete. Anything that reads the verdict must look at how the first line starts, because `pass` can have a note after it.
- Finished check files keep the verdict they were given. The rule they were judged by is the one at the commit on their `Procedure` line.
- The script reads the reader's section strictly, one line for each suggestion, so a change to that format must change both.

## Links

- `stages/02-parsing/CONTEXT.md` (Coverage check): the loop
- `stages/02-parsing/references/findings.md` (The check file): the record's format
