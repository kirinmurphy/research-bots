# Recommendation files

One file for each recommendation, kept across runs, so that a later run knows what the owner chose or declined. Every Explore entry has one. A quick check gets one only when the owner chooses or declines it, written from its line in the shortlist and its topic's claims in the reasoning file of the same name. A shortlist with no reasoning file names the claims itself.

## The file

`<subject folder>/03-ranking/recommendations/<short-name>.md`. The short name is a few words in lower case with hyphens, and never changes, because other files refer to it. This example is invented:

```markdown
# Move courier polling to a jobs table

- Target: project: parcel-tracker
- Type: practice to change
- Status: suggested
- Procedure: research-bots@<short commit>

## Where this comes from

- **The sources say:** one video says a Postgres jobs table can take a team that already runs Postgres a long way.
- **Sources disagree:** none found in reasoning/2026-12-28.md
- **Your project shows:** polling causes most of the 4,100 daily requests, and Postgres is already there.
- **The agent added:** start with courier polling. The video names no first use.
- **What decided its rank:** your request count, more than the video.
- **Past decisions:** open plan k3x9 covers polling, and this would change its method. Closed plan p7w2 turned down a hosted queue as too costly; this one runs in the database the project already has. Searched "queue", "polling" and "jobs".

## Claims

- yt-INVENTEDvid, findings.md, claim 1: A Postgres jobs table can take a team that already runs Postgres a long way.
  - Quote: "If you already run Postgres, a jobs table with row locks will carry you a long way."

## Checked online

- confirmed: row locks can skip locked rows. <link>, 2026-12-28

## Cost and traps

Half a day. Old jobs must be removed, or the table grows.

## First step

Move one courier to a jobs table on a test copy. Stop if requests do not fall by a third; that number is the agent's judgment.

## History

- 2026-12-28: suggested in shortlists/2026-12-28.md
```

| Part | Rule |
| --- | --- |
| `Target` | Its kind, then its name: `project: ` and the project's profile name |
| `Type` | `tool to try`, `practice to change` or `experiment to run`, as "Types" below says |
| `Status` | `suggested`, `chosen`, `declined` or `done` |
| `Procedure` | As in the shortlist, for the last run that changed the file |
| `## Where this comes from` | Six lines, in the order shown, so that the owner sees at once how much of the idea is research and how much is yours. The next table says what goes in each |
| `## Claims` | The claims the recommendation rests on, at least one and about five at most. Each line gives the source id, the findings file's name, the claim number and the claim, with one of its quotes under it, all copied exactly from the findings file |
| `## Checked online` | One line for each fact, as "The short online check" in `references/shortlist.md` says |
| `## Cost and traps` | What the first step takes, what running it costs, and what is easy to get wrong |
| `## First step` | One step that tests the recommendation itself, and the result that would stop it. It must respect the traps named above it: when another change is still being measured, a step that only reads may go ahead, and one that changes something waits. When the number to stop at is your own judgment, say so |
| `## History` | One dated line for each time it was suggested, its status changed, the owner left it after reopening it, the owner decided on research about it, or a first step that research had changed was rewritten, as "What may change" says. It names the shortlist, not the position, or the answer research wrote |

| Line | Rule |
| --- | --- |
| The sources say | Only what the claims below say, and how many separate sources say it. Name one that argues against the idea, and advice the online check found outdated |
| Sources disagree | One line for each disagreement in this run that affects the idea: its number, the reasoning file, the label, the question, and the side this idea is on. For example: `D1 in reasoning/2027-01-10.md, depends. Should delivery alerts be sent in batches? This idea is on Yes, for routine updates.` Write `both` for an idea on both sides. With none, `none found in reasoning/<name>.md`. For a run with no reasoning file, `not recorded for shortlists/<name>.md` |
| Your project shows | The goal, measurement or open work it bears on, with the figure. Write `nothing measured` when no figure supports it |
| The agent added | Every step from what the sources say and your project shows to the recommendation that neither one states: a new use, a different number, an assumption that a problem happens here too. When the sources do not recommend the recommendation itself, say so. Write `nothing` only when a source recommends exactly this |
| What decided its rank | Which counted most: the sources, your project or what you added. When it is what you added, say that plainly |
| Past decisions | What "Look for past decisions" in `references/shortlist.md` asks for |

## Types

The type says what the owner would have if the idea works out. Give one to every Explore entry, and to a quick check when its file is written.

| Type | What the owner would have |
| --- | --- |
| `tool to try` | A named tool, protocol or convention from outside that the project does not use yet |
| `practice to change` | A different way of working or building with what is already there |
| `experiment to run` | An answer that decides something, with nothing adopted yet |

Every first step is a test, so that alone does not make an experiment: ask what a good result leads to. When two fit, take the first in the table. A file without a type gets one when it is next suggested; one the owner has decided on stays without.

## Statuses

The owner decides; you write the change, and add a dated History line, with the reason when declined.

| Status | Meaning |
| --- | --- |
| `suggested` | Waiting for the owner. An idea they leave stays here |
| `chosen` | The owner wants to pursue it. It does not mean work has begun |
| `declined` | The owner said no |
| `done` | The owner said it is finished |

## When a topic matches an earlier file

It matches when both would change the same thing in the same project. When you are not sure, treat it as a match, follow the row for that file's status, and name the doubt in the report. Do not make a second file.

| The file's status | What to do |
| --- | --- |
| `suggested` | Use the same file, and bring it up to date with new claims or facts. It must earn its place again. Add a `suggested in` History line only if it makes the shortlist |
| `chosen` | List it under Already under way, with any new evidence. Leave the file as it is. When a closed plan shows that the project has finished or dropped it, say so on that line, and ask in the report whether to mark it `done` or `declined` |
| `declined` or `done` | List it under Already decided. Leave the file as it is |

Before using a `suggested` file again, look at each source it cites in the parsing index:

- **Parsed again since:** copy its claims afresh from the findings file the row names now, and drop one that is no longer there.
- **Marked ` (rejected)`:** drop its claims.

If that would leave none, keep them, do not suggest the idea, and add the History line `<date>: not suggested: <why>`.

## What may change

| When | What you may change |
| --- | --- |
| While `suggested` | Any section and the `Procedure` line. When you rewrite `## First step` and a research answer had changed it, add the History line `<date>: first step rewritten` |
| Once the owner has decided | Only the status, when the owner changes it. The first step stays as it was, so that a result can be compared with it. When the owner went ahead with a changed first step, the answer named in the newest such History line holds the step that counts, until a later line says `suggested in` a shortlist or `first step rewritten`: then the step in this file counts. Reopening the idea alone does not change which step counts |
| At any status | New History lines. Old ones stay, except for an entry removed from its shortlist in the conversation, and as below |

**A run that stopped early** leaves files with a History line that names a shortlist that does not exist. Before a new run writes a recommendation file or a shortlist, look at every History line, not only the newest, and change each such line to `<date>: suggested in a run that did not finish`, and say so in the report. Do it first, because the new shortlist may take the missing one's name and make those lines look true. Then treat the files like any other recommendation.
