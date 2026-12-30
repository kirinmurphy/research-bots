---
id: jpvg4qad
next_action: The count is done, 6% flagged against 32% before, and the recommendation is to keep the instruction; decide whether to keep it, then run /plan-close on this plan.
blocked_by: []
depends_on: []
related: [ayjubbfg, 6jd0wyp9, 2ipfjk5n, u0qhrwmp]
reviewed_commit: 0426e82aeaa5309cae9523a22a078e924df34f88
worktree: compassionate-neumann-b38a8a
case_study: skip
---

# Write claims that their quotes already support, before a fresh reader sees them

## Summary

Parsing turns a stored source into numbered claims, each with exact quotes. In the seven files checked so far, a fresh reader's first pass found that 34 of 112 first-draft claims (30%) said more than their quotes. This plan adds one instruction: before saving, the parsing agent rereads each claim against its own quotes, then adds a quote, narrows the claim or drops it. After the change merges, the first passes on the next five sources show whether it helped, and the owner keeps or removes it.

The gain to expect is more accurate claims, not cheaper checks. See "What this will not save".

## Terms

| Term | Meaning here |
| --- | --- |
| Parsing agent | The agent that reads a source and writes its findings file |
| First draft | The claims in a findings file before any fresh reader has read it |
| Fresh reader | A subagent or new session that rereads the source and lists missed claims and unsupported ones (`stages/02-parsing/references/coverage-check.md`). One reading is a pass; a check has at most three |
| Unsupported claim | A claim that says more than its quotes: a hedge or limit dropped, or a detail the quotes do not hold. It may still be true of the source |
| Check file | `check.md` beside a findings file: each suggestion, and what the parsing agent did about it |
| Flagged claim | A claim that pass 1 lists under `### Unsupported`, unless the parsing agent turned the suggestion down |
| `<subject folder>` | `<storage>/programming/`, the owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |

## Current state

Parsing already has the rule: "A claim says no more than its quote does" (`stages/02-parsing/references/findings.md`, What to take). No step asks the agent to check its draft against it. The quote check proves only that the quotes are real, so the first test of the rule is the fresh reader.

### How common the problem is

Counted on 2026-12-29 from every check file in storage: seven sources, three passes each. The parsing agent and every reader were `claude-opus-5-6`.

| Suggestions | Count | What the parsing agent did |
| --- | --- | --- |
| Missed claims | 74 (55%) | Added 67 as new claims, put 1 into an existing claim, turned 6 down |
| Unsupported claims | 61 (45%) | Corrected all 61; dropped none, turned none down |
| **All** | **135** | |

The 61 corrections:

| Correction | Count |
| --- | --- |
| Added a quote only | 41 |
| Narrowed the claim only | 10 |
| Did both | 10 |

- **Most of these claims were short of a quote, not wrong.** In 51 of 61 the parsing agent added a quote, usually a sentence the reader had found elsewhere in the source. The instruction must therefore send the agent back to the source, not only tell it to narrow.
- **First drafts are not the only place it happens.** 12 of the 67 claims added during a check were later found unsupported.
- **The parsing agent judged its own corrections.** It agreed with every suggestion of this kind; the owner has not labelled them.

### The baseline, by source

Sources are in the order of their rows in `<subject folder>/02-parsing/INDEX.md`, counting only those with a check file.

| Source | First-draft claims | Flagged in pass 1 | Share | Missed claims taken from pass 1 |
| --- | --- | --- | --- | --- |
| 1 | 12 | 6 | 50% | 3 |
| 2 | 18 | 8 | 44% | 7 |
| 3 | 20 | 2 | 10% | 10 |
| 4 | 18 | 9 | 50% | 7 |
| 5 | 14 | 1 | 7% | 4 |
| 6 | 14 | 2 | 14% | 7 |
| 7 | 16 | 6 | 38% | 5 |
| **All** | **112** | **34** | **30%** | **43** |

Pass 1 is the fairest measure of a first draft: later passes also see corrections made during the check. Counting all three passes, 47 of the 112 (42%) were flagged.

