# 0020. Suggest what to explore from every checked claim and let the owner choose

- Status: Accepted; amended by [0030](0030-record-how-each-ranking-run-reached-its-list-and-check-it-with-a-script.md)
- Date: 2026-12-28
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (the owner reviews each output before the next stage uses it), [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) (what a later stage may use, and what a rejection does to the index row)

## Context

Parsing leaves claims that nobody turns into a decision. The owner wants to hand over a batch of sources and get a short, explained list of what to explore next in their own projects, then choose from it.

[0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) has the owner review each output before the next stage uses it. By December 2026 the owner had reviewed the findings of 2 of 10 sources, and nothing recorded that they had. Waiting for every review would leave most claims unused, or make the owner read all of them first, which the list is meant to spare them.

A trial in December had two sessions rank the same sources without seeing each other's work. They agreed on four topics and differed on others. One suggested something close to an idea the owner had already declined, and facts in the sources turned out to be out of date.

## Options considered

Which claims count:

- **Only findings the owner accepted**: safest, but leaves most claims out, and acceptance is recorded nowhere.
- **Every claim whose quote passed the check (chosen)**: the owner reviews the few claims behind a suggestion they care about, with the quote beside each.

How the order is decided:

- **The owner's priorities first**: simple, but lifts ideas with thin evidence.
- **A score**: looks exact, and hides the judgment it rests on.
- **Judgment in a fixed sequence of effect, evidence and cost, with priorities deciding close calls (chosen)**.

When facts are checked online:

- **After the owner picks**: cheaper, but the list repeats outdated facts.
- **A few facts for each candidate, before ordering (chosen)**.

What is kept between runs:

- **Topic files**: save rereading, but need rules for merging, splitting and going stale.
- **One file for each suggestion, and a profile for each project (chosen)**: a suggestion's status has to outlive a run; a topic does not.

Checking copied claims:

- **A script from the start**: nothing had shown a need for one, which [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) asks for.
- **The agent compares each copy with its findings file (chosen)**.

## Decision

- Stage 03 writes `03-ranking/` in the subject folder: a profile for each project, a dated shortlist for each run, and one lasting file for each suggestion.
- Ranking uses every findings file parsing's index names, reviewed or not. A row marked ` (rejected)` is skipped, and parsing adds that mark when the owner rejects findings.
- The owner corrects each project's profile once, before it is first used. Later runs bring it up to date without asking, and never change the owner's own corrections.
- Before suggesting a topic, a run searches the project's past decisions. A suggestion the owner declined, or settled earlier, is listed as decided and not suggested again unless they reopen it.
- Each suggestion separates what the sources say, what the project shows and what the agent added, and says which of them decided its rank. In a first trial the claims were listed but the agent's own step was not, so an idea could look better supported by its sources than it was.
- Ranking checks whether a few facts are still true. Answering open questions about one topic is research, stage 04, and starts only when the owner asks for it on a suggestion they chose.
- One request may run from intake to the shortlist. Every question comes first, and nothing waits for the owner until the list is ready.
- One more difference from [ICM's guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md), which advises at most 8,000 tokens for each step: ranking reads every findings file at once, about 18,000 tokens for the first 10 sources. Comparing all the claims is the job, and splitting the read would need stored topics.

## Consequences

- A claim that says more than its quote can shape a list before anyone has reviewed it. Showing the quote beside each copied claim is what limits this.
- The order is a judgment, and another run may differ. The shortlist says so.
- A wrong profile makes every list wrong in the same way, so the owner's correction of the first draft matters more than any later check.
- Once the findings pass about 300,000 characters, one read may no longer do, and topics kept between runs need a new decision.
- A copied claim found not to match its findings file is the need that would justify a script.
- Suggestion files name findings by source, file and claim number, so those must stay as 0016 fixed them.

## Links

- `stages/03-ranking/CONTEXT.md`: the contract
- `stages/03-ranking/references/`: profiles, shortlists and suggestion files
- `stages/02-parsing/CONTEXT.md` (Check): what a rejection does
