---
id: ix8i4hoe
next_action: Pull request 27 merged before its review. Run /plan-review on this plan; open the trial's page it names under Not tested, say whether the explanations and idea types make sense, then approve the merged work. Merge pull request 28, which holds the review's small fixes.
blocked_by: []
depends_on: []
related: [frc50xez, 1e5moj03, j7bymsx8, ar2oc5nr, vk3t8m2z, ayjubbfg]
reviewed_commit: 9088a9f99165c4511fd876f5504d1041469f46d9
worktree: show-how-recommendations-were-reached
case_study: write
---

# See how each recommendation was reached, from source to decision

## Summary

The owner gets recommendations but cannot follow how they were reached: what the sources say together, why one idea ranks above another, where sources contradict each other, what happened to the claims nobody mentions, and what changed since the last run. This plan fixes that in two parts, in one pull request:

1. **Record the reasoning.** Each ranking run writes a second file beside its shortlist, with a summary across sources, the disagreements between them, a place for every claim, a comparison of the candidates and what moved. Every entry a disagreement touches names it, and every suggestion says whether it is a tool to try, a practice to change or an experiment to run. A script checks that nothing was left out.
2. **Show the whole workflow.** The review page, which shows only intake today, covers all four stages. The owner can follow links from a source to its claims, the ideas they fed, the research and the decision, and back again.

The recording comes first, because the page can only show reasoning that was written down.

## Terms

| Term | Meaning here |
| --- | --- |
| Claim | One thing a source says, with its exact quote, numbered in a findings file |
| Topic | A decision worth thinking about, drawn from claims in one or more sources. Topics are grouped again on every run |
| Recommendation, or idea | A topic applied to one project, kept in its own file across runs |
| Shortlist | The dated overview one ranking run writes |
| Group | Where ranking puts a topic: Explore (ranked, up to five), Quick checks, Already under way, Already decided, Considered but not listed, or No match. `stages/03-ranking/references/shortlist.md` (Groups) defines each |
| Entry | One line of a shortlist, in any group. The ranked ones under Explore are suggestions |
| Disagreement | Claims in two stored sources, by the same speaker or not, that cannot both be followed, or cannot both be true, as they are stated. A different emphasis is not one |
| Candidate | An idea checked online and put in order, whether or not it makes the shortlist. At most eight in a run |
| Reasoning file | New: the record of how one run got from claims to its shortlist |
| Review page | `<storage>/viewer.html`, one local file built by `_tools/viewer/build_viewer.py` |
| `<storage>`, `<subject folder>` | The owner's content folder outside this repository, and one subject's folder in it. `setup/AGENTS.md` says how to find them |
| ICM | Interpretable Context Methodology, the folder method this repository follows |

## Context

The owner took in six videos on 2026-12-29 and ranked again. They then said that they see conclusions without the logic behind them, that the ranking of claims is opaque, that they cannot tell how the research has evolved, and that the review page shows only intake.

On 2026-12-30 they reviewed that shortlist with an agent and added a worry: opposing claims get used in different places without the conflict showing. It had happened. Sources split on whether an agent's setup should keep gaining rules. The shortlist's first suggestion, to turn repeated review findings into automatic checks, takes a claim from the side that adds: fix the environment after every mistake. Its first quick check, to look for outdated instructions, takes claims from the side that prunes. The two may well fit together, by enforcing in code and pruning what is only written down, but neither mentions the other, so the owner could not tell.

### Current state

Measured in the owner's `programming` subject, whose newest ranking run is from 2026-12-29. The counts and the repository were checked again on 2026-12-30, at the commit in `reviewed_commit`:

| The owner wants | What exists |
| --- | --- |
| What the sources say together | A summary in each findings file; nothing across sources |
| Where sources disagree | A rule to name, inside an idea's own entry, a source that argues against it. Nothing compares one entry with another |
| What sort of suggestion each one is | Nothing: a tool to try looks the same as a habit to change |
| What happened to each claim | The newest shortlist read 312 claims. 72 are cited by number, in it or in the recommendation files it links to. The other 240 have no recorded outcome. The 11 lines under `## No match` name no claims |
| Why the order is what it is | One sentence comparing each entry with the next. How each candidate did on effect, evidence and cost is not written down |
| What changed between runs | Three shortlists to compare by hand, and a History section in each recommendation file |
| One place to look | The review page reads `<storage>/01-intake/`, which every subject shares, and nothing in the subject folders |

There are two subjects now. `consulting` was added on 2026-12-30. It has parsed two of the same 16 sources, taking 20 claims from each, and has never been ranked. So one source can have a findings file with the same name in two subjects, where claim 1 says two different things, and a subject can have nothing in its later stages.

The rules for judging already exist: `stages/03-ranking/references/shortlist.md` orders candidates by effect, then evidence, then the cost of the first step. What is missing is the record of applying them.

Some links between stages are already stored in a fixed shape, so the page can follow them:

- A recommendation names its claims by source, findings file and number, under `## Claims`.
- A research answer names its recommendation on its `Suggestion` line.
- A recommendation's History names its shortlists and its answer.
- A script has checked that each quote appears exactly once in its stored source.

## Goals

