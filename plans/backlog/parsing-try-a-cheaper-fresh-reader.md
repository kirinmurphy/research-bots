---
id: 6jd0wyp9
next_action: Run /plan-promote on this plan to prepare the test; its first hands-on step is getting the owner's yes to use copies of three stored sources and their findings.
blocked_by: []
depends_on: []
related: [2ipfjk5n, ayjubbfg]
reviewed_commit:
worktree:
---

# Find out whether a cheaper model can look for missed claims, and use it if it can

## Summary

After parsing, up to three fresh readers reread the whole source for claims the findings missed or overstated. Every one so far ran on Claude Opus or, once, Codex, and six videos took 18 readers. This plan gives the same three sources and the same starting findings to Opus 5.6 and Sonnet 5.6, has every suggestion judged without showing which model made it, and compares what holds up with what it cost. Haiku 5.5 is tried only if Sonnet passes. The limits for adopting are fixed here, before any result. If a model passes and the owner agrees, a personal setting names the model that parsing's fresh reader uses, so the repository still names no vendor.

## Terms

| Term | Meaning here |
| --- | --- |
| Fresh reader | A subagent or new session that rereads one source and lists missed and unsupported claims (`stages/02-parsing/references/coverage-check.md`) |
| Suggestion | One line from a reader: a missed claim, or a claim that says more than its quotes |
| Point | What a suggestion says. Two readers who raise the same thing make two suggestions and one point |
| Sound | The blind judge says the point holds up, by the rules under "Judging" |
| Starting findings | A findings file as parsing first wrote it, before any reader changed it |
| Startup text | What the agent tool loads into every new session before it opens a file: its own instructions, tools, and the owner's rules |
| Trial folder | The folder `roborepo scratch 6jd0wyp9` prints, outside this repository and the storage folder |

## Context

### Current state

- `stages/02-parsing/CONTEXT.md` (Coverage check) starts the readers, and `coverage-check/update_check.py` prints each one's prompt. Neither says which model to use, so a subagent usually gets the parsing agent's model.
- The parsing agent judges every suggestion against the source before it changes the findings. A wrong suggestion therefore costs work but not correctness. A missed one costs correctness, and nobody sees it.
- On 2026-12-29 storage held 16 findings files. Seven have a check file. Nine do not, `yt-VsPfCtHwNQQ` among them, and the owner left those nine unchecked on purpose.

What the readers of the six videos parsed on 2026-12-29 suggested, all on Opus 5.6, counted from their check files:

| Pass | Missed claims | Unsupported claims | Total | Turned down by the parsing agent |
| --- | --- | --- | --- | --- |
| 1 | 41 | 28 | 69 | 1 |
| 2 | 18 | 17 | 35 | 2 |
| 3 | 9 | 7 | 16 | 2 |

So a pass 1 reader makes about 11 suggestions on one source, and about 96% of all suggestions were accepted.

### What a reader costs

| Fact | Figure | Where from |
| --- | --- | --- |
| Reported for each reader in the six-video run | 87,000 to 104,000 tokens, about 1.7 million in all | The recommendation `parse-with-cheaper-model` in the owner's storage |
| Startup text inside that count | About 63,800 tokens on 2026-12-24 | Trial results of the completed plan `2ipfjk5n` |
| The same pass on a short source in Codex | 28,808 tokens, against about 85,000 in Claude Code | The same trial results |

A reported count is the size of the reader's context at its last step, not what was billed: each step sends the context again, mostly from the cache. Startup text was about 70% of a 90,000-token reader if it is still the size it was on 2026-12-24, which nobody has checked since.