**No extra baseline video is needed.** The rules for taking claims, and what the reader looks for, are the same at `0426e82` as at `a6bf019`, which parsed sources 2 to 7. Since then, pull request 21 changed only how the check is recorded and when it passes, and pull request 22 only added the subject's name to the reader's prompt. Source 1 was parsed under slightly older rules; without it the share is 28 of 100. One more video would add little to seven.

### What this will not save

A pass ends the check only when it changes nothing, and most passes also found missed claims. If no unsupported claim had ever been raised, only 1 of the 21 passes would have been avoided. Each pass also rereads the whole source whatever it finds. Whether a cheaper model can be the reader is a separate plan, "Find out whether a cheaper model can look for missed claims, and use it if it can" (`6jd0wyp9`).

## Goals

- Halve the share of first-draft claims flagged in pass 1, from 30% to about 15%.
- Decide from recorded results whether the instruction stays.

## Non-goals

- Changing the fresh reader, its model, the number of passes or `update_check.py`.
- Adding an automatic judge. The related plan "Find out whether an automatic judge can catch claims that say more than their quotes" (`ayjubbfg`) tests one.
- Finding more missed claims.
- Changing stored findings, or checking the nine older findings files that have no check. That needs the owner's yes.

## Proposed design

```mermaid
flowchart LR
    D[Draft the claims] -->|before saving| R[Reread each claim against its quotes]
    R -->|save| Q[Quote check]
    Q -->|passes| F[Fresh reader, pass 1]
    F -->|flags are counted| M[Compare with the baseline]
```

### Wording

**1. A new file, `stages/02-parsing/references/reread.md`:**

```markdown
# Reread a claim before saving it

For the parsing agent. Do this for every claim of a first draft before saving the file, and for each claim the coverage check adds.

Put the claim beside its own quotes and read only those. Look for two things:

- **A part of the claim with no words behind it:** who or what it names, a number, a condition, a cause, a comparison, or a word such as "only" or "always". A claim that gives advice needs a quote that advises it.
- **A limit or hedge in the quotes that the claim left out,** such as "usually" or "for me".

A name corrected from a transcript, or "a speaker" for someone the source does not name, needs no quote. For anything else you find:

| What is wrong | What to do |
| --- | --- |
| The source says that part elsewhere | Add that sentence as another quote |
| The source does not say it, or says less | Narrow the claim |
| A limit or hedge was left out | Put it back in the claim |
| Nothing worth keeping would be left | In a first draft, drop the claim and number the rest without a gap. In the coverage check, turn the suggestion down with that reason |
```

The kinds of detail listed are the ones the 61 suggestions raised.

It is a separate file because the fresh reader reads all of `references/findings.md`. Put there, the instruction would change the reader as well as the drafts, and the count could not tell the two apart. The reader's contract tells it to read only its own list, which leaves this file out.

**2. `stages/02-parsing/CONTEXT.md`:** five edits.

| Where | Edit |
| --- | --- |
| Inputs, before "Earlier check files" | Add a row with these cells: `How to reread a claim before saving it`, `Reference, step 5 and Coverage check`, `stages/02-parsing/references/reread.md` |
| Process, step 5 | After "as `references/findings.md` shows.", add: ``Before saving, follow `references/reread.md`.`` |
| Coverage check, step 3, "A missed claim" | "add it with the next new number" becomes "add it with the next new number after following `references/reread.md`" |
| Opening paragraph | Cut ", so anyone can search the stored file and see where it came from". `references/findings.md` (Quoting) already gives that reason |
| End of Process, on the owner's corrections | Cut "A run that stops halfway then leaves the file ranking reads as it was." It explains the rule before it, which stays |

Tried on a copy at `0426e82`, these leave the contract at 1,998 words, from 1,999, and `scripts/check_repo.py` passes without a warning; it warns above 2,000.

**3. `CHANGELOG.md`:** one line under `### Changed`. No decision record is needed, because one small pull request undoes the change. `scripts/check_repo.py` asks for one whenever a stage gains a file, so the commit message carries the line `ADR: none needed, because this adds one easily removed instruction.`