- After a ranking run, the owner can read in one place what the sources say together, where they disagree, and how that led to the list.
- No two entries rest on opposite sides of a disagreement without both saying so.
- The owner can tell at a glance which suggestions are tools to try.
- Every claim a run read has a recorded outcome, so "judged not useful" can be told apart from "overlooked".
- The owner can see how each candidate did on effect, evidence and cost, and why an idea moved since the last run.
- From any item on the review page, the owner can go to what it came from and what it led to, across all four stages.
- The page shows where the workflow stands and what is waiting for the owner.

## Non-goals

- A numeric score. [ADR 0020](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) turned one down because it hides the judgment it rests on.
- Changing how ideas are judged, or the limits on each group. How much each claim counts is in "Let well-supported, current claims decide what to explore" (`ar2oc5nr`).
- A list of every tool the sources name. "See every notable tool the sources name" (`j7bymsx8`) covers it.
- Labels on single claims for tool, practice or experiment. Only suggestions get one.
- Dates, speakers and channels for sources. "See how old, how independent and how well supported each claim is" (`frc50xez`) adds them; "What waits for dates and speakers" below says what this plan does without them.
- Topics that last between runs. A topic's number means something only within its run.
- Writing reasoning for past runs. It was not recorded, and inventing it now would mislead.
- Editing, choosing or declining on the page. It stays read-only.
- A server, a published page, or anything that loads from the network.
- Recording whether a finished recommendation helped. "Review recommendations after they are acted on" (`vk3t8m2z`) covers that.

## Proposed design

### How the pieces connect

These are the main links the stages store. The page works out the way back from each, so no new link has to be written in both directions. A recommendation's History also names its shortlists and its answer; the page accepts a link from either side.

```mermaid
flowchart LR
  claim[Claim] -->|quotes| source[Stored source]
  reasoning[Reasoning file] -->|places| claim
  reasoning -->|explains| shortlist[Shortlist]
  shortlist -->|lists| idea[Recommendation]
  idea -->|rests on| claim
  answer[Research answer] -->|answers a question about| idea
  idea -->|records in History| decision[Owner's decision]
```

### Part 1: the reasoning file

`<subject folder>/03-ranking/reasoning/<name>.md`, with the same name as its shortlist. The shortlist stays the short overview. This example is invented, and continues the parcel-tracker example in `stages/03-ranking/references/` with a later run:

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

| Part | Rule |
| --- | --- |
| What the sources say together | Three to seven lines, each marked `Agree`, `Disagree` or `Only one source`, and naming its topics or disagreements. Sources by the same speaker or with the same origin count as one, as ranking already says |
| Where sources disagree | One heading for each disagreement, as "Disagreements" below says. With none, `- None found.` |
| Topics | One row for each topic and project, so a topic that fits two projects has two rows. `Where it went` is `Explore: <short-name>`, `Quick check`, `Under way`, `Decided`, `Not listed: candidate` (checked online, then missed the limit), `Not listed` or `No match`. In every group, a topic that has a recommendation file ends with its short name, as in `Not listed: candidate: <short-name>`, so that the check can find the file. `Claims against` are claims that argue against the idea. Several topics may name the same recommendation |
| Claims in no topic | Claims that suggest no decision to anyone, grouped under a few shared reasons. A claim that suggests a decision no project needs belongs to a `No match` topic instead. When the owner named only some projects, a claim that bears only on another one goes here, under the reason `For a project not in this run`, so that it is not taken for useless |
| How the candidates compare | Every candidate, listed or not, by its short name, or its topic number when it has no file. Each cell starts with a word. Effect: `High`, `Medium`, `Low` or `Unknown`. Evidence: `Measured` (in the project), `Confirmed online`, `Several sources`, `One source` or `No source`, for an idea that is the agent's own. Cost: `Low`, `Medium` or `High`. The fact behind it follows |
| What moved | One line for every idea under Explore in this shortlist or the one compared with. The cause is `New source`, `New project figure`, `Corrected fact`, `Your decision`, `Not in this run` or `Judged again`, then the detail. `Not in this run` is for an idea whose project the owner did not ask to rank this time, and for its return in the next run that does rank it. `Judged again` is the honest answer when nothing outside the run changed. The positions are not repeated here: they are in the two shortlists. On a subject's first run, the `Compared with` line says `none`, and this part says `- Nothing to compare with.` |
| Sources read | Moves here from the shortlist, because it says which findings file each claim number belongs to. Earlier shortlists keep theirs |

**One home for each fact.** The reasoning file owns which claims a topic rests on, what a disagreement is about, and which sources were read. The shortlist owns the order. A shortlist line outside Explore names its topic, such as `(T4)`, instead of repeating claims. A line that rests on no claim from this run, such as an old decision with no new evidence, names none. A topic's group shows in both files, so the check compares them. A recommendation file keeps its own few claims with their quotes, because it lasts longer than any run.

**When the owner changes the list** in the conversation, the run corrects the reasoning file along with the shortlist and runs the check again. Both files are fixed once the shortlist is settled.

### Disagreements

Each disagreement is a question with two sides, named in a word or two (`Yes` and `No`, or `Batch` and `Send at once`), and one label:

| Label | Use it when | What the line must say |
| --- | --- | --- |
| `depends` | Both sides hold, under different conditions | The condition for each side. When you cannot name one, it is `unresolved` |
| `superseded` | The same speaker changed their mind, or what the older claim describes has changed since, such as a version, a price or a product | Which side holds now, what changed, and both dates |
| `unresolved` | Neither fits | What would settle it. It may become a topic, and be suggested as an experiment to run, if it earns its place like any other |

