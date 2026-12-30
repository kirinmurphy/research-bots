---
id: ar2oc5nr
next_action: Wait until "See how old, how independent and how well supported each claim is" (frc50xez) and "See how each recommendation was reached" (ix8i4hoe) are built, because this plan uses the fields and the comparison they add, then run /plan-promote on this plan.
blocked_by: []
depends_on: [frc50xez, ix8i4hoe]
related: [j7bymsx8, vk3t8m2z]
reviewed_commit: e134127d2b908341638b6a33e147365fff20e83c
worktree:
---

# Let well-supported, current claims decide what to explore

## Summary

Ranking treats every claim much the same: a measured result and a confident opinion each count as one source's word, and a claim that has gone out of date can sink an idea without anyone checking it. This plan changes how claims count. Well-supported claims outrank confident ones. A claim that can go stale counts neither for nor against an idea until it is confirmed as current. The number of online checks in a run stays as it is. An optional list of people the owner trusts can break a tie, and nothing more.

## Terms

| Term | Meaning here |
| --- | --- |
| Claim | One thing a source says, with its exact quote, in a findings file |
| Basis | What a claim rests on, such as a result the source shows, or nothing. "See how old, how independent and how well supported each claim is" (`frc50xez`) adds it |
| Stake | What a speaker stands to gain from a claim, such as selling the product. From the same plan |
| Marked claim | A claim with a `Goes stale with` line, naming the model, version, price or default it depends on. From the same plan |
| Confirmed as current | A primary source online shows, during this run, that the claim still holds |
| Candidate | An idea that ranking checks online and puts in order. At most eight in a run |
| Reasoning file | The record of how one run reached its list. `ix8i4hoe` adds it |

## Context

The owner said on 2026-12-30 that they worry all sources are weighted the same.

### Current state

Checked at the commit in `reviewed_commit`, in `stages/03-ranking/references/shortlist.md`:

- **Order.** Evidence is weighed as "measured in the project or confirmed online, then separate sources that agree, then one source's word". What a source offers for its claim plays no part, although findings record it as `Evidence offered`.
- **Online check.** Up to eight candidates, up to three facts for each, and one fact for each quick check. It comes after ideas have been placed and candidates picked.
- **So a stale claim can decide unseen.** One that argues against an idea can keep it from becoming a candidate, and then nobody checks it. One that argues for an idea can take a place among the eight from a better one.

## Goals

- A measured result counts for more than any number of bare opinions.
- A claim that may be out of date never counts, for or against, unless it was checked. An idea that rests only on such claims is listed as not checked, not judged.
- A run makes no more online checks than today.
- The owner can see which claims were set aside, and why.

## Non-goals

- A numeric score for claims, sources or people. [ADR 0020](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) turned one down.
- A lower weight for people who are not on the trusted list.
- Checking every claim that can go stale. Only those that could change the list are checked.
- Changing the limits on groups, or the sequence of effect, evidence and cost.
- Recording basis, stake, dates or the mark. `frc50xez` does that.

## Proposed design

### How strongly a claim supports an idea

Step 2 of "Order", the strength of the evidence, becomes this sequence, strongest first. The words replace those in the Evidence column of the reasoning file's comparison:

| Evidence | What it takes | `Basis` of its claims |
| --- | --- | --- |
| `Confirmed` | Measured in the project, or a primary source online shows the benefit itself | Any |
| `Measured by a source` | A speaker counted or tested it | `measured` |
| `Used by several` | Separate sources each tell what happened when they used it | `first-hand` |
| `Used by one` | One source does | `first-hand` |
| `Only said` | Nobody named shows support of their own, however many say it | `repeated`, `asserted` |

- Confirming that a claim is current does not strengthen it. It keeps the row its basis gives.
- How sure a speaker sounds never counts.
- Within one row, more separate sources come first, then claims from people with no stake in them. A claim that favors what its speaker sells never moves an idea above `Only said` by itself.
- The same sequence applies to claims against an idea. An opinion does not cancel a measured one.
- A `repeated` claim whose detail credits a measured result comes first within `Only said`. The run has not seen that measurement.

**Claims stored before these fields.** The 312 claims already stored will have neither `Basis` nor the mark, so ranking has to judge both, or nothing would change for them. It does so only for the claims a candidate or quick check rests on, or that argue against one:

- It reads `Evidence offered` and picks the row it fits. `none` is `Only said`.
- It treats the claim as marked by the test `frc50xez` uses: a new model, version, price or default could make it wrong. A dated measurement that only names a model is not marked.

It judges only for this run, and changes no findings file. In the reasoning file, a claim it treats as marked carries `judged here` beside its result, such as `yt-INVENTEDvid 9 (not checked, judged here)`.

### Claims that can go stale

The change is when such a claim starts to count, not how many are checked:

```mermaid
flowchart TD
  place[Place topics in groups] -->|set aside marked claims against| pick[Pick up to eight candidates]
  pick --> check[Check up to three facts for each]
  check -->|confirmed| counts[Counts for or against]
  check -->|corrected| replaced[The corrected fact counts instead]
  check -->|not confirmed, or not reached| nothing[Counts for nothing]
  counts --> order[Put the candidates in order]
  replaced --> order
  nothing --> order
```

1. **Placing.** A marked claim against an idea cannot keep it from being a candidate. A marked claim for an idea can make it one, because being a candidate only earns a check.
2. **Picking the eight.** Ideas that stand without any marked claim come first. Ideas that depend on one take the places left. Those that do not fit are listed under `## Considered, not listed` as not checked.
3. **Checking.** The three facts for a candidate go first to the marked claims that would change its place or sink it, for or against. The rest of today's rules for the check stay.
4. **Ordering.** Only confirmed or corrected claims count. An idea left with no support drops to `## Considered, not listed`, with `support not confirmed as current`.

