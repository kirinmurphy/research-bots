# Shortlists

What one ranking run decides and how it writes it down: how claims become topics, which group each topic goes in, what is checked online, the order, and the shortlist file.

## From claims to topics

A topic is a decision worth thinking about, drawn from claims in one or more sources. Group the claims again on every run. Each run records its topics in its reasoning file, as `references/reasoning.md` shows; none is carried over to the next run.

- A claim may support several topics. Sources by the same speaker or author, or repeating the same origin, count as one source.
- A topic goes on only when it would change something in a project's goals, open work or measurements. List each of the others in one line under `## No match`.
- A recommendation is a topic applied to one project, with one first step and one result that would stop it. Topics that share a first step become one recommendation. So do topics that would move the same measurement by changing the same part of the project, such as two ways to send fewer delivery alerts: that is one decision for the owner. Take the first step that finds out most for the least.
- Count a source as support only when it recommends the idea or reports a result that favors it. One that only says how to test or do it is counted apart, as support for the method. When a source argues against the idea, say so in the entry, and look for a disagreement as `references/reasoning.md` says.
- Search the project before writing that it does not use or do something, in any group. An earlier shortlist is not proof.
- Leave out an idea that `## Owner's corrections` in the project's profile rules out, and list it in one line under `## Considered, not listed`.

## Look for past decisions

Before placing a topic, search all of the project's plans and decision records for it, closed ones included, with a few different words, and read the decisions you find. For an open plan whose scope, order or method the topic would change, read at least its summary, scope, design, open questions and decisions, and say in the report which parts you read.

Write what you found in the entry: each closed plan on the same subject, or that none was found and the words you searched for.

A "no" covers what was turned down, in the project where it was. When the topic is a different way to the same end, or the same idea in another project, it may still be suggested: name the decision in the entry, and say how the topic differs.

A closed plan is not always a "no":

- **The owner turned the idea down, settled it another way, or already did it:** it is already decided.
- **The plan was dropped for another reason,** such as low priority: the topic may still be suggested. Its entry names the plan and that reason.

## Groups

| Group | What belongs there | Limit |
| --- | --- | --- |
| Explore | A real choice, worth a session or more. Includes a topic that would change an open plan's scope, order or method | Up to 5, ranked, across all projects |
| Quick checks | Under an hour, easy to undo, no design choice | Up to 5, not ranked |
| Already under way | A `chosen` recommendation covers it, or an open plan the sources would not change. Name any new evidence for or against a chosen one | One line each |
| Already decided | The owner declined or settled it, or its recommendation is `declined` or `done`. Say when and where, and name any new evidence against that decision | One line each |

- Five is a limit, not a target. List a candidate that misses a limit in one line under `## Considered, not listed`, with the reason.
- A topic stays under Already decided unless the owner reopens it. "Record a choice" in `references/choices.md` says how. A line under `## Owner's corrections` that reopens an idea overrides only decisions made before it. A later decision wins, in a plan or as a `declined` or `done` status; when the dates are the same, the recommendation file's status wins.
- A topic that fits no group, such as one that takes two hours or a short one that needs a design choice, goes under `## Considered, not listed`, with the reason.
- When a project has nothing under Explore, say so in one line there.
- A small edit to an open plan, less than a session's work, is not Explore. List it under `## Considered, not listed`, naming the plan.
- A short command that would be the first step of an Explore entry stays in that entry; it is not a quick check as well.

## The short online check

This answers one question for a few facts: is it still true? Finding out what is unknown about a topic is research, a later stage.