A later date alone does not make a claim win: two opinions a month apart are still two opinions. `Based on` names the claims that support the label, or says that it is the agent's reading.

Disagreements are looked for twice: while claims are grouped into topics, and again once the entries are placed, by asking of every two entries whether following both would have the owner do opposite things. The second look is the one that would have caught the case in Context, which `depends` then settles.

**Claims for and against that do not conflict.** A claim can count against an idea while both stay true, such as a cost that comes with a benefit. That is not a disagreement. Write `- T3: no conflict: <reason>` under Where sources disagree instead.

**Sides.** `Affects` gives each topic's side in brackets: the side its `Claims for` are on, or `both` when they are on both sides or on neither. A recommendation whose topics are on different sides is `both`. An entry that is `both` names the disagreement and no other entry, and no other entry names it.

Like topics, disagreement numbers mean something only within one run.

**Each affected entry names the disagreement,** in every group:

| Where | What it says |
| --- | --- |
| The Explore table in the shortlist | A `Disagreement` column: `D1, depends`, or `none` |
| Any other line in the shortlist | The number beside its topic, `(T4; D1, depends)` |
| Either of those, when other listed entries rest on the other side | Every one of them, by its position under Explore or its topic number elsewhere: `D1, depends; other side: Explore 1`, or `(T4; D1, depends; other side: T6)` |
| The recommendation file | A new line under `## Where this comes from`, after "The sources say": `- **Sources disagree:** D1 in reasoning/2027-01-10.md, depends. Should delivery alerts be sent in batches? This idea is on Yes, for routine updates.` With none, `- **Sources disagree:** none found in reasoning/2027-01-10.md`. The file's name says which run the number belongs to |

An entry in two disagreements names both, separated by ` / ` in the shortlist, as in `D1, depends; other side: Explore 1 / D3, unresolved`, and on a line each in its file.

A recommendation the owner has already decided on keeps its file as it is, and only its shortlist line names the disagreement.

### What sort of suggestion it is

Each Explore entry has a type, on a `Type` line under `Target` in its recommendation file and in a column of the Explore table. It says what the owner would have if the idea works out:

| Type | What the owner would have |
| --- | --- |
| `tool to try` | A named tool, protocol or convention from outside that the project does not use yet |
| `practice to change` | A different way of working or building with what is already there |
| `experiment to run` | An answer that decides something, with nothing adopted yet |

Every first step is a test, so that alone does not make something an experiment. Ask what a good result leads to: using a tool from outside, working differently, or only knowing something. When two fit, take the first of the three, in the table's order. Quick checks have no type, because they are too small to need one. The type never affects the order, and no type has a share of the five places. A file from before this change gets its `Type` when it is next suggested, or when a quick check is chosen and its file is written; a decided one stays without.

### What waits for dates and speakers

Everything in this plan can be built now. Two parts get better once "See how old, how independent and how well supported each claim is" (`frc50xez`) is built, with no change to the format here:

- **Dates.** That plan adds a `Published` line to a source's record, `source.md`, which becomes an input to ranking here. Where the line is missing, write `date not recorded`. Then use `superseded` only when a source says itself that it replaces the other claim, or the online check shows what changed. The day a source was taken in says nothing about its age.
- **Speakers.** It also adds a `Speakers` line to each new findings file, and a `Publisher` line to each new record. "See how old and how well supported every stored claim is, without parsing the sources again" (`1e5moj03`) adds dates, speakers and channels to what is already stored. Compare speakers first, and use the publisher only as a hint. Where both are missing, sources count as the same speaker only when their findings say so.

### The completeness check

This runs twice, before the shortlist is written and again after:

```bash
python3 -I stages/03-ranking/reasoning-check/check_reasoning.py <subject folder> <name>
```

It reads the reasoning file, the parsing index, the findings files that index names, the recommendation files, the shortlist compared with and, on the second run, this run's own shortlist. It changes nothing, prints one line for each problem, and uses the quote check's exit codes: 0 for complete, 1 for problems, 2 when it could not run. It reports:

- a word outside the fixed lists: where a topic went, the first word of a comparison cell, the cause of a move, or a disagreement's label;
- a claim with no place, or both in a topic and under Claims in no topic;
- a claim or source that does not exist, or whose findings were rejected;
- a topic under Explore with no recommendation file, or the file of an Explore entry citing a claim that none of its topics holds. Other files may cite claims from earlier runs;
- a topic marked Explore or `Not listed: candidate` that is missing from the comparison;
- a source the parsing index names, and does not mark ` (rejected)`, that is missing from Sources read or listed there with another findings file;
- an idea missing from What moved;
- a topic with claims for and against it from different sources that is in no disagreement and has no `no conflict` line;
- a disagreement with a side that has no claims, a topic missing from `Affects` that holds one of its claims for or against, or a topic given a side its `Claims for` are not on;
- the file of an Explore entry, still `suggested`, whose Sources disagree line does not name this run, or differs from this run's disagreements in number, label or side. Other files keep the line of the run that last suggested them;
- an Explore entry's file with no type, or an unknown one;
- once the shortlist exists:
  - a topic or idea the two files put in different groups;
  - a line that does not name a disagreement affecting its topic, or names one that does not affect it;
  - a label in the shortlist that differs from the reasoning file's;
  - a line that leaves out a listed entry on the other side of the same disagreement, or names a wrong one;
  - a type in the Explore table that differs from the recommendation file.