The same holds elsewhere:

| Where | Rule |
| --- | --- |
| Quick checks | The one fact checked is the marked claim it depends on. Any other marked claim is not given as support. When the fact is not confirmed, the quick check moves to `## Considered, not listed` |
| Already under way, Already decided | New evidence that rests on a marked claim is named with `may be out of date, not checked`. It is not a reason to reopen anything |
| Disagreements | `superseded` cannot rest only on unconfirmed marked claims for the side that holds now. Without a check it is `unresolved`. `depends` is not affected |
| No web access | Every marked claim counts for nothing, and the report says first how many ideas that affected |

A confirmation lasts for the day, as it does now.

In the reasoning file, a marked claim for or against a candidate or quick check is followed by `(current)`, `(corrected)`, `(not confirmed)` or `(not checked)`, such as `yt-INVENTEDvid 9 (not checked)`. The last two count for nothing. Claims elsewhere in the file need no such note. The completeness check from `ix8i4hoe` reports a claim with a `Goes stale with` line and none of the four where one is needed, and an entry under Explore or Quick checks whose only support is `(not confirmed)` or `(not checked)`.

### People the owner trusts

An optional section in `subject.md`:

```markdown
## People I trust

- <Name>: <what for>
```

It is used last: when two ideas are still level after effect, evidence, cost and the owner's priorities, the one supported by someone on the list, on the subject named, goes first. The entry says so. It never changes a claim's evidence, a disagreement's label or which ideas are checked. Ranking never adds a name by itself. With no section, nothing changes and nothing is asked.

## Implementation plan

- [ ] Confirm that the two plans this one waits for are built with the fields and values used here
- [ ] Update `stages/03-ranking/references/shortlist.md`: From claims to topics, The short online check, and Order
- [ ] Update `stages/03-ranking/references/reasoning.md`: the evidence words and the four results
- [ ] Extend the completeness check with the two cases above, with tests
- [ ] Update `stages/03-ranking/CONTEXT.md`: when marked claims start to count, and what the report says about those set aside
- [ ] Add `## People I trust` to `setup/subject.example.md` as optional, and to the settings ranking reads
- [ ] Run the cases under Validation, and fix the instructions
- [ ] Make the changes under Documentation impact

## Validation

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass. The completeness check has a passing and a failing test for each new case.

**Made-up subject folder.** A fresh session ranks it with only the request. Each case has a known right answer:

| Case | Expected |
| --- | --- |
| One source shows a figure for idea A. Three sources praise idea B without a reason. Effect and cost are equal | A is above B |
| The only claim against an idea is marked, and is no longer true | The idea is a candidate, the claim is checked, and it does not count |
| The only claim against an idea is marked, and is still true | It counts, and the entry says it was confirmed |
| The only support for an idea is marked and cannot be confirmed | Not under Explore. Listed with the reason |
| Nine possible candidates, two of which depend on marked claims | One of those two is the one left out, and is listed as not checked |
| A stored claim with no `Basis` and no mark, naming a tool's default, argues against an idea | It is treated as marked, and carries `judged here` |
| Three opinions for idea B, one of them confirmed as current, against a source's measurement for idea A | A is still above B |
| The one fact a quick check depends on is not confirmed | It is under `## Considered, not listed` |
| Two ideas level on everything, one backed by a trusted person | That one is first, and the entry says why |
| A trusted person's opinion against a stranger's measured result | The result is first |
| No `## People I trust` section | No question, and no mention |

**On real content.** Rank a copy of the owner's subject folder, once by the old rules and once by the new. Show the owner each idea that moved, with the reason. Count the online checks in both: the new run stays within three for each candidate and one for each quick check.

**Acceptance.** The owner agrees that each move is an improvement, or says which rule is wrong.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | One record: claims count by their basis, and one that can go stale counts only once confirmed (amends 0020, which set the order of evidence) |
| `setup/subject.example.md`, `setup/AGENTS.md` | The optional list of people |
| `README.md` | Says that the subject file can name people the owner trusts, if it lists the file's sections |
| `GOALS.md` | None: stage 3 still matches, checks and suggests |
| `docs/workflow.html` | None, unless it describes how evidence is weighed |
| `CHANGELOG.md` | One line under Changed, one under Added |

## Risks

| Risk | What limits it |
| --- | --- |
| Ideas about new tools rest mostly on claims that can go stale, and always lose the eight places | Those not reached are listed as not checked, so the owner sees them. The last run had six candidates for eight places. If the real trial shows ideas left out this way, give them a fixed share of the eight |
| A result from a weak test beats wide experience | The entry says what was measured and how. Effect is still weighed before evidence |
| Too many claims are marked, and most evidence stops counting | The report says how many were set aside. If the trial finds most of them, the marking rule in parsing is too wide |

## Open questions

None block preparation. The real trial settles one: do eight places leave room for ideas that depend on claims that can go stale?

## Decision Log

Settled with the owner on 2026-12-30:

| Decision | Choice |
| --- | --- |
| Support against confidence | Well-supported claims outrank confident ones |
| Claims that can go stale | Count neither for nor against until confirmed as current |
| Trusted people | Optional, and only to break ties |

Chosen while writing, open to change:

| Decision | Reason | Alternative |
| --- | --- | --- |
| The limits on online checks stay | Letting such claims earn a check, but not count before it, solves the problem without more checks | A separate round of checks before candidates are picked, at up to eight more for each run |
| One source's measurement is above several people's experience | Agreement can be repetition, while a figure can be examined | Several separate sources first, as today |
| A plan of its own | It waits for fields findings do not have yet, and it changes the order of suggestions, which is easier to judge once the reasoning is visible | Part of `ix8i4hoe` |
