---
id: ix8i4hoe
next_action: Merge the open pull request that lets the owner choose a research subject (number 22), because it edits some of the same files, then run /plan-promote on this plan to prepare it for implementation.
blocked_by: []
depends_on: []
related: [vk3t8m2z]
reviewed_commit: 501886935a70640c95e985de4db09439dd250897
worktree:
---

# See how each recommendation was reached, from source to decision

## Summary

The owner gets recommendations but cannot follow how they were reached: what the sources say together, why one idea ranks above another, what happened to the claims nobody mentions, and what changed since the last run. This plan fixes that in two parts, in one pull request:

1. **Record the reasoning.** Each ranking run writes a second file beside its shortlist, with a summary across sources, a place for every claim, a comparison of the candidates and what moved. A script checks that nothing was left out.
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
| Candidate | An idea checked online and put in order, whether or not it makes the shortlist. At most eight in a run |
| Reasoning file | New: the record of how one run got from claims to its shortlist |
| Review page | `<storage>/viewer.html`, one local file built by `_tools/viewer/build_viewer.py` |
| `<storage>`, `<subject folder>` | The owner's content folder outside this repository, and one subject's folder in it. `setup/AGENTS.md` says how to find them |
| ICM | Interpretable Context Methodology, the folder method this repository follows |

## Context

The owner took in six videos on 2026-12-29 and ranked again. They then said that they see conclusions without the logic behind them, that the ranking of claims is opaque, that they cannot tell how the research has evolved, and that the review page shows only intake.

### Current state

Measured in the owner's `programming` subject on 2026-12-29, at the commit in `reviewed_commit`:

| The owner wants | What exists |
| --- | --- |
| What the sources say together | A summary in each findings file; nothing across sources |
| What happened to each claim | The newest shortlist read 312 claims. 72 are cited by number, in it or in the recommendation files it links to. The other 240 have no recorded outcome. The 11 lines under `## No match` name no claims |
| Why the order is what it is | One sentence comparing each entry with the next. How each candidate did on effect, evidence and cost is not written down |
| What changed between runs | Three shortlists to compare by hand, and a History section in each recommendation file |
| One place to look | The review page reads `01-intake/` only |

The rules for judging already exist: `stages/03-ranking/references/shortlist.md` orders candidates by effect, then evidence, then the cost of the first step. What is missing is the record of applying them.

Some links between stages are already stored in a fixed shape, so the page can follow them:

- A recommendation names its claims by source, findings file and number, under `## Claims`.
- A research answer names its recommendation on its `Suggestion` line.
- A recommendation's History names its shortlists and its answer.
- A script has checked that each quote appears exactly once in its stored source.

## Goals

- After a ranking run, the owner can read in one place what the sources say together, where they disagree, and how that led to the list.
- Every claim a run read has a recorded outcome, so "judged not useful" can be told apart from "overlooked".
- The owner can see how each candidate did on effect, evidence and cost, and why an idea moved since the last run.
- From any item on the review page, the owner can go to what it came from and what it led to, across all four stages.
- The page shows where the workflow stands and what is waiting for the owner.

## Non-goals

- A numeric score. [ADR 0020](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) turned one down because it hides the judgment it rests on.
- Changing how ideas are judged, or the limits on each group.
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
- **Disagree:** a third says batching annoys customers (T2).
- **Only one source:** a jobs table can replace polling, up to a limit (T1); courier replies can be cached (T3).

## Topics

| # | Topic | Project | Where it went | Claims for | Claims against | Claims on method |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Use a jobs table instead of polling | parcel-tracker | Under way | yt-INVENTEDvid 1, 4 | yt-INVENTEDvid 2 | yt-INVENTEDvid 3, 5 |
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
| What the sources say together | Three to seven lines, each marked `Agree`, `Disagree` or `Only one source`, and naming its topics. Sources by the same speaker or with the same origin count as one, as ranking already says |
| Topics | One row for each topic and project, so a topic that fits two projects has two rows. `Where it went` is `Explore: <short-name>`, `Quick check`, `Under way`, `Decided`, `Not listed: candidate` (checked online, then missed the limit), `Not listed` or `No match`. Several topics may name the same recommendation |
| Claims in no topic | Claims that suggest no decision to anyone, grouped under a few shared reasons. A claim that suggests a decision no project needs belongs to a `No match` topic instead |
| How the candidates compare | Every candidate, listed or not, by its short name, or its topic number when it has no file. Each cell starts with a word. Effect: `High`, `Medium`, `Low` or `Unknown`. Evidence: `Measured`, `Several sources` or `One source`. Cost: `Low`, `Medium` or `High`. The fact behind it follows |
| What moved | One line for every idea under Explore in this shortlist or the one compared with. The cause is `New source`, `New project figure`, `Corrected fact`, `Your decision` or `Judged again`, then the detail. `Judged again` is the honest answer when nothing outside the run changed. The positions are not repeated here: they are in the two shortlists. On a first run, write `- Nothing to compare with.` |
| Sources read | Moves here from the shortlist, because it says which findings file each claim number belongs to. Earlier shortlists keep theirs |