The parsing index is compared only on the first run, before the shortlist exists. After that, Sources read says what the run used. Otherwise a source parsed or rejected while the owner is still deciding would make a finished run fail.

When the second run reports a problem, correct the files and run it again before reporting to the owner. A shortlist that has not passed is not finished.

On the second run it also prints each idea's earlier and current position, for the report to use.

An agent cannot be trusted to account for several hundred claims by eye, which is the need [ADR 0008](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md) asks a script to have. The check proves that nothing recorded was left unlinked. It cannot find a disagreement nobody wrote down. That, and whether a claim was put in the right place, stay judgments.

### The report in the conversation

The first Explore entry in full, the short lines for the others and the quick checks stay. Three things are added, each copied or shortened from the reasoning file:

1. Before the entries: what the sources say together, then each disagreement that affects an entry: the question, the label in plain words and the entries on each side. The others are counted.
2. After the entries: the candidate comparison, and what moved, with the positions the check printed.
3. At the end: the path of the review page, and which run to open on it.

### Part 2: the review page

It stays one local file with no network access, built by the same command. Each item has its own address inside the page, such as `#/subjects/programming/claims/<source id>/<findings file>/11`, or `#/sources/<source id>` for a source, which belongs to no subject. The word `subjects` keeps a subject named `sources` from clashing. With an address for each item, the browser's Back and Forward buttons work, and an item can be bookmarked.

| View | Shows | Comes from | Led to |
| --- | --- | --- | --- |
| Overview | Intake once, because every subject shares it. Then the three later stages for each subject, with counts and how each idea's position changed from run to run. What is waiting for the owner comes first | Nothing: it is the start | Every item |
| Source | What the page shows today | The original address | Its claims, under the name of each subject that parsed it, or `Not parsed yet` |
| Claim | The claim, its quotes, kind and evidence, the date, channel, speakers and stake where they are recorded, and any disagreement it takes a side in | The quote, marked in the stored text | Topics and ideas in each run, or the reason it was in no topic |
| Run | The reasoning file and the shortlist together. Each disagreement links to its claims and to the entries on each side | Sources and claims read | Ideas |
| Idea | The recommendation with its type and any disagreement, and its history as a timeline | Claims, and the runs that suggested it | Research and the decision |
| Research | The answer and its second reader's points | The idea | The decision |

Every view except the overview has the same two panels, **Comes from** and **Led to**, and a strip that shows which stage it belongs to.

**Waiting for the owner** is worked out from files, never stored: copies not ready to use, and for each subject, the Explore entries of its newest shortlist that are still `suggested`, unless its `Settled` line says they were left or holds a date, which means that the owner has settled them all, chosen ideas with no research yet (marked optional) and answers with `Status: ready`.

**A subject with nothing in a stage** still shows that stage, with `Nothing here yet`.

**Which folders are subjects** follows `setup/AGENTS.md` (Find the subject folder): those directly inside storage that hold `subject.md` or `02-parsing/`. The page reads only the files each stage's contract names, so a folder such as the owner's `03-ranking/trial/` is left out. A subject folder that cannot be read is named on the page and in the build's output, and the rest is built.

**Runs from before this change** show their shortlist and "The reasoning was not recorded for this run". Their ideas still link to the claims in their recommendation files. A claim that one of them read, and no recommendation file cites, says that its outcome was not recorded. A claim no run has read says `Not ranked yet`. Neither is ever shown as unused.

**An unfinished run,** a reasoning file with no shortlist, is shown as unfinished.

**Claim numbers** are read with the findings file named under the run's Sources read, because numbering starts again when a source is parsed again.

**A link that leads nowhere** is shown as plain text with a warning, and the build prints it, as it does now for a file it cannot read. One bad file does not stop the build.

**The list of tools,** `02-parsing/TOOLS.md`, gets a view here if "See every notable tool the sources name" (`j7bymsx8`) is built before this plan. Otherwise that plan adds it.

**Stored text stays untrusted.** All new content goes through the page's existing escaping, and the content policy does not change.

### Where the code goes

```text
_tools/records/findings.py          new: read claims and quotes; find a quote in a source
_tools/viewer/build_viewer.py       reads intake as today, finds the subjects, writes the page
_tools/viewer/later_stages.py       new: reads parsing, ranking and research, and resolves links
_tools/viewer/template.html         shows what it is given
stages/03-ranking/reasoning-check/  new: check_reasoning.py and its tests
```

- Reading claims and matching quotes moves out of `stages/02-parsing/quote-check/check_quotes.py`, because the quote check, the new check and the page all need it. The quote check behaves as before, and `read_claims` can still be imported from it with the same result, because "Find out whether an automatic judge can catch claims that say more than their quotes" (`ayjubbfg`) and `1e5moj03` use it from there.
- Links are resolved in Python, where they can be tested. The page's JavaScript only displays them, because no automated test covers it.

### Who rebuilds the page

Today only intake does. Each stage now rebuilds it once, before it reports, and again after a decision is recorded. The command, when to run it and what to tell the owner go in one shared file, `stages/_shared/review-page.md`, which replaces "Review sources" in intake's contract. It keeps that section's warning about sharing the page, and adds that the page now also holds facts about the owner's projects. A failed build never undoes stored work: the stage reports it and goes on.

