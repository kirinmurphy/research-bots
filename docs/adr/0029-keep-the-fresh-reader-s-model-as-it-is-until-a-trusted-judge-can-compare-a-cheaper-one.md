# 0029. Keep the fresh reader's model as it is until a trusted judge can compare a cheaper one

- Status: Accepted
- Date: 2026-12-30

## Context

The fresh reader of [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) rereads a whole source up to three times. Nothing in the procedures says which model it runs on, so an agent tool usually gives it the parsing agent's, and every stored check so far ran on Claude Opus 5.6. A cheaper model could do the same work for about half the price. A wrong suggestion from it costs the parsing agent a judgment, but a claim that every pass misses is seen by nobody.

On 2026-12-30 Claude Opus 5.6 and Claude Sonnet 5.6 were compared on the first pass over three video transcripts, two readers each, at medium effort, from the same first drafts. For each transcript, a new session on Opus 5.6 then judged every suggestion without being told who made it. The limits were fixed before the first reader ran: a pass needed at least 80% of Opus's sound points and of its sound missed claims, at least half of its points on each source, at most 20% wrong suggestions, at most 70% of its cost, and two Opus readers that differed by at most 20%. Two checks had to hold before a result counted: the judge turns down suggestions planted as wrong, and it differs from the owner's blind verdicts on at most two of eight items.

| Measure | Opus 5.6 | Sonnet 5.6 |
| --- | --- | --- |
| Cost per reader, by list price | $0.60 | $0.34 |
| Suggestions | 78 | 82 |
| Judged sound, distinct points, averaged over two readers and added up | 38 | 39.5 |
| Judged wrong | 2 | 3 |

The judge turned down all 16 planted items. It still failed the owner's check twice: 3 of 8 differed, its rules were corrected with the owner, and then 6 of the next 8 differed. Five of those six were about missed claims; the likely cause is where to draw the line on whether a claim matters enough to take, but the owner's reasons were not recorded. The last two rows of the table therefore decide nothing. Nor do the judge's other figures: Sonnet found 116% of Opus's missed claims and 80% of its points on its weakest source, and the two Opus readers differed by 10%.

## Options considered

- **Move the reader to Sonnet 5.6**: 58% of the cost, and by the judge's count as good. That count comes from a judge the owner mostly disagreed with. Of its six last differences, three tilted the comparison toward Sonnet (two of them the same point, raised by two readers), one toward Opus, and two concerned points both models had raised. Giving the owner's six verdicts to every suggestion that makes the same points moves Sonnet from 104% of Opus's sound points to 101%, but eight answers cannot vouch for the other suggestions.
- **Loosen the check, or correct the judge again**: the result would then depend on limits chosen after seeing it.
- **Try Haiku 5.5 as well**: the same judge would have scored it.
- **Leave the reader's model as it is (chosen)**: the owner's decision, and what the limits recommend when a result is undecided.

## Decision

- The procedures go on naming no model for the fresh reader. The agent tool chooses it, as before.
- The repository recommends no cheaper model for this job until a test passes whose judge agrees with the owner. Nothing enforces that: a parsing session that itself runs on a cheaper model will usually start its readers on it too.

## Consequences

- Parsing costs what it did. If Sonnet 5.6 is adopted later, expect to save about 40% of each reader's cost. A cheaper model could save more.
- Not tested: passes 2 and 3, web pages, other subjects, Haiku 5.5, and models from other vendors.
- Test again when the owner can judge enough suggestions to replace a model as judge, when a judge first proves it agrees with the owner on whether a claim matters, or when new models make the numbers stale.
- The next test should record why the owner turns a suggestion down. If significance is the cause, "as significant as the claims already taken" needs a more precise rule, which could also affect what the parsing agent accepts. This test did not measure that.
- About half of a reader's cost is text the agent tool loads before it opens a file: at least 48% on Opus 5.6 and 51% on Sonnet 5.6. Starting without the owner's rules, skills, hooks and tool servers about halves that text, which by calculation would save roughly a quarter of a reader's cost on either model. Whether a reader still works as well that way was not tested.

## Links

- `stages/02-parsing/CONTEXT.md` (Coverage check): where the readers are started
- `stages/02-parsing/references/coverage-check.md`: the fresh reader's contract
