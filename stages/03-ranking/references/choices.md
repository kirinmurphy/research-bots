# Recording a choice

How the owner's decision about a recommendation is written down, whether it comes at the end of a ranking run, in a later request, or after research. Find `<subject folder>` by following `setup/AGENTS.md` (Find the subject folder).

| What you need | Where |
| --- | --- |
| Recommendation files | `<subject folder>/03-ranking/recommendations/` |
| The newest shortlist | `<subject folder>/03-ranking/shortlists/` |
| The claims behind its topics, to write a missing file | The file of the same name in `<subject folder>/03-ranking/reasoning/`, when there is one |
| The project's profile, to reopen an idea or write a missing file | `<subject folder>/03-ranking/projects/` |
| A research answer to the idea, if there is one | The file in `<subject folder>/04-research/answers/` whose `Suggestion` line names the recommendation |

To write a missing file, also follow "Look for past decisions" in `references/shortlist.md` and "Commands you may run in a project" in `stages/_shared/projects-and-web-pages.md`.

Change only what this file names and the review page, and nothing in the owner's projects.

## Record a choice

1. Find the recommendation's file. For a quick check or any other listed idea without one, write it first, as "The file" in `references/recommendations.md` shows: `suggested`, with the History line `<date>: suggested in shortlists/<name>.md`. Take its claims from its topic in the reasoning file, or from its own line when the run has none, and compare its claims with the findings file as `## Check` in `stages/03-ranking/CONTEXT.md` says.
2. Look for a research answer to the idea. If one is there and not yet `decided`, follow "What research led to" below; when they go ahead or drop the idea, it replaces step 3.
3. Change its status and add the History line, as "Statuses" in `references/recommendations.md` says. Leaving an idea does not change its status: write it on the `Settled` line of the newest shortlist instead, as `not yet; left: 2`, so that a later session knows. When that line already holds a date, leave it as it is. If the newest History line in its file says `reopened`, also add `<date>: left` there; otherwise the review page keeps showing the idea as waiting. Correct the numbers when positions change. The reasoning file stays as it is.
4. Once the owner has chosen, declined or left every Explore entry of the newest shortlist, put today's date on its `Settled` line, unless it already holds a date. An older shortlist stays as it is, settled or not: only the newest one counts.
5. Build the review page again, as `stages/_shared/review-page.md` says, once every decision in the request is recorded.

The owner may reopen an idea that is already decided. If it has a recommendation file, set that back to `suggested`, with the History line `<date>: reopened: <reason>`, and take its position off the newest shortlist's `left:` list if it is there. While it is under Explore in the newest shortlist, the review page then shows it as waiting again. If a closed plan or the profile decided it, add a line under `## Owner's corrections` in the profile, such as `Reopened 2026-12-28: a hosted queue`. That wins over older decisions, not over a later one.

Choosing starts no work. Tell the owner that the first step is theirs to take in the project, and that they can ask for research first when too much of the idea is still a guess.

## What research led to

When the owner decides on an answer from `stages/04-research/`, or declines an idea whose answer is still waiting, record it in the recommendation's file, then in the answer as "The decision" in `stages/04-research/CONTEXT.md` says:

- **Go ahead:** the status stays `chosen`. Add the History line `<date>: researched in 04-research/answers/<file>; go ahead`, ending `with a changed first step` when the answer changed it. `## First step` stays as it is.
- **Drop the idea:** set `declined`, with the History line `<date>: declined after research in 04-research/answers/<file>: <reason>`.

Any other decision changes nothing here.