**One home for each fact.** The reasoning file owns which claims a topic rests on, and which sources were read. The shortlist owns the order. A shortlist line outside Explore names its topic, such as `(T4)`, instead of repeating claims. A line that rests on no claim from this run, such as an old decision with no new evidence, names none. A topic's group shows in both files, so the check compares them. A recommendation file keeps its own few claims with their quotes, because it lasts longer than any run.

**When the owner changes the list** in the conversation, the run corrects the reasoning file along with the shortlist and runs the check again. Both files are fixed once the shortlist is settled.

### The completeness check

This runs twice, before the shortlist is written and again after:

```bash
python3 -I stages/03-ranking/reasoning-check/check_reasoning.py <subject folder> <name>
```

It reads the reasoning file, the parsing index, the findings files that index names, the recommendation files, the shortlist compared with and, on the second run, this run's own shortlist. It changes nothing, prints one line for each problem, and uses the quote check's exit codes: 0 for complete, 1 for problems, 2 when it could not run. It reports:

- a claim with no place, or both in a topic and under Claims in no topic;
- a claim or source that does not exist, or whose findings were rejected;
- a topic under Explore with no recommendation file, or a recommendation file citing a claim that none of its topics holds;
- a topic marked Explore or `Not listed: candidate` that is missing from the comparison;
- a source the parsing index names that is missing from Sources read, or listed there with another findings file;
- an idea missing from What moved;
- once the shortlist exists, a topic or idea the two files put in different groups.

On the second run it also prints each idea's earlier and current position, for the report to use.

An agent cannot be trusted to account for several hundred claims by eye, which is the need [ADR 0008](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md) asks a script to have. The check proves that nothing is missing. Whether a claim was put in the right place stays the owner's judgment.

### The report in the conversation

The first Explore entry in full, the short lines for the others and the quick checks stay. Three things are added, each copied or shortened from the reasoning file:

1. Before the entries: what the sources say together.
2. After the entries: the candidate comparison, and what moved, with the positions the check printed.
3. At the end: the path of the review page, and which run to open on it.

### Part 2: the review page

It stays one local file with no network access, built by the same command. Each item has its own address inside the page, such as `#/programming/claims/<source id>/<findings file>/11`, so the browser's Back and Forward buttons work and an item can be bookmarked.

| View | Shows | Comes from | Led to |
| --- | --- | --- | --- |
| Overview | The four stages in order, with counts, what is waiting for the owner, and how each idea's position changed from run to run | Nothing: it is the start | Every item |
| Source | What the page shows today, and its claims | The original address | Claims |
| Claim | The claim, its quotes, kind and evidence | The quote, marked in the stored text | Topics and ideas in each run, or the reason it was in no topic |
| Run | The reasoning file and the shortlist together | Sources and claims read | Ideas |
| Idea | The recommendation, and its history as a timeline | Claims, and the runs that suggested it | Research and the decision |
| Research | The answer and its second reader's points | The idea | The decision |

Every view except the overview has the same two panels, **Comes from** and **Led to**, and a strip that shows which stage it belongs to.

**Waiting for the owner** is worked out from files, never stored: copies not ready to use, ideas on the newest shortlist that are still `suggested` and that its `Settled` line does not say were left, chosen ideas with no research yet (marked optional) and answers with `Status: ready`.

**Runs from before this change** show their shortlist and "The reasoning was not recorded for this run". Their ideas still link to the claims in their recommendation files. A claim with no known outcome says so, and is never shown as unused.

**An unfinished run,** a reasoning file with no shortlist, is shown as unfinished.

**Claim numbers** are read with the findings file named under the run's Sources read, because numbering starts again when a source is parsed again.

**A link that leads nowhere** is shown as plain text with a warning, and the build prints it, as it does now for a file it cannot read. One bad file does not stop the build.

**Stored text stays untrusted.** All new content goes through the page's existing escaping, and the content policy does not change.

### Where the code goes

```text
_tools/records/findings.py          new: read claims and quotes; find a quote in a source
_tools/viewer/build_viewer.py       finds subjects, reads intake as today, writes the page
_tools/viewer/later_stages.py       new: reads parsing, ranking and research, and resolves links
_tools/viewer/template.html         shows what it is given
stages/03-ranking/reasoning-check/  new: check_reasoning.py and its tests
```