Parsing, ranking and research each say to write only inside their own folder, and `stages/03-ranking/references/choices.md` says to change only what it names. Each needs the page added as an exception, as intake has.

### How this follows ICM

| ICM rule | Here |
| --- | --- |
| One folder, one job | `reasoning/` holds only reasoning files. Shortlists stay overviews |
| Every working folder has a contract | Ranking's `CONTEXT.md` gains the input, step, output and check. No new stage is added, because the same reading produces both files |
| Rules apart from each run's work | The file's format is in `stages/03-ranking/references/reasoning.md`; each run's file is in storage |
| Every step ends at a check | A script checks completeness, then the owner judges |
| One home for each fact; a link beats a copy | A topic's claims have one home, and links back are worked out, not stored. A disagreement's label and an idea's type are also shown in the shortlist, so that it can be read alone, and the check compares the copies |
| Status lives on disk | The overview and the waiting list are read from files each time |
| Load only what the step needs | The new reference is read only in the steps that write the file. Ranking's rules are already over ICM's 8,000 tokens, a difference `docs/icm.md` lists, and this adds to them. The page is for the owner and is never an input to a stage |
| The entry file routes and holds no content | The root map changes one row and gains none |

Two differences are on purpose and go in `docs/icm.md`: ranking gets a script check before the owner's, as parsing and research have a check before theirs; and that script prints its result instead of writing `check.md`, because the shortlist is written only after its first run passes, and reported only after its second.

## Implementation plan

Part 1, recording:

- [x] Move claim reading and quote matching to `_tools/records/findings.py`, with the quote check's tests still passing unchanged. `frc50xez` adds rules to the same script, and a second shape of claim with `Basis` in place of `Evidence offered`: whichever is built second keeps both. The page shows either shape, unless `1e5moj03` has already brought every stored file to the new one
- [x] Write `stages/03-ranking/references/reasoning.md`: the format, its rules, disagreements and the invented example
- [x] Write `check_reasoning.py` with tests
- [x] Update `stages/03-ranking/CONTEXT.md`, which has about 390 words left under its 2,000-word guideline, and `vk3t8m2z` will need some of them: inputs, step 4, which reads the newest reasoning file, and Sources read from reasoning files or, for runs without one, from shortlists; the steps that look for disagreements, write the file and check it, the report, outputs, what may change in a stored file, and the check. A run picks a name that is free in both `reasoning/` and `shortlists/`, so an unfinished run's file is never overwritten
- [x] Update `stages/03-ranking/references/shortlist.md`: topics are recorded for each run but still not kept between runs, how a run is named, topic numbers instead of claims on its lines, the two new columns, naming a disagreement and the entry on its other side, and Sources read
- [x] Update the three places that write a missing recommendation file from a shortlist line's claims, so that they use the reasoning file when the run has one: `recommendations.md` and `choices.md` in `stages/03-ranking/references/`, and `stages/04-research/CONTEXT.md` (Inputs)
- [x] Update `stages/03-ranking/references/recommendations.md`: the `Type` line, the "Sources disagree" line, and every place that counts five lines, `stages/03-ranking/CONTEXT.md` (The conversation) included
- [x] Trial: have a fresh session rank a copy of the owner's subject folder, and fix the instructions where it stumbles. Trial on real content, below, says how to set it up

Part 2, the page:

- [x] Write `later_stages.py` with tests, and add its result to what the page receives. Bring the docstring of `build_viewer.py` up to date, and the tests in `_tools/viewer/test_build_viewer.py` that expect the page and the build's output to ignore subject folders
- [x] Add the views, the two panels, the addresses and the overview to `template.html`
- [x] Mark a claim's quotes in the stored text, shown as plain text so that positions match the file
- [x] Write `stages/_shared/review-page.md`, and point the four contracts, `stages/03-ranking/references/choices.md` and the root map at it, with the exception to each one's rule on what it may write. Parsing's contract is six words under its 2,000-word guideline, so move at least as many words out as go in; research's has about 120 to spare
- [x] Build the page from the trial's folder and do the browser check

To finish:

- [x] Write the two decision records and the other changes under Documentation impact
- [x] Do ICM's walk test on the changed folders, starting cold from `AGENTS.md`

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

| Area | Cases |
| --- | --- |
| Reasoning check | A complete file passes. Two topics behind one recommendation pass. One case fails for each problem listed under The completeness check. Opposing claims from one source need no disagreement; from two sources they need one, or a `no conflict` line. A candidate that missed the limit and has an earlier file is matched to it. An entry on both sides passes without naming another. An entry in two disagreements passes when it names both, and fails when it names one. A decided file that cites a claim its topic does not hold passes. A quick check on the other side of a disagreement from an Explore entry fails until both name the disagreement and each other. Two entries on the same side, with the same claim against them, pass without naming each other. A file the owner has already decided on passes without naming the disagreement. A claim in two topics passes. A first run with nothing to compare passes. A run for one of two projects passes when the other project's ideas say `Not in this run`. A source parsed, or rejected, after the shortlist was written changes nothing. A missing file exits 2 |
| Links | Each kind resolves both ways. A second findings file for one source resolves to the file that was named. A source parsed by two subjects leads to both, and claim 1 of each leads only to its own subject's ideas. A link to nothing is reported |
| Subjects | None at all, one with only `subject.md`, one with findings and no run, and one named `sources` all build. An unreadable one is named, and the rest is built. An extra folder inside a stage is ignored |
| Quote positions | Found across line breaks and curly quotation marks, in text and Markdown sources |
| Waiting for the owner | An open shortlist lists its undecided entries. One that says `left: 2` leaves out the second. One settled with a date lists none, though an idea that was left is still `suggested` |
| Older content | A shortlist without a reasoning file; recommendation files with the earlier `## Why` and `## Origin` headings |
| Damaged content | An unreadable or malformed file in each stage is named, and the rest is built |
| Untrusted content | Text from each stage cannot close the script element that holds the page's data |

