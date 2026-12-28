# Recommendation files

One file for each suggestion, kept across runs, so that a later run knows what the owner chose or declined. Every Explore entry has one. A quick check gets one only when the owner chooses or declines it, written from its line in the shortlist and the claims that line names.

## The file

`<subject folder>/03-ranking/recommendations/<short-name>.md`. The short name is a few words in lower case with hyphens, and never changes, because other files refer to it. This example is invented:

```markdown
# Move courier polling to a jobs table

- Target: project: parcel-tracker
- Status: suggested
- Procedure: research-bots@<short commit>

## Why

Polling causes most of the daily requests, and the project already runs Postgres.

## Origin

One video, and the open plan k3x9, which this would change.

## Claims

- yt-INVENTEDvid, findings.md, claim 1: A Postgres jobs table can take a team that already runs Postgres a long way.
  - Quote: "If you already run Postgres, a jobs table with row locks will carry you a long way."

## Checked online

- confirmed: row locks can skip locked rows. <link>, 2026-12-28

## Cost and traps

Half a day. Old jobs must be removed, or the table grows.

## First step

Move one courier to a jobs table on a test copy. Stop if requests do not fall by a third.

## History

- 2026-12-28: suggested in shortlists/2026-12-28.md
```

| Part | Rule |
| --- | --- |
| `Target` | Its kind, then its name: `project: ` and the project's profile name |
| `Status` | `suggested`, `chosen`, `declined` or `done` |
| `Procedure` | As in the shortlist, for the last run that changed the file |
| `## Origin` | The sources, and any plan or measurement it builds on. Name a plan dropped for a reason other than a "no", with that reason |
| `## Claims` | The claims the suggestion rests on, at least one and about five at most. Each line gives the source id, the findings file's name, the claim number and the claim, with one of its quotes under it, all copied exactly from the findings file |
| `## Checked online` | One line for each fact, as "The short online check" in `shortlist.md` says |
| `## Cost and traps` | What the first step takes, what running it costs, and what is easy to get wrong |
| `## First step` | One step that tests the suggestion itself, and the result that would stop it. It must respect the traps named above it: when another change is still being measured, wait for that first. When the number to stop at is your own judgment, say so |
| `## History` | One dated line for each time it was suggested or its status changed. It names the shortlist, not the position |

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
| `chosen` | List it under Already under way, with any new evidence. Leave the file as it is |
| `declined` or `done` | List it under Already decided. Leave the file as it is |

Before using a `suggested` file again, look at each source it cites in the parsing index:

- **Parsed again since:** copy its claims afresh from the findings file the row names now.
- **Marked ` (rejected)`:** drop its claims. If that would leave none, keep them, do not suggest the idea, and add a History line saying why.

## What may change

| When | What you may change |
| --- | --- |
| While `suggested` | Any section and the `Procedure` line |
| Once the owner has decided | Only the status, when the owner changes it. The first step stays as it was, so that a result can be compared with it |
| At any status | New History lines. Old ones stay, except as below |

**A run that stopped early** leaves files with a History line that names a shortlist that does not exist. Before a new run writes a recommendation file or a shortlist, look at every History line, not only the newest, and change each such line to `<date>: suggested in a run that did not finish`, and say so in the report. Then treat the files like any other suggestion.