- Reading claims and matching quotes moves out of `stages/02-parsing/quote-check/check_quotes.py`, because the quote check, the new check and the page all need it. The quote check behaves as before.
- Links are resolved in Python, where they can be tested. The page's JavaScript only displays them, because no automated test covers it.

### Who rebuilds the page

Today only intake does. Each stage now rebuilds it once, before it reports, and again after a decision is recorded. The command, when to run it and what to tell the owner go in one shared file, `stages/_shared/review-page.md`, which replaces "Review sources" in intake's contract. A failed build never undoes stored work: the stage reports it and goes on.

Parsing, ranking and research each say to write only inside their own folder, and `stages/03-ranking/references/choices.md` says to change only what it names. Each needs the page added as an exception, as intake has.

### How this follows ICM

| ICM rule | Here |
| --- | --- |
| One folder, one job | `reasoning/` holds only reasoning files. Shortlists stay overviews |
| Every working folder has a contract | Ranking's `CONTEXT.md` gains the input, step, output and check. No new stage is added, because the same reading produces both files |
| Rules apart from each run's work | The file's format is in `stages/03-ranking/references/reasoning.md`; each run's file is in storage |
| Every step ends at a check | A script checks completeness, then the owner judges |
| One home for each fact; a link beats a copy | A topic's claims have one home, and links back are worked out, not stored |
| Status lives on disk | The overview and the waiting list are read from files each time |
| Load only what the step needs | The new reference is read only in the steps that write the file. The page is for the owner and is never an input to a stage |
| The entry file routes and holds no content | The root map changes one row and gains none |

Two differences are on purpose and go in `docs/icm.md`: ranking gets a script check before the owner's, as parsing and research have a check before theirs; and that script prints its result instead of writing `check.md`, because the shortlist is written only after a pass.

## Implementation plan

Part 1, recording:

- [ ] Move claim reading and quote matching to `_tools/records/findings.py`, with the quote check's tests still passing unchanged
- [ ] Write `stages/03-ranking/references/reasoning.md`: the format, its rules and the invented example
- [ ] Write `check_reasoning.py` with tests
- [ ] Update `stages/03-ranking/CONTEXT.md`: inputs, step 4, which reads the newest reasoning file, and Sources read from reasoning files or, for the three older runs, from shortlists; the steps that write and check the file, the report, outputs, what may change in a stored file, and the check. A run picks a name that is free in both `reasoning/` and `shortlists/`, so an unfinished run's file is never overwritten
- [ ] Update `stages/03-ranking/references/shortlist.md`: topics are recorded for each run but still not kept between runs, how a run is named, topic numbers instead of claims on its lines, and Sources read
- [ ] Update the three places that write a missing recommendation file from a shortlist line's claims, so that they use the reasoning file when the run has one: `recommendations.md` and `choices.md` in `stages/03-ranking/references/`, and `stages/04-research/CONTEXT.md` (Inputs)
- [ ] Trial: have a fresh session rank a copy of the owner's subject folder, and fix the instructions where it stumbles. Trial on real content, below, says how to set it up

Part 2, the page:

- [ ] Write `later_stages.py` with tests, and add its result to what the page receives
- [ ] Add the views, the two panels, the addresses and the overview to `template.html`
- [ ] Mark a claim's quotes in the stored text, shown as plain text so that positions match the file
- [ ] Write `stages/_shared/review-page.md`, and point the four contracts, `stages/03-ranking/references/choices.md` and the root map at it, with the exception to each one's rule on what it may write. Parsing's contract is one word under its 2,000-word guideline, so move at least as many words out as go in; research's has about 120 to spare
- [ ] Build the page from the trial's folder and do the browser check

To finish:

- [ ] Write the two decision records and the other changes under Documentation impact
- [ ] Do ICM's walk test on the changed folders, starting cold from `AGENTS.md`
- [ ] Show the owner the trial's report and page, and adjust what they still cannot follow

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

| Area | Cases |
| --- | --- |
| Reasoning check | A complete file passes. Two topics behind one recommendation pass. One case fails for each problem listed under The completeness check. A claim in two topics passes. A first run with nothing to compare passes. A missing file exits 2 |
| Links | Each kind resolves both ways. A second findings file for one source resolves to the file that was named. The same id in two subjects does not cross over. A link to nothing is reported |
| Quote positions | Found across line breaks and curly quotation marks, in text and Markdown sources |
| Older content | A shortlist without a reasoning file; recommendation files with the earlier `## Why` and `## Origin` headings |
| Damaged content | An unreadable or malformed file in each stage is named, and the rest is built |
| Untrusted content | Text from each stage cannot close the script element that holds the page's data |

### Trial on real content