Prices for a million tokens, from [Anthropic's pricing page](https://platform.claude.com/docs/en/about-claude/pricing) on 2026-12-29:

| Model | New input | 5-minute cache write | Cache read | Output |
| --- | --- | --- | --- | --- |
| Opus 5.6 | $4 | $5 | $0.20 | $20 |
| Sonnet 5.6 | $2 | $2.50 | $0.10 | $10 |
| Haiku 5.5, prompt up to 100,000 tokens | $0.10 | $0.125 | $0.01 | $0.50 |
| Haiku 5.5, prompt over 100,000 tokens | $0.50 | $0.625 | $0.05 | $2.50 |

Sonnet can therefore save at most half, and only if it uses no more tokens than Opus. What a subscription saves is unknown.

### Why the recommendation's first step is not enough

The recommendation proposes one source, one reader per model, and stopping when Sonnet finds fewer than two thirds of Opus's sound suggestions or more than half of its own are wrong. This plan changes three things:

| Proposed | Problem | Here |
| --- | --- | --- |
| One source, one reader per model | About 11 suggestions a side: three more or fewer moves the result by a quarter, and two readers on the same model also differ | Three sources, two readers per model on each, with an early stop after the first |
| Adopt at two thirds of Opus | A third of the misses would go unseen, for at most half the reader's cost | Adopt at 80%; between two thirds and 80% the result is undecided |
| Allow half its suggestions to be wrong | Opus had about 4% turned down, and each wrong one costs the parsing agent a judgment | Allow 20% |

## Goals

- Know how many sound points Sonnet 5.6 finds compared with Opus 5.6, how many of its suggestions are wrong, and what each reader cost.
- Know how much two Opus readers differ, so that a small gap between models is not mistaken for a real one.
- Record the owner's decision with its numbers.
- If a model passes, let a person choose the reader's model without editing the procedure.
- Know how much of a reader's cost is startup text today.

## Non-goals

- **A cheaper parser.** First drafts have no sound baseline to compare with, a weak draft harms every later stage, and "Better first drafts of claims" is changing how they are written. The same trial method can be used once that has settled.
- **Research's second reader.** It uses `stages/_shared/fresh-reader.md` too, but tries to prove an answer wrong, which this test says nothing about.
- **Judging finished claims with a cheap model.** Backlog plan `ayjubbfg` tests that: one claim beside its quotes, never the whole source.
- **Making startup text smaller.** This plan only measures it.
- **Checking or changing stored findings.** The trial works on copies. The nine unchecked files stay unchecked.
- Changing the three-pass limit or the verdict rules.

## Proposed design

```mermaid
flowchart TD
    A[Freeze three sources and their starting findings] --> B[Source 1: two Opus and two Sonnet readers]
    B -->|judge blind| C{Sonnet clearly worse?}
    C -->|yes: stop early| O[Owner decides]
    C -->|no| D[Sources 2 and 3: the same]
    D -->|judge blind and score| E{Which result?}
    E -->|fail or undecided| O
    E -->|pass| H[Six Haiku readers on the same sources]
    H -->|judge blind and score| O
    O -->|adopts a model| S[Add the setting to parsing]
    O -->|every decision| R[Write the decision record]
```

### The three sources

All three were parsed by Opus 5.6 and never checked, so their findings are untouched first drafts:

| Source | Words | Claims | Why |
| --- | --- | --- | --- |
| `yt-VsPfCtHwNQQ` (first) | 2,627 | 13 | Short |
| `yt-956DPSPX4wg` | 4,744 | 10 | Middle |
| `yt-VLonoD9m4VY` | 8,458 | 16 | Long, where a smaller model is more likely to skip something |

Using copies of unchecked files needs the owner's yes, which is the first task. If they say no to one, take another unchecked file of similar length that Opus 5.6 parsed.

The copies are frozen before the first reader. A change to how claims are drafted then cannot affect the comparison, whichever lands first.

### Running the readers

Each reader gets its own small storage folder, so none sees another's pass:

```text
<trial folder>/
  freeze.json                        a hash of every file in the owner's storage, taken first
  runs/<run code>/programming/       one per reader: subject.md, 01-intake/sources/<id>/,
                                     and 02-parsing/findings/<id>/ with findings.md and check.md
  runs.json                          run code -> source, model, effort, usage. The judge never sees it
  judging/<id>/to-judge.md           the shuffled suggestions of one source, with no model named
  judging/<id>/key.json              item number -> run code
  reader_trial.py                    prepares, collects, shuffles and scores; standard library only
  report.md                          results, recommendation, and the owner's decision
```

1. Copy the files, then create each run's check file with `update_check.py start` on the copied findings. Use one commit of this repository for every reader, and record it.
2. Start each reader with the prompt that command prints, plus one line: `This is a trial: use <absolute path of the run folder> as <storage>, not the one in the settings.` An earlier trial did the same. Never edit the owner's settings file for this.
3. Run each reader as a new session from the top of the repository, with the model's full name, the same effort for all (`medium`, the default for all three), and usage reported:

   ```bash
   claude -p "<prompt>" --model claude-sonnet-5-6 --effort medium --output-format json \
     --permission-mode acceptEdits --add-dir <run folder>
   ```

   The flags are in `claude --help` for version 2.1.309, but this command has not been run. Try it on one invented source first, and check that the reader wrote its section and that the output gives input, cache writes, cache reads and output apart. If it does not, take those four numbers from the session's own transcript.
4. Run the readers of one source one after another, alternating models, and note each start time. Readers on the same model started close together may share cached startup text, which makes the later one look cheaper.
5. Accept a run only when `coverage-check.md` was followed: one complete section for pass 1, the findings file's hash unchanged, and the model in the usage output the one asked for. If a reader writes nothing, start it once more; count a second failure as a reader that found nothing, and say so.

Only pass 1 is tested. Later passes depend on how the parsing agent answers pass 1, so they would mix two effects. That a model good at pass 1 is also good at passes 2 and 3 is an assumption, and the decision record says so.

### Judging

For each source, `reader_trial.py` puts every suggestion from its readers in one shuffled list. It strips pass headings and model names and keeps the wording. It also marks each quote found or not found exactly once in the source, so the judge need not search.

One new session judges one source. It gets the source, the starting findings, `subject.md`, `stages/02-parsing/references/findings.md`, `to-judge.md` and the rules below. It is told that several readers wrote the list, and nothing about models or a trial. For each item it writes:

| Field | Values |
| --- | --- |
| Point | A number shared by all items that say the same thing |
| Verdict | `sound` or `not sound`, with one sentence of reason |

- A **missed claim** is sound when the source makes it, "What to take" asks for it, it is as significant as the claims already taken, and no claim already says it.
- An **unsupported claim** is sound when the claim does say more than its quotes.
- A wrong or repeated quote does not make a point unsound, because the parsing agent can copy the quote again. Count it apart.

The judge uses Claude Fable 5.2, which is not one of the models compared, so it cannot favor its own suggestions. The owner then judges 12 items drawn at random across the three sources, without seeing the judge's verdict. If they disagree on more than two, the scores are not used until the owner and the agent have corrected the rules and a new session has judged again.

After an early stop, draw the owner's 12 from the first source alone.

### Scoring

For each model, over the sources judged so far:

| Measure | How |
| --- | --- |
| Sound points | Distinct sound points each reader found, averaged over the model's two readers, then added up over the sources. Missed and unsupported claims are also counted apart |
| Share of Opus | The model's sound points divided by Opus's |
| Wrong suggestions | Suggestions judged not sound, divided by all the model made |
| Cost | Dollars at the listed prices from the four token counts, averaged per reader. Reported tokens are given beside it |
| Noise | The sound points of the first Opus readers against those of the second. The gap is the difference divided by the larger |

A cheaper model may find sound points that Opus missed. They count for it in full, so the share can pass 100%.

### Limits, fixed before any result

These may change only before the first reader starts.

**After the first source, stop early** when Sonnet found fewer than half of Opus's sound points, or more than half of its suggestions were wrong.

**After all three sources,** take the first row that fits:

| Result | When |
| --- | --- |
| Fail | It found under two thirds of Opus's sound points, or more than a third of its suggestions were wrong, or it cost more than 70% of an Opus reader |
| Undecided | It meets every "Pass" limit, but the gap between the two sets of Opus readers is over 20% |
| Pass | It found at least 80% of Opus's sound points, and at least 80% of its missed claims counted alone, at least half on each source, and at most 20% of its suggestions were wrong |
| Undecided | Anything else |

**Haiku** runs only after Sonnet passes, and its limits are the same. A new judge gets its suggestions mixed with 10 items already judged, five of each verdict where there are that many. If the new judge disagrees on more than two of the 10, judge the source again with all its suggestions together.

| Results | Recommend to the owner |
| --- | --- |
| Haiku passes | Haiku |
| Only Sonnet passes | Sonnet |
| Undecided | Keep Opus. Two more sources may be added once, with the same limits |
| Sonnet fails or stops early | Keep Opus. Haiku is not tried |

The owner decides in every case.

### Startup text

This plan measures it because the test already collects the numbers. Before the first reader, start one session per method with the prompt `Reply with ok.` and record its tokens:

| Method | Shows |
| --- | --- |
| The command above | What every reader in this trial starts with |
| The same command with `--safe-mode` | What is left without the owner's rules, skills, hooks and tool servers |

The report gives startup text as a share of each model's cost per reader. At Opus prices, writing 63,800 tokens to the cache once costs about $0.32, so starting readers with less text could save as much as changing the model does. If its share is over half, recommend a follow-up plan for that. It is a separate change: it depends on the agent tool, would help on every model, and also touches research's second reader.

### If the owner adopts a model

One optional personal setting names it, in `~/.config/research-bots/settings.yml`:

```yaml
# Optional. The model parsing's fresh readers use, by the name your agent tool knows it by.
# Without it, your tool chooses.
# coverage_reader_model: <model name>
```

| File | Change |
| --- | --- |
| `setup/settings.example.yml` | The lines above, commented out |
| `setup/AGENTS.md` | A row in the settings table marked optional. A missing value is never asked for |
| `stages/02-parsing/CONTEXT.md` | A row in Inputs. Step 2 of the Coverage check loop says: start the reader on the model the setting names; if there is no setting, or the tool cannot start that model, let the tool choose, and say in the report when the setting was not followed |

- The stages name no model, so nothing depends on one vendor (`GOALS.md`). A person who parses with another tool leaves the setting out or uses that tool's name for a model.
- `stages/_shared/fresh-reader.md` stays as it is, because research reads it too.
- `update_check.py` stays as it is. The reader already writes its model in its pass heading, and the parsing report already gives it.
- The owner's own settings file is changed only after the merge and with their yes.

A setting is chosen over the alternatives:

| Alternative | Why not |
| --- | --- |
| Name the model in the procedure | Ties the repository to a vendor, and goes stale with each release |
| Say "use a low-cost model" in the procedure | Each agent would guess which, and an untested one could be picked |
| Pass it as an argument to `update_check.py` | The script starts no reader, so it could only repeat the name |

### Other work this touches

| Work | Relation | What to do |
| --- | --- | --- |
| "Better first drafts of claims", being planned in another session | It may change how many suggestions a reader makes | Neither depends on the other. Run this test first if both are ready: it is small, and needs only drafts that exist. While that plan compares drafts, the reader's model must be the same on both sides, so do not switch the setting partway through. If better drafts leave pass 1 with fewer than about five suggestions a source, half of today's, the gap measured here may no longer hold: repeat the test |
| `ayjubbfg`, a judge of finished claims | It also tests Haiku, on another job | Neither result stands in for the other. If a judge is adopted later, readers need to look less for unsupported claims, which is why those are counted apart here |
| Pull request 22, choosing a subject | Edits `setup/AGENTS.md`, `stages/02-parsing/CONTEXT.md` and the reader's prompt | Do not merge a new `main` into the trial's commit between readers. For the implementation, start from the `main` of that day |

## Implementation plan

### 1. Prepare

- [ ] Show the owner the three sources, the limits and the number of readers (12, or 4 after an early stop, and 6 more for Haiku), and get their yes to use the copies
- [ ] Hash every file in the owner's storage except `.DS_Store`, then copy the three sources and their findings
- [ ] Write `reader_trial.py`. Import `suggestions` from `stages/02-parsing/coverage-check/update_check.py` instead of parsing check files again
- [ ] Check its scoring on a small example worked out by hand
- [ ] Try the reader command once on an invented source, and record the startup text of both methods

### 2. Compare Opus and Sonnet

- [ ] Run two Opus and two Sonnet readers on `yt-VsPfCtHwNQQ`, then judge and score them
- [ ] Apply the early stop
- [ ] If it goes on, run the other eight readers, then judge and score them
- [ ] The owner judges 12 items without seeing the verdicts

### 3. Try Haiku, only if Sonnet passes

- [ ] Run two Haiku readers on each source, then judge and score them

### 4. Decide and record

- [ ] Write `report.md` with the measures, the result by the limits, the startup share and a recommendation, and copy its counts into this plan without any claim or quote
- [ ] Check the storage hashes, then ask the owner to decide
- [ ] Write the decision record with `scripts/new-adr.sh "<decision>"`: the models and date tested, the numbers, what was not tested, and when to test again
- [ ] If startup text is over half of a reader's cost, offer the owner a follow-up plan

### 5. Put the model into use, only if the owner adopts one

- [ ] Make the changes under "If the owner adopts a model", in the same pull request as the decision record
- [ ] Try the changed step on an invented source: with the setting, without it, and with a model name the tool does not know
- [ ] Update the changelog and the other documents below
- [ ] Add a `## Post-merge checks` entry to this plan: the owner's settings name the model, and the next real coverage check's pass headings show it

## Validation

- [ ] The limits and the list of sources were not changed after the first reader started
- [ ] Every accepted run used the model, effort and commit it was meant to, and left its findings file unchanged
- [ ] No `to-judge.md` names a model or a run
- [ ] Scoring gives the right counts on the worked example, which includes a point raised by two readers, a wrong suggestion, and a reader with nothing to add
- [ ] The owner disagreed with the judge on at most two of the 12 items the scores rest on
- [ ] The storage hashes match, apart from files another session is known to have changed
- [ ] The pull request holds no claim, quote or stored text
- [ ] `python3 scripts/check_repo.py` passes
- [ ] If a model was adopted, all three cases in part 5 did what the procedure says

If the test stops early, tick what did not run with "not run: stopped after the first source".

## Documentation impact

| Document | Update |
| --- | --- |
| `docs/adr/` | One new record in every case. If a model is adopted it amends 0019, which lets any model be the reader and says nothing of choosing one |
| `CHANGELOG.md` | Only if adopted: a line under Added for the setting. Otherwise the pull request says why none is needed |
| `setup/AGENTS.md`, `setup/settings.example.yml`, `stages/02-parsing/CONTEXT.md` | Only if adopted, as listed above |
| `README.md`, `GOALS.md`, `docs/workflow.html` | None: they already say cheaper models can do bulk work, and name no model |

## Risks

| Risk | Response |
| --- | --- |
| Three sources by one parser are still a small sample | Report counts beside percentages, use the gap between Opus readers as the measure of noise, and claim nothing about web pages or other subjects |
| The judge prefers a style of writing | It is not one of the compared models, gives a reason for each verdict, and the owner checks 12 blind |
| A cheap reader looks good because it finds little | Sound points are compared before cost |
| Sonnet or Haiku takes more steps and uses up its lower price | Cost is worked out from all four token counts, not the reported total |
| A Haiku prompt passes 100,000 tokens, where its price is five times higher | Price each request by its own size, and report how many passed it |
| A result goes stale when new models come out | The record names the exact models and date. Trying another needs only the setting and this trial's method |

## Open questions

None blocks preparing the plan. The defaults apply unless the owner changes them before the first reader starts.

| Question | Default |
| --- | --- |
| May the trial use copies of three findings files the owner left unchecked? | No reader starts until the owner says yes |
| Is finding 80% of what Opus finds good enough to adopt? | Yes. Raise it if a missed claim matters more than the saving |
| Are two readers per model on three sources worth it? One each would halve the cost, but would not show how much two Opus readers differ | Yes, with the early stop |
| Is Fable 5.2 acceptable as the judge? It costs twice as much per token as Opus | Yes: at most six sessions, and the only Claude model here that is not being compared |

## Decision Log

- 2026-12-29: The reader is tested before the parser, because the parsing agent checks each of its suggestions and two models can be compared on the same starting findings.
- 2026-12-29: The sources are ones never checked, because a checked file no longer holds its starting findings.
- 2026-12-29: The recommendation's limits were tightened from two thirds found and half wrong to 80% found and 20% wrong.
- 2026-12-29: Startup text is measured here and changed elsewhere.
- 2026-12-29: A personal setting was chosen over naming a model in the procedure.
