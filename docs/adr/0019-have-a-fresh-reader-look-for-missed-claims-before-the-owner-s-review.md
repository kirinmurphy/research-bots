# 0019. Have a fresh reader look for missed claims before the owner's review

- Status: Accepted; amended by [0026](0026-keep-the-coverage-check-s-file-with-a-script-and-fail-it-only-for-a-late-claim.md)
- Date: 2026-12-25
- Amends: [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) (what is checked before the owner's review, and what parsing writes)

## Context

[0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) has a script prove that every quote is in the source. Nothing but the owner checked what the parsing agent left out, and a claim it never wrote down is invisible unless the owner rereads the whole source.

This happens. Two agents parsed the stored web page again without seeing the 18 claims the owner had accepted. Each took 20, the most the rules allow, and both missed the same three accepted ones. A run that has already taken 20 also has no room for a claim found later.

Choosing claims is judgment, so a script cannot check it.

## Options considered

Who looks for missed claims:

- **The parsing agent, rereading its own work**: shares its own blind spots.
- **A script**: cannot judge which claims matter.
- **The owner alone**: has to reread every source in full.
- **A fresh reader, a subagent or new session with none of the parsing agent's context (chosen)**.

How long it goes on:

- **One pass**: cheapest, but nothing reads the changes it causes.
- **Five passes**: each rereads the whole source, for a smaller return each time.
- **Until a pass changes nothing, at most three (chosen)**.

Room for what it finds:

- **Keep 20 claims as a hard limit**: a real miss could have no way in.
- **Let the check's claims go past 20 (chosen)**: the limit stays for the first draft.

## Decision

- Between the quote check and the index row, parsing runs a coverage check. A fresh reader reads the whole source, the findings and the subject file's scope, and lists claims that were missed and claims that say more than their quotes do. The parsing agent adds, corrects or turns down each one, then runs the quote check again.
- The loop ends when a pass changes nothing, or after three passes.
- The reader never edits the findings and never suggests cutting a claim as not worth keeping. Worth is the owner's judgment, and suggestions to add and to cut could undo each other forever.
- The reader suggests only claims as significant as those already taken. The parsing agent may turn one down for being less significant, never because of how many there are.
- Each check is recorded beside the findings, in `check.md` or a dated name, with the first line `pass` or `fail: <why>`. Each suggestion's line there ends with its outcome, and a reason for turning one down is kept nowhere else.
- The index row is added when the loop ends, whatever its verdict. The owner's review stays the last check.
- This is one more difference from [ICM's guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md), which gives a stage exactly one check: `## Check` is still the owner alone, but two Process steps now check the work first.

## Consequences

- The owner starts from a list of what a second reader raised, reasons for turning suggestions down included.
- Every pass rereads the whole source, the findings and the rules, so three passes cost many times one read of the source, besides whatever the agent tool loads for each reader. In the trials, three passes took about 147,000 tokens on a long web page and 67,000 on a short transcript, without that load, and neither reached a pass that changed nothing.
- `pass` means the last pass changed nothing, not that nothing is missing or that the reader agreed with every answer.
- An agent tool that can start neither a subagent nor a new session hands the owner a prompt to paste. If nobody can run it, the check ends with a `fail` line and the findings still go to review.
- Findings can hold more than 20 claims, so later stages must not count on that limit.
- Anything that lists a source's findings must count only the files whose names start with `findings`.

## Links

- `stages/02-parsing/CONTEXT.md` (Coverage check): the loop
- `stages/02-parsing/references/coverage-check.md`: the fresh reader's contract
- `stages/02-parsing/references/findings.md` (The check file): the record's format