Copy the storage folder to a scratch folder. In the copy, remove the 2026-12-29 shortlist, the recommendation file it introduced and the History lines that name it, so that the run compares 16 sources with the 10 of the run before. The session's prompt gives the copy as the storage folder and says not to read the settings file, which points to the owner's real content.

The copy cannot fully go back in time: four recommendation files and both project profiles were updated on 2026-12-29 with facts from the new videos. So this trial shows whether the report can be followed, not whether each cause is right. Test the causes on a small invented subject folder with two runs, where the right cause for each move is known: one new source, one new project figure, one corrected fact, one owner's decision and one idea only judged again.


- The reasoning check passes with all 312 claims placed.
- The report answers these without opening another file: what do the sources agree and disagree on, why is the first idea first, and what moved since the earlier run and why.
- On the invented folder, each of the five moves gets its known cause.
- After the run, decline one idea. The page shows the decision, and the reasoning file still matches the shortlist.
- The owner's real storage folder is unchanged.
- Record how much longer the reasoning file made the run, and its size.

### Browser check

- Start at a source and reach a decision using only links on the page. Then return to the same quote using only links, and again using Back.
- `find-startup-load` shows its five claims, the shortlist that suggested it, its research and the decision to go ahead.
- An address opened in a new tab shows the right item. An unknown address shows the overview with a message.
- Script tags put in a claim, a topic, an idea and an answer appear as text.
- The page works by keyboard, at phone width, and in light and dark.
- The browser console shows no errors, and nothing is requested from the network.

### Acceptance

The owner opens the page, picks one recommendation, and can say why it ranked where it did and which quotes it rests on, without asking an agent.

## Post-merge checks

- [ ] Rebuild the owner's real page with `python3 -I _tools/viewer/build_viewer.py <storage>`. Expected: it lists all four stages for `programming`, says that the reasoning was not recorded for the three earlier runs, and prints no unresolved link. Needs the merge: the owner's sessions run the procedures and tools from the main checkout.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | Two records. One: each ranking run records its reasoning, and a script checks it is complete (amends 0020). It says why this reopens neither of that record's choices: topics are still not carried from run to run, and copied quotes are still compared by the agent. Two: the review page covers every stage and works out links back (amends 0012, 0014 and 0018) |
| `docs/icm.md` | The two differences named above |
| `GOALS.md` | Stage 3 also records how it reached its list |
| `AGENTS.md` | "Look at stored sources in a browser" becomes looking at any stage, and points to the shared file |
| `README.md` | Step 3 says what the page shows; "Reasoning file" joins the list of words |
| `setup/AGENTS.md` | Every stage builds the page, not only intake |
| `docs/workflow.html` | Shows the reasoning and the page that covers every stage |
| `CHANGELOG.md` | Lines under Added and Changed |

## Risks

| Risk | What limits it |
| --- | --- |
| Placing every claim makes ranking slower and more expensive | Unused claims are grouped under shared reasons, not explained one by one. The trial measures the cost |
| The agent invents tidy reasons after the fact | Causes come from a fixed list that includes `Judged again`, and each comparison cell needs a fact |
| A complete file is taken for a correct one | The check's message and the page both say that placement is a judgment |
| The page grows from about 800 KB as findings and reasoning are added | The 16 findings files total about 157 KB, so growth is modest. ADR 0018 says to split the page if it becomes slow |
| `vk3t8m2z` changes the same contract and recommendation files | Whichever is built second is checked against the first; that plan reads Sources read from the shortlist, which moves. The page shows sections it does not know as they are written, so a new `## Result` appears without a change |

## Open questions

None block preparation. The trial settles one: is three to seven lines enough for what 16 sources say together?

## Decision Log

Settled with the owner on 2026-12-29:

| Decision | Choice |
| --- | --- |
| Order of work | Record the reasoning first, then extend the page |
| What a run records | A summary across sources, an outcome for every claim, a comparison in words, and what moved |
| What the page covers | Every stage, with links both ways |
| Method | Follow ICM |

Chosen while writing, open to change:

| Decision | Reason | Alternative |
| --- | --- | --- |
| One pull request for both parts | A plan has one worktree and one approval, and the trial's reasoning file is what the page is tested on | Two plans: smaller reviews, and the format settles before the page depends on it, but a second approval and a later page |
| A separate reasoning file | The shortlist is meant to be read in a few minutes, and several hundred claim numbers would bury it | More sections in the shortlist |
| The summary across sources is written by ranking | Ranking already reads every findings file together | A new stage before ranking: a summary without ranking, at the cost of reading everything twice and renumbering stages |
| Old shortlists' claim mentions are not turned into links | They are free text, and later runs use a table instead | Read them with a pattern, for three files |