- Take at most eight Explore candidates. When there are more, take the eight that come first by "Order" below, and list the rest under `## Considered, not listed` as not checked. For each, check up to three facts that would change or sink the recommendation if they were wrong, such as a current default, a price, a license or whether a command exists.
- For a quick check that depends on a setting, a command or a price, check that one fact.
- Before suggesting that something be built, check whether a tool the project uses already does it.
- Use primary sources, as "Web pages" in `stages/_shared/projects-and-web-pages.md` says.
- A fact an earlier run checked on the same day need not be checked again.
- Mark each fact `confirmed`, `corrected` or `not confirmed`, with a link and the date. When a page bears out only part of it, write two lines, one for each part.
- When a fact holds only from some version, give that version, and run the tool's own version command to see which one the owner has. When it depends on something you may not read, such as a setting, say so where you rely on it, and make reading it the start of the first step. Never tell the owner they already have something you have not seen. With no web access, mark every fact `not checked`, and say so first in the report.
- A corrected fact can move a candidate to another group, drop it, or change what it suggests. Then say which part the claims still support and which part is your own judgment. Never repeat the source's outdated version as true.

## Order

Put every candidate you checked in one order before applying the limit of five, so that the five listed are the strongest and not the first ones found. Order by judgment, weighing in this sequence:

1. The likely effect on a goal or measurement in the project's profile. When the measurement is not quite what the owner cares about, such as requests when they care about the bill, say how far apart the two are.
2. The strength of the evidence: measured in the project or confirmed online, then separate sources that agree, then one source's word.
3. The cost of the first step, which is what it takes to find out that the idea is wrong.

The owner's priorities in `subject.md` decide close calls, and the entry says when they did. They do not lift a weakly supported idea over a well supported one.

Say why each entry is above the next one, and what would move it. Mark neighbors that could swap as a close call.

## The shortlist file

`<subject folder>/03-ranking/shortlists/<YYYY-MM-DD>.md`. The reasoning file has the same name. Add `-2`, `-3` when the name is taken in `shortlists/` or in `reasoning/`, where an unfinished run leaves its file. The shortlist is an overview: what a recommendation file or the reasoning file says is linked or named by its topic, not repeated. This example is invented:

```markdown
# Shortlist, 2026-12-28

- Settled: not yet
- Model: <model>
- Procedure: research-bots@<short commit>

## Explore

| # | Recommendation | Project | Type | Disagreement | Origin | File |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Move courier polling to a jobs table | Parcel tracker | practice to change | none | Request count, one video, plan k3x9 | [file](../recommendations/courier-jobs-table.md) |
| 2 | Send delivery alerts in batches | Parcel tracker | practice to change | D1, depends | One page | [file](../recommendations/batch-alerts.md) |

- 1 is above 2 because it has the larger effect on requests per day. Close call: a complaint about alerts would swap them.
- 2 is last because no figure supports it yet.

This order is a judgment; another run may differ.

## Quick checks

- Parcel tracker: turn on compression for label images (T4). Confirmed: the setting exists. <link>, 2026-12-28. Undo it if labels print less clearly.

## Already under way

- Nothing.

## Already decided

- Hosted queue (Parcel tracker): declined 2026-11-02, plan p7w2. No new evidence.

## Considered, not listed

- Nothing.

## No match

- Choosing a font for printed labels (T5): nothing in the project's goals or work.
```

| Part | Rule |
| --- | --- |
| `Settled` | `not yet` until the owner has chosen, declined or left every Explore entry, then the date. While some are open, name by position the ones the owner chose to leave: `not yet; left: 2`. With no Explore entry, the date it is written |
| `Procedure` | The line `python3 -I _tools/records/procedure_line.py 03-ranking` prints |
| `Type` | The `Type` line of its recommendation file. It never affects the order |
| `Disagreement` | Each disagreement that affects the entry, or `none`, as "Disagreements" in `references/reasoning.md` says |
| `Origin` | Where the idea came from, in a few words, with what decided its rank first: how many sources, any plan or measurement, and `mostly the agent's idea` when that is so |
| Every line outside Explore | Its topic's number in brackets, such as `(T4)`, instead of its claims, with any disagreement that affects it: `(T4; D1, depends)`. Every topic is on one line; a line may name several, as in `(T7, T9)`. A line that rests on no claim from this run, such as an old decision with no new evidence, names none |
| A quick check | Its project, what to do, its topic, the fact checked online with its link and date, and what would show it is not worth keeping. When it would disturb a change still being measured, say to wait |

Keep every heading, and write `- Nothing.` under one with no entry.