### Trial on real content

Copy the storage folder to the folder `roborepo scratch ix8i4hoe` prints. In the copy, remove `programming/03-ranking/trial/`, which holds the results of an earlier trial. Also remove the 2026-12-29 shortlist, the recommendation file it introduced and the History lines that name it, so that the run compares 16 sources with the 10 of the run before. Then remove the line about PR agent under `## No match` in both shortlists that are left: it says that its speaker has replaced it, which is one of the answers below. Before starting, search `stages/` and `roborepo`'s open plans for either disagreement below. Reword what gives one away in `stages/`. Change nothing in `roborepo`'s plans: record instead that finding that disagreement proves less. The session's prompt gives the copy as the storage folder, names the subject `programming`, asks for suggestions for `roborepo` only, and says not to read the settings file, which points to the owner's real content.

Only `roborepo`, because ranking reads the open plans of each project it ranks for. For `research-bots` that includes this plan, which names the disagreements the run is meant to find by itself. The one idea for `research-bots` on the earlier list is then `Not in this run`.

The copy cannot fully go back in time: four recommendation files and both project profiles were updated on 2026-12-29, when the new videos were ranked, and the projects themselves have moved on since. So this trial shows whether the report can be followed, not whether each cause is right. Test the causes on a small invented subject folder with two runs, where the right cause for each move is known: one new source, one new project figure, one corrected fact, one owner's decision and one idea only judged again.

What must hold:

- The reasoning check passes with every claim placed: 312, unless the copy's parsing index adds up to another number by then.
- The report answers these without opening another file: what do the sources agree and disagree on, why is the first idea first, and what moved since the earlier run and why.
- The prompt does not mention disagreements. The run still finds these two, which are known to be in the 16 sources:

  | Question | One side | Other side | Label to expect |
  | --- | --- | --- | --- |
  | Should an agent setup keep gaining rules? | Keep adding: yt-pQM5rFY3-uk 16, 22; yt-2ZS7me8g4zM 7 | Prune: yt-XUOJmBQdM5E 18, 22; yt-oUxt3qG3QvE 10; yt--K91f75tYjU 1 | `depends`: enforce in code, prune written instructions, as yt-2ZS7me8g4zM 27 and 31 suggest. `unresolved` is acceptable with a reason |
  | Is PR Agent the open source reviewer to use? | Yes: yt-gEJ26rECifc 12 | No: yt-VsPfCtHwNQQ 12 | `superseded`: the second video says it replaces the tool shown before |

- Every entry that rests on either side of the first one names it. If the run lists both an idea that adds rules and one that prunes them, each names the other.
- Every suggestion has a type the owner agrees with.
- On the invented folder, each of the five moves gets its known cause.
- On the page built from the copy, a source both subjects parsed leads to its claims in each, and `consulting` shows its claims, 40 on 2026-12-30, as not ranked yet, if it still has no run.
- After the run, decline one idea. The page shows the decision, and the reasoning file still matches the shortlist.
- The trial changed nothing in the owner's real storage folder. Compare a list of its files, sizes and times from before and after, and find out what caused any difference: another session may be working there.
- Record how much longer the reasoning file made the run, and its size.

### Browser check

- Start at a source and reach a decision using only links on the page. Then return to the same quote using only links, and again using Back.
- `find-startup-load` shows its five claims, the shortlist that suggested it, its research and the decision to go ahead.
- An address opened in a new tab shows the right item. An unknown address shows the overview with a message.
- Script tags put in a claim, a topic, an idea and an answer appear as text.
- The page works by keyboard, at phone width, and in light and dark.
- The browser console shows no errors, and nothing is requested from the network.

### Acceptance

The owner opens the page, picks one recommendation, and can say why it ranked where it did, which quotes it rests on and whether any source disagrees, without asking an agent.

## Trial results

Both ran on 2026-12-30 with claude-opus-5-6, in fresh sessions that were not told about disagreements.

| Check | Result |
| --- | --- |
| Claims placed on the copy of the real content | 312 of 312, check exits 0, before and after one idea was declined |
| Report answers the three questions by itself | Yes: agreements and disagreements, why the first idea is first, and what moved and why |
| "Should a setup keep gaining rules?" | Found, as three narrower questions (D1, D2, D10), each `depends`. The entry that adds checks and the quick check that prunes rules name each other |
| "Is PR Agent the reviewer to use?" | Found, `superseded`, because the speaker says so; neither video has a date |
| Hints beforehand | None in `stages/` or in roborepo's open plans, by searching for the words of both |
| Causes on the invented folder | Five of five as planted |
| Page from the copy | 364 of 364 addresses open, no link leads nowhere, `consulting` shows 40 claims and Not ranked yet, both shared sources lead to claims in each subject, the declined idea shows its status and leaves the waiting list |
| Owner's real storage | The same 104 files, sizes and times before and after |
| Cost | About 13 minutes and 204,000 tokens for the run. The reasoning file is 2,922 words (17 KB). The session judged it a third of the writing; that share was not measured |
| Three to seven summary lines | Enough: six were used for 16 sources |

