# Reasoning files

How one ranking run got from claims to its shortlist: what the sources say together, where they disagree, where every claim went, how the candidates compare and what moved. The shortlist stays the short overview; this file is where its reasons can be checked.

## The file

`<subject folder>/03-ranking/reasoning/<name>.md`, with the same name as its shortlist. This example is invented, and continues the one in `references/shortlist.md` with a later run:

```markdown
# How the shortlist of 2027-01-10 was reached

- Procedure: research-bots@<short commit>
- Compared with: 2026-12-28

## What the sources say together

- **Agree:** two separate sources say to send alerts in batches (T2).
- **Disagree:** a third says batching annoys customers (D1).
- **Only one source:** a jobs table can replace polling, up to a limit (T1); courier replies can be cached (T3).

## Where sources disagree

### D1. Should delivery alerts be sent in batches?

- Yes: web-invented-page 6; web-invented-two 1
- No: yt-INVENTEDvid 9
- Label: depends. Yes for routine updates; no for a failed delivery, which the customer must act on
- Based on: the agent's reading; no source states the condition
- Affects: T2 (Yes)

## Topics

| # | Topic | Project | Where it went | Claims for | Claims against | Claims on method |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Use a jobs table instead of polling | parcel-tracker | Under way: courier-jobs-table | yt-INVENTEDvid 1, 4 | yt-INVENTEDvid 2 | yt-INVENTEDvid 3, 5 |
| T2 | Send delivery alerts in batches | parcel-tracker | Explore: batch-alerts | web-invented-page 6; web-invented-two 1 | yt-INVENTEDvid 9 | none |
| T3 | Cache courier replies | parcel-tracker | Explore: cache-courier-replies | yt-INVENTEDvid 8 | none | none |
| T4 | Compress label images | parcel-tracker | Quick check | web-invented-page 4 | none | none |
| T5 | Choose a font for labels | none | No match | web-invented-page 7 | none | none |

## Claims in no topic

- Describes how a product works and suggests nothing to do: yt-INVENTEDvid 6, 7; web-invented-page 1, 2, 3, 5
- Predicts something with nothing to decide yet: web-invented-two 2

## How the candidates compare

| Candidate | Effect | Evidence | Cost of the first step |
| --- | --- | --- | --- |
| batch-alerts | Medium: alerts are a fifth of daily requests | Several sources: two for, one against | Low: two hours |
| cache-courier-replies | Unknown: repeated replies are not counted | One source | Low: half a day |

## What moved

- batch-alerts: New source: web-invented-two agrees
- cache-courier-replies: Judged again: no new source or figure
- courier-jobs-table: Your decision: chosen 2026-12-28

## Sources read

- yt-INVENTEDvid, findings.md
- web-invented-page, findings.md
- web-invented-two, findings.md (new)
```

Keep every heading, and write a claim as its source's id and number, with `;` between sources. Topic and disagreement numbers mean something only within one run.

| Part | Rule |
| --- | --- |
| `Procedure` | As in the shortlist |
| `Compared with` | The name of the newest earlier shortlist, or `none` on a subject's first run |
| What the sources say together | Three to seven lines, each marked `Agree`, `Disagree` or `Only one source`, and naming its topics or disagreements in brackets. Sources by the same speaker or with the same origin count as one |
| Where sources disagree | One heading for each disagreement, as "Disagreements" below says. With none, `- None found.` |
| Topics | One row for each topic and project, so a topic that fits two projects has two rows. The next table lists what `Where it went` can say. `Claims against` argue against the idea. `Claims on method` only say how to do or test it. Several topics may name the same recommendation |
| Claims in no topic | Claims that suggest no decision to anyone, grouped under a few shared reasons. One that suggests a decision no project needs belongs to a `No match` topic instead. When the owner named only some projects, a claim that bears only on another one goes here, under the reason `For a project not in this run`. With none, `- None.` |
| How the candidates compare | Every Explore entry, and every other candidate checked online, by its short name, or its topic number when it has no file. Each cell starts with a word from the list below, then `:` and the fact behind it |
| What moved | One line for every idea under Explore in this shortlist or the one compared with: its short name, the cause from the list below, then the detail. Positions are not repeated here. On a first run, `- Nothing to compare with.` |
| Sources read | Every source read, with the name of its findings file, which says what each claim number means. Add ` (new)` when no earlier run with a shortlist names that source with that file |