### Measuring it

Use the next five sources the owner parses in the ordinary way. Their first passes run anyway, so measuring costs no extra reader.

A source counts when all of these hold:

- its findings file's `Procedure` line names a commit that contains the change, with no note about uncommitted changes;
- it was parsed for the `programming` subject, as every baseline source was, and not parsed for it before;
- `claude-opus-5-6` both parsed it and read pass 1, as in the baseline.

Count each source from its two files:

| Number | How |
| --- | --- |
| First-draft claims | The lowest number in an `Added as claim <n>.` outcome, less one; with none, the highest claim number |
| Flagged in pass 1 | Different claim numbers under pass 1's `### Unsupported`, leaving out suggestions turned down |
| Missed claims taken from pass 1 | Suggestions under pass 1's `### Missed` that were not turned down |

This rule reproduces the baseline table from the seven stored files.

Add up the claims of all counted sources, then take the share flagged:

| Share flagged after five sources | Recommendation to the owner |
| --- | --- |
| 20% or less | Keep the instruction |
| More than 20%, less than 30% | Count five more, once. At 20% or less over all ten, keep it; otherwise remove it |
| 30% or more | Remove it |

Show the missed claims beside the share. The baseline average is 6 a source; if it is above 8, say so before recommending "keep", because the agent may be dropping claims to pass its own reread.

**Changed on 2026-12-29: the count uses baseline sources parsed again.** The owner has no new sources waiting and chose this instead of waiting. These rules were written before any of them was parsed again:

- **Sources:** 1 to 5 in the baseline table, in its order. Before the change, 26 of their 82 first-draft claims were flagged (32%), and pass 1 gave 31 missed claims.
- **Same as before:** `claude-opus-5-6` parses and reads, each source gets a new agent for each, and only pass 1 is run and counted, by the table above.
- **Kept apart:** each source is parsed from a temporary copy that holds no earlier findings or check file, so the parsing agent cannot see the old answers. Stored content does not change.
- **Decision:** 20% or less, keep; 30% or more, remove; in between, parse sources 6 and 7 again too, then keep at 20% or less over all seven and otherwise remove. The warning about more than 8 missed claims a source stays.
- **Weaker than new sources in one way:** the session that runs the count also judges the readers' suggestions, and it knows the baseline. Every suggestion turned down is therefore reported to the owner.

**Result, 2026-12-29:** 6 of 100 first-draft claims flagged (6%), so the recommendation is to keep the instruction.

| Source | Flagged before | Flagged after | Missed claims before | Missed claims after |
| --- | --- | --- | --- | --- |
| 1 | 6 of 12 | 1 of 20 | 3 | 4 |
| 2 | 8 of 18 | 1 of 20 | 7 | 5 |
| 3 | 2 of 20 | 2 of 20 | 10 | 7 |
| 4 | 9 of 18 | 0 of 20 | 7 | 3 |
| 5 | 1 of 14 | 2 of 20 | 4 | 4 |
| **All** | **26 of 82 (32%)** | **6 of 100 (6%)** | **31** | **23** |

- Every suggestion was counted and none turned down, so the judging did not lower the numbers. Missed claims average 4.6 a source, under the limit of 8.
- The gain comes from sources 1, 2 and 4. Sources 3 and 5 were low before and did not improve.
- Every new draft holds 20 claims, the most a first draft may, where the old ones held 12 to 20. The cause was not looked into. The number of flagged claims fell too, not only the share.
- Each source was parsed once each way, so some of the difference may be chance.

**How far to trust the result.** Sources differ a lot, from 7% to 50%. Applying the rule above to sources drawn at random, with repeats, from the seven baseline ones gives:

| If the instruction | Kept after five | Kept in the end |
| --- | --- | --- |
| Changes nothing | About 11% of the time | About 12% |
| Halves the share in every source | About 89% | About 97% |

This is enough for an instruction that is cheap to keep and easy to remove, not for a precise figure.

### Keeping other work apart