The cold walk through `AGENTS.md` found 13 unclear or missing rules, and the two trials a few more. All were settled except these, left as they were: intake writes no `Published` line until the plan for dates adds it, and an unfinished run that stops before its first History line leaves nothing to repair.

## Not tested

- [ ] The owner agrees with the type of each suggestion in the trial, and can follow its report and page. Steps: open `~/.roborepo/scratch/ix8i4hoe/storage/viewer.html`, choose the run 2026-12-30, pick one idea, and say why it ranked where it did, which quotes it rests on and whether a source disagrees. Expected: all three can be answered from the page, without asking an agent, and no type looks wrong. Needs a person: judging whether an explanation is clear, and whether a label fits, is a human judgment.

## Post-merge checks

- [ ] Rebuild the owner's real page with `python3 -I _tools/viewer/build_viewer.py <storage>`. Expected: it lists all four stages for `programming` and says that the reasoning was not recorded for the three earlier runs, shows `consulting` with findings and nothing in its later stages, unless it has been ranked by then, and prints no unresolved link. Needs the merge: the owner's sessions run the procedures and tools from the main checkout.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | Two records. One: each ranking run records its reasoning, and a script checks it is complete (amends 0020). It says why this reopens neither of that record's choices: topics are still not carried from run to run, and copied quotes are still compared by the agent. It also records the three disagreement labels. Two: the review page covers every stage and works out links back (amends 0012, 0018 and 0028, which says its script reads nothing in the subject folders). It says why a local file the owner opens is not one of the dashboards `GOALS.md` leaves out |
| `docs/icm.md` | The two differences named above |
| `GOALS.md` | Stage 3 also records how it reached its list |
| `AGENTS.md` | "Look at stored sources in a browser" becomes looking at any stage, and points to the shared file |
| `README.md` | Step 3 says what the page shows; "Reasoning file" and "Disagreement" join the list of words |
| `setup/AGENTS.md` | Every stage builds the page, not only intake (Create the settings). Under Find the subject folder, the rule that a later stage writes only inside its subject folder gets the page as its exception |
| `docs/workflow.html` | Shows the reasoning and the page that covers every stage |
| `CHANGELOG.md` | Lines under Added and Changed |

## Risks

| Risk | What limits it |
| --- | --- |
| Placing every claim makes ranking slower and more expensive | Unused claims are grouped under shared reasons, not explained one by one. The trial measures the cost |
| The agent invents tidy reasons after the fact | Causes come from a fixed list that includes `Judged again`, and each comparison cell needs a fact |
| A complete file is taken for a correct one | The check's message and the page both say that placement is a judgment |
| The agent finds disagreements where there is only a different emphasis, and the list becomes noise | The definition asks that both cannot be followed as stated, and the report spells out only those that affect an entry |
| `depends` becomes the polite answer to every conflict | It needs a named condition for each side, and `Based on` shows when the condition is only the agent's reading |
| The page grows from about 800 KB as findings and reasoning are added | The 18 findings files in both subjects total about 180 KB, so growth is modest. ADR 0018 says to split the page if it becomes slow |
| `vk3t8m2z` changes the same contract and recommendation files | Whichever is built second is checked against the first; that plan reads Sources read from the shortlist, which moves. The page shows sections it does not know as they are written, so a new `## Result` appears without a change |

## Open questions

None.

## Decision Log

Settled with the owner on 2026-12-29:

| Decision | Choice |
| --- | --- |
| Order of work | Record the reasoning first, then extend the page |
| What a run records | A summary across sources, an outcome for every claim, a comparison in words, and what moved |
| What the page covers | Every stage, with links both ways |
| Method | Follow ICM |
| Delivery | One pull request for both parts, so that the page is tested on real reasoning. Two plans would give smaller reviews, but a second approval and a later page |

Settled with the owner on 2026-12-30:

| Decision | Choice |
| --- | --- |
| Disagreements | Shown in each run, linked from every entry they affect, with one label: depends, superseded or unresolved |
| Suggestions | Each is labelled as a tool to try, a practice to change or an experiment to run; claims are not |
| Tools no project needs | Listed anyway, apart from the suggestions |

Chosen while writing, open to change:

| Decision | Reason | Alternative |
| --- | --- | --- |
| Two parts of the 2026-12-30 request are plans of their own | The tool list changes parsing, which this plan does not, and is useful without any of this. Weighing needs fields that findings do not have yet, and changes how ideas are judged, which should be seen apart from how they are shown | One pull request for everything, which would wait for the slowest part |
| A later date alone does not settle a disagreement | Otherwise the newest opinion always wins | Newer always supersedes older |
| A separate reasoning file | The shortlist is meant to be read in a few minutes, and several hundred claim numbers would bury it | More sections in the shortlist |
| The summary across sources is written by ranking | Ranking already reads every findings file together | A new stage before ranking: a summary without ranking, at the cost of reading everything twice and renumbering stages |
| The page opens on the overview, not on the list of sources | The list answers what was taken in; the owner asked where things stand | Open on the list, as [ADR 0028](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0028-store-each-source-once-for-every-subject.md) chose, with a link to the overview |
| The trial ranks for `roborepo` only | Ranking for `research-bots` would let the session read this plan, and the answers in it | Both projects, with a prompt that tells the session which plan to avoid |
| Old shortlists' claim mentions are not turned into links | They are free text, and later runs use a table instead | Read them with a pattern, for three files |

