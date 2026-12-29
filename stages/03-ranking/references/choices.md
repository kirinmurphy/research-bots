# Recording a choice

How the owner's decision about a recommendation is written down, whether it comes at the end of a ranking run, in a later request, or after research. Find `<subject folder>` by following `setup/AGENTS.md` (Find the subject folder).

## Record a choice

1. Find the file in `<subject folder>/03-ranking/recommendations/`. For a quick check or any other listed idea without one, write it first, and compare its claims with the findings file as `## Check` in `stages/03-ranking/CONTEXT.md` says.
2. Change its status and add the History line, as "Statuses" in `references/recommendations.md` says. Leaving an idea changes nothing in its file: write it on the `Settled` line of the newest shortlist instead, as `not yet; left: 2`, so that a later session knows. Correct the numbers when positions change.
3. Once the owner has chosen, declined or left every Explore entry of the newest shortlist, put today's date on its `Settled` line. An older shortlist stays as it is, settled or not: only the newest one counts.

The owner may reopen an idea that is already decided. If it has a recommendation file, set that back to `suggested`. If a closed plan or the profile decided it, add a line under `## Owner's corrections` in the profile, such as `Reopened 2026-12-28: a hosted queue`. That wins over older decisions, not over a later one.

Choosing starts no work. Tell the owner that the first step is theirs to take in the project, and that they can ask for research first when too much of the idea is still a guess.

## What research led to

When the owner decides on an answer from `stages/04-research/`, or declines an idea whose answer is still waiting, record it in the recommendation's file, then in the answer as "The decision" in `stages/04-research/CONTEXT.md` says:

- **Go ahead:** the status stays `chosen`. Add the History line `<date>: researched in 04-research/answers/<file>; go ahead`, ending `with a changed first step` when the answer changed it. `## First step` stays as it is.
- **Drop the idea:** set `declined`, with the History line `<date>: declined after research in 04-research/answers/<file>: <reason>`.

Any other decision changes nothing here.