| Work | How it could blur the result | What to do |
| --- | --- | --- |
| The cheaper reader (`6jd0wyp9`) | A reader that notices less makes drafts look better | **Merge this instruction first,** since its count waits on ordinary parsing. The reader trial can run meanwhile: it uses copies of stored drafts made before this change, and both models read the same ones. Do not change the reader used in real checks until this plan's sources are counted |
| The automatic judge (`ayjubbfg`) | None now: it runs on stored claims and changes no procedure | Either order works. If this plan succeeds, new findings hold fewer unsupported claims, so the judge has less to catch |
| "Store each source once and parse it for any subject" (`u0qhrwmp`), ready to start | It edits `stages/02-parsing/CONTEXT.md` too, on other lines, and changes where the parsing agent and the reader find a source, not what either looks for. It also makes a second subject likely, whose sources may be easier or harder | Either order works. Whichever merges second merges `main` first and counts the contract's words again. Only `programming` sources count |

## Alternatives considered

| Alternative | Why not |
| --- | --- |
| Revise `ayjubbfg` to include this | It tests a separate judge against the owner's labels and lists changing the procedure as a non-goal. This needs no judge, labels or new script |
| Put the instruction in `references/findings.md` | One file fewer, but the fresh reader would read it too, so the count would no longer be fair |
| Only reword the existing rule | The rule was already clear when 30% were flagged. What is missing is a moment to apply it |
| Parse the seven baseline sources again and compare | A closer comparison, but seven extra readers, which `6jd0wyp9` puts at 87,000 to 104,000 tokens each, plus the parsing. Worth it only if the owner wants a closer answer after the count |
| Have the agent report how many claims it changed | It shows effort, not whether the claims got better |

## Risks

| Risk | Response |
| --- | --- |
| The agent shares its own blind spots and passes its own claims | The measure is a fresh reader's count, and the instruction goes if that does not fall |
| Claims are narrowed until they say little, or dropped | The missed-claims count, and the owner's usual review of each file |
| Extra quotes make findings longer | Accepted: an unsupported claim gets the same quote later, during the check |
| New sources are simply easier | The table above gives the chance of that; the owner sees each source's share, not only the total |

## Implementation plan

- [x] Write `stages/02-parsing/references/reread.md`
- [x] Make the five edits to `stages/02-parsing/CONTEXT.md`
- [x] Add the `CHANGELOG.md` line, and the `ADR: none needed` line in the commit message
- [x] Run the checks under Validation and open a pull request

## Validation

- [x] `python3 scripts/check_repo.py` passes with no word-count warning for `stages/02-parsing/CONTEXT.md`
- [x] An agent that has not seen this plan reads the changed contract and says when the reread happens, for a first draft and for an added claim, and what to do in each row of its table
- [x] The pull request holds no claim, quote, source id or title from storage, and no stored file changed

## Post-merge checks

- [x] Count baseline sources 1 to 5, parsed again as "Measuring it" says, add their rows to a table in this plan, and give the owner the recommendation. Expected: 20% or less flagged. Needs the merge: ordinary parsing runs follow the merged procedure. — Verified by agent 2026-12-29 at 965e25b: parsed sources 1 to 5 again with the merged procedure and ran one fresh reader on each → 6 of 100 claims flagged (6%); recommended keeping the instruction.
- [x] Record the owner's decision here. If they remove the instruction, open a pull request that deletes `reread.md` and the three places that name it. Expected: the decision is written down, and any removal is merged. Needs the merge: it depends on the count above. — Confirmed by the user 2026-12-29: "keep it", after reading the count. Nothing is removed.

## Documentation impact

| Document | Update |
| --- | --- |
| `stages/02-parsing/CONTEXT.md`, `stages/02-parsing/references/reread.md` | The instruction, as worded above |
| `CHANGELOG.md` | One line under Changed |
| `docs/adr/`, `README.md`, `GOALS.md`, `docs/workflow.html` | None: the stages and what the owner does stay the same |

## Open questions

Neither blocks the start.