Decided while building, on 2026-12-30:

| Decision | Reason | Alternative |
| --- | --- | --- |
| One shared reader for ranking's files, `_tools/records/ranking.py`, used by the check and the page | Both read the same tables; two readers would drift apart | Each script reads the files itself |
| The check also refuses `Compared with: none` when an earlier shortlist exists, and one idea placed in several groups | Both would hide what moved, and neither was in the list of problems | Leave them to the agent |
| "Review sources" no longer ends with intake's line about copies not ready to use | The page lists those copies first, under what waits for the owner | Keep the line in the shared file |
| `docs/adr` numbers are 0030 and 0031 | The next free ones | None |
| Showing the owner the trial moved from the task list to Not tested | Only a person can do it, and review is where it happens | Keep an open task, which blocks submitting |
| The page is built in the report step of intake and parsing, not the index step | A request for several sources or stages then builds it once | Build at every index update |
| The root map gains a row for accepting, correcting or rejecting findings | The walk test stopped there: the map says not to improvise, and no row covered it | No new row, as Documentation impact says |

## Review

### Findings

- [x] The reasoning check accepts any earlier shortlist, or the run itself, as Compared with — fixed (10efdf3)
- [x] A claim line in a recommendation file that cannot be read is dropped without a word, by the check and the page — fixed (10efdf3)
- [x] A repeated idea under What moved or How the candidates compare hides the first one — fixed (10efdf3)
- [x] The page says a quote is marked in the stored text when it was not found — fixed (10efdf3)
- [x] A run whose reasoning file is damaged is shown as not recorded, and its claims as Not ranked yet — fixed (10efdf3)
- [x] Intake's "Several sources at once" lost its page build when the build moved to step 9 — fixed (10efdf3)
- [x] A run does not link to a quick check whose file was written after it — fixed (71c91a9)
- [x] CodeRabbit's 12 comments on pull request 27, all minor: names, links and numbers the check or the page let through, reopened ideas missing from what waits, and two stages that could report without building the page — fixed (f62944a, dd56596)
- [x] An idea reopened and then left on the day its shortlist was settled kept showing as waiting — fixed in review, after the merge (3f2c6a3, follow-up pull request)
- [x] A History line naming a run with a number too long to convert stopped the whole page build on newer Python — fixed in review, after the merge (3f2c6a3)
- [x] The reasoning check accepted a disagreement label with no condition, change or next step — fixed in review, after the merge (3f2c6a3)
- [x] Ranking's contract did not list step 9 as reading the disagreement rules — fixed in review, after the merge (3f2c6a3)
- [x] The rules for leaving and reopening an idea disagreed in places: the History row, a settled shortlist's date, and an idea left before it was reopened — fixed in review, after the merge (35417ba, 338fea7)

### Verification

- Pass 1 at 3229521: 6 actionable findings and 8 notes, no blocking. All fixed in 10efdf3 except one note: the page's size in ADR 0031 is right for the owner's content (1.4 MB); the reviewer measured the trial copy
- The post-merge check's expected output was tried on an unmodified copy of the owner's storage on 2026-12-30: three runs say the reasoning was not recorded, `consulting` shows findings and nothing later, and no link is unresolved. Only the rebuild of the real page is left for after the merge
- Pass 2 at 10efdf3: 1 actionable finding and 1 note, no blocking. Both fixed in 71c91a9
- Validation: clean on pass 3 at 71c91a9 (fresh-context subagent), with one note left as it is: the check does not notice a topic that leaves out the short name of a file its shortlist line links
- After CodeRabbit's review: affected suites, the repository check and CI passed at dd56596, the trial run still places all 312 claims, and its page has no link that leads nowhere. CodeRabbit confirmed every fix; no fresh-context pass was run on them
- This review started after pull request 27 merged on 2026-12-30 as 6aeda5a, whose content is identical to dd56596. Its fixes are on the branch fix-waiting-list-and-long-run-names, outside this plan's branch
- CI passed at dd56596: test (3.9), test (3.13) and ruff. The full tests and repository check also passed there locally
- Review pass at dd56596 (fresh-context subagent): 2 actionable findings and 2 notes, no blocking. All fixed in 3f2c6a3
- Browser check in that pass, on an invented page: every item address opened, source to decision and back worked by links and by Back, an unknown address showed the overview with a message, and nothing was requested from the network. Phone width and dark mode were looked at. Full keyboard use and light mode were not
- Passes on the follow-up fixes (fresh-context subagents): 1 actionable finding at 3f2c6a3 and 1 at 35417ba, both wording and both fixed; clean at 338fea7
- CI passed at 338fea7 on pull request 28, which holds the fixes: test (3.9), test (3.13) and ruff

### Result

- Status: pending
- Reviewed implementation commit: dd5659609da8df10d5158f2e5996c357ebb336ba
- Base commit: 9088a9f99165c4511fd876f5504d1041469f46d9