| `Where it went` | Use it for |
| --- | --- |
| `Explore: <short-name>` | An entry under Explore |
| `Quick check` | A quick check |
| `Under way`, `Decided` | Already under way, Already decided |
| `Not listed: candidate` | An idea checked online that then missed the limit or was dropped |
| `Not listed` | Anything else under Considered, not listed |
| `No match` | A decision no project needs |

In every group, a topic whose recommendation file exists when the run ends has its short name last, as in `Not listed: candidate: <short-name>`.

| Compared on | The words |
| --- | --- |
| Effect | `High`, `Medium`, `Low` or `Unknown` |
| Evidence | `Measured` (in the project), `Confirmed online`, `Several sources`, `One source`, or `No source` for an idea that is your own |
| Cost of the first step | `Low`, `Medium` or `High` |

| Cause of a move | Use it when |
| --- | --- |
| `New source` | A source read for the first time bears on it |
| `New project figure` | A measurement in the project changed |
| `Corrected fact` | The online check changed a fact it rests on |
| `Your decision` | The owner chose, declined or finished it, or asked for the change |
| `Not in this run` | The owner did not ask to rank its project this time. Also for its return in the next run that does |
| `Judged again` | Nothing outside the run changed for this idea, even when the others rose or fell past it. This is the honest answer then; do not look for a better-sounding one |

## Disagreements

A disagreement is claims in two stored sources, by the same speaker or not, that cannot both be followed, or cannot both be true, as they are stated. A different emphasis is not one.

Write it as a question with two sides, each named in a word or two, such as `Yes` and `No`, or `Batch` and `Send at once`. Then give it one label:

| Label | Use it when | What the line must say |
| --- | --- | --- |
| `depends` | Both sides hold, under different conditions | The condition for each side. When you cannot name one, it is `unresolved` |
| `superseded` | The same speaker changed their mind, or what the older claim describes has changed since, such as a version, a price or a product | Which side holds now, what changed, and both dates |
| `unresolved` | Neither fits | What would settle it. It may become a topic, and be suggested as an experiment, if it earns its place like any other |

- `Based on` names the claims that support the label, or says that it is your reading.
- A later date alone does not make a claim win: two opinions a month apart are still two opinions.
- A source's date is the `Published` line in its `source.md`. Where that is missing, write `date not recorded`, and use `superseded` only when a source says itself that it replaces the other claim, or the online check shows what changed. The day a source was taken in says nothing about its age.
- Compare the speakers the findings name. Without names, two sources count as the same speaker only when their findings say so. A record's `Publisher` line is only a hint.

**Look twice:** while you group claims into topics, and again once every entry is placed. The second time, ask of every two entries, in any group, whether following both would have the owner do opposite things.

**No conflict.** A claim can count against an idea while both stay true, such as a cost that comes with a benefit. When a topic has claims for and against it from different sources and none of them conflict, write `- T3: no conflict: <reason>` under Where sources disagree.

**Affects** lists every topic that holds one of the claims, for or against, with its side in brackets: the side its `Claims for` are on, or `both` when they are on both sides or on neither. A recommendation whose topics are on different sides is `both`.

**Every affected entry names the disagreement,** in every group:

| Where | What it says |
| --- | --- |
| The Explore table's `Disagreement` column | `D1, depends`, or `none` |
| Any other shortlist line | The same, after its topic: `(T4; D1, depends)` |
| Either, when listed entries rest on the other side | Every one of them, by its position under Explore or its topic number elsewhere: `D1, depends; other side: Explore 1, T6` |
| The recommendation file of an Explore entry | A `Sources disagree` line, as `references/recommendations.md` shows |

An entry in two disagreements names both, with ` / ` between them: `D1, depends; other side: Explore 1 / D3, unresolved`. An entry that is `both` names no other entry, and no other names it.

## The check

```bash
python3 -I stages/03-ranking/reasoning-check/check_reasoning.py <subject folder> <name>
```

Run it before the shortlist is written, and again after. Correct what it names and run it until it exits with 0; a shortlist that has not passed is not finished. On exit code 2 it did not run: correct what its message names. The second run also prints each idea's earlier and current position, for the report.

It proves that nothing recorded was left unlinked. It cannot see a disagreement you did not write down, or a claim in the wrong place. Never put a claim somewhere, or leave it out of a topic it bears on, only to make the check pass or to avoid naming a disagreement.