| Question | Default |
| --- | --- |
| Are the limits right: keep at 20% or less, remove at 30% or more? | Yes; change them only before the first new source is counted |
| May the seven baseline sources be parsed again for a closer comparison, if the owner doubts the count? | Yes: the owner agreed on 2026-12-29, for five, or seven if five do not settle it |

## Decision Log

- 2026-12-29: A new plan, not a revision of `ayjubbfg`, because it changes the procedure and that plan does not.
- 2026-12-29: The seven existing check files are the baseline, because today's drafting rules are the ones most of them were parsed under.
- 2026-12-29: The reader's model changes only after this count, because the comparison needs the same reader on both sides.
- 2026-12-29: Only sources parsed for `programming` count, because the baseline has no other subject and a second one is about to be added.
- 2026-12-29: The instruction has its own file, so that the fresh reader's rules stay the same.
- 2026-12-29: The wording of `reread.md` stays as planned after the cold read. That reader answered every question as intended, and noted that a claim corrected after an "unsupported" suggestion gets no reread. That is the planned scope (first drafts and added claims), and widening it would change what is measured.
- 2026-12-29: The owner chose to parse baseline sources again instead of waiting for five new ones, because none are waiting. The first five in the table are used, not picked by result.
- 2026-12-29: The owner keeps the instruction, after 6% of first-draft claims were flagged against 32% before on the same five sources.

## Not tested

None: the change is instructions only. The cold read and `scripts/check_repo.py` cover it before the merge, and the count under Post-merge checks shows whether it works.

## Review

### Findings

- [x] The changelog entry linked the new procedure file, not the pull request, which breaks the project's changelog rule and would leave a broken link if the instruction is removed — fixed (0f0efc7)

### Verification

- Validation: clean on pass 2 at 0f0efc7 (fresh-context subagent)
- CI: test (3.9), test (3.13) and ruff passed at 0f0efc7
- `python3 scripts/check_repo.py` passed with no warning at 0f0efc7; the contract is 1,998 words
- No file in the storage folder changed between the start of the session and the implementation commit, and no source id from storage appears in the diff
- Review: Validator pass (fresh-context subagent) clean at 0f0efc7, no fix or escalated findings; the base had not moved
- CI: test (3.9), test (3.13) and ruff passed at 0f0efc7, read again in review
- `python3 scripts/run_tests.py` and `python3 scripts/check_repo.py` passed at 0f0efc7 in review
- The baseline was recounted in review from the seven stored check files: 34 of 112 first-draft claims flagged, 43 missed claims taken
- Approval: the user answered "Approve 0f0efc7" on 2026-12-29 in the /plan-review session, after reading the review packet

### Result

- Status: complete
- Reviewed implementation commit: 0f0efc70e929a64095d6805a09e4671e1c4b4b98
- Base commit: 0426e82aeaa5309cae9523a22a078e924df34f88

### Approval
- Decision: approved
- Reviewed implementation commit: 0f0efc70e929a64095d6805a09e4671e1c4b4b98
- Confirmed by: human

## Completion summary

The parsing agent now rereads each claim against its own quotes before saving it, and does the same for a claim the coverage check adds. On five baseline sources parsed again, the share of first-draft claims that said more than their quotes fell from 32% to 6%, past the goal of about 15%. The owner chose to keep the instruction. The fresh reader's model and rules no longer need to stay fixed for this plan.

## Verification

- Absorbing commit: 965e25b4cd446b2b2c63226c5350a85e795f02cf
- CI: the Tests workflow passed on `main` at 965e25b (run 52676107102)
- `python3 scripts/check_repo.py` passed on `main` at 965e25b during /plan-close on 2026-12-29
- Approved commit: 0f0efc70e929a64095d6805a09e4671e1c4b4b98; `git diff` between it and the absorbing commit is empty
- Documents checked against the landed change: `stages/02-parsing/CONTEXT.md`, `stages/02-parsing/references/reread.md` and `CHANGELOG.md` match the wording planned here
- The count was read from the five new check files by a script; no file in the storage folder changed during it
- Not verified: whether the drop holds for new sources, since each baseline source was parsed only once each way
