# 0029. Keep the fresh reader's model as it is until a trusted judge can compare a cheaper one

- Status: Accepted
- Date: 2026-12-30

## Context

The fresh reader of [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) rereads a whole source up to three times. Nothing in the procedures says which model it runs on, so an agent tool usually gives it the parsing agent's, and every stored check so far ran on Claude Opus 5.6. A cheaper model could do the same work for about half the price. A wrong suggestion from it costs the parsing agent a judgment, but a claim it misses is seen by nobody.

On 2026-12-30 Claude Opus 5.6 and Claude Sonnet 5.6 were compared on the first pass over three video transcripts, two readers each, at medium effort, from the same first drafts. A session on Opus 5.6 then judged every suggestion without being told who made it. The limits were fixed before the first reader ran: a pass needed at least 80% of Opus's sound points, at most 20% wrong suggestions, and at most 70% of its cost. Two checks had to hold before a result counted: the judge turns down suggestions planted as wrong, and it differs from the owner's blind verdicts on at most two of eight items.

| Measure | Opus 5.6 | Sonnet 5.6 |
| --- | --- | --- |
| Cost per reader, by list price | $0.60 | $0.34 |
| Suggestions | 78 | 82 |
| Judged sound, distinct points, averaged over two readers and added up | 38 | 39.5 |
| Judged wrong | 2 | 3 |

The judge turned down all 16 planted items. It still failed the owner's check twice: 3 of 8 differed, its rules were corrected with the owner, and then 6 of the next 8 differed. The differences were mostly about whether a claim matters enough to take. The last two rows of the table therefore decide nothing.

## Options considered

- **Move the reader to Sonnet 5.6**: 58% of the cost, and by the judge's count as good. That count comes from a judge the owner mostly disagreed with, and five of its six last differences tilted the comparison toward Sonnet.
- **Loosen the check, or correct the judge again**: the result would then depend on limits chosen after seeing it.
- **Try Haiku 5.5 as well**: the same judge would have scored it.
- **Leave the reader's model as it is (chosen)**: the owner's decision, and what the limits recommend when a result is undecided.

## Decision

- The procedures go on naming no model for the fresh reader. The agent tool chooses it, as before.
- No cheaper model is relied on for this job until a test passes whose judge agrees with the owner.

## Consequences

- Parsing costs what it did. If a cheaper reader is adopted later, the saving to expect is about 40% of each reader, not more.
- Not tested: passes 2 and 3, web pages, other subjects, Haiku 5.5, and models from other vendors.
- Test again when the owner can judge enough suggestions to replace a model as judge, when a judge first proves it agrees with the owner on whether a claim matters, or when new models make the numbers stale.
- What counts as "as significant as the claims already taken" is not written down precisely enough for a model and the owner to agree on it. That may also affect which suggestions the parsing agent accepts, which this test did not measure.
- About half of a reader's cost is text the agent tool loads before it opens a file: at least 48% on Opus 5.6 and 51% on Sonnet 5.6. Loading less could save about as much as a cheaper model, on any model.

## Links

- `stages/02-parsing/CONTEXT.md` (Coverage check): where the readers are started
- `stages/02-parsing/references/coverage-check.md`: the fresh reader's contract
