---
id: 6jd0wyp9
next_action: Merge pull request 25, which adds the approved decision record keeping Opus 5.6 as the fresh reader, then run /plan-close.
blocked_by: []
depends_on: []
related: [2ipfjk5n, ayjubbfg, jpvg4qad, u0qhrwmp]
reviewed_commit: 0426e82aeaa5309cae9523a22a078e924df34f88
worktree: sleepy-antonelli-ac4063
case_study: write
---

# Find out whether a cheaper model can look for missed claims, and use it if it can

## Summary

After parsing, up to three fresh readers reread the whole source for claims the findings missed or overstated. Every stored check so far ran on Claude Opus 5.6, and six videos took 18 readers. This plan gives the same three sources and the same starting findings to Opus 5.6 and Sonnet 5.6, has every suggestion judged without showing which model made it, and compares what holds up with what it cost. Haiku 5.5 is tried only if Sonnet passes. The limits for adopting are fixed here, before any result. If a model passes and the owner agrees, the fresh reader's step names a level of work, such as light or standard, and each person's settings say which model does that level. No procedure names a model or a vendor.

## Terms

| Term | Meaning here |
| --- | --- |
| Fresh reader | A subagent or new session that rereads one source and lists missed and unsupported claims (`stages/02-parsing/references/coverage-check.md`) |
| Suggestion | One line from a reader: a missed claim, or a claim that says more than its quotes |
| Point | What a suggestion says. Two readers who raise the same thing make two suggestions and one point |
| Sound | The blind judge says the point holds up, by the rules under "Judging" |
| Starting findings | A findings file as parsing first wrote it, before any reader changed it |
| Startup text | What the agent tool loads into every new session before it opens a file: its own instructions, tools, and the owner's rules |
| Run folder | One reader's own small storage folder, `<trial folder>/runs/<run code>/` |
| Level | How capable a model a job needs: `light`, `standard` or `strong`. A procedure names the level; a person's settings match it to a model |
| Trial folder | The folder `roborepo scratch 6jd0wyp9` prints, outside this repository and the storage folder. It is removed 14 days after its last change |

## Context

### Current state

- `stages/02-parsing/CONTEXT.md` (Coverage check) starts the readers, and `coverage-check/update_check.py` prints each one's prompt. Neither says which model to use, so a subagent usually gets the parsing agent's model.
- The parsing agent judges every suggestion against the source before it changes the findings. A wrong suggestion therefore costs work but not correctness. A missed one costs correctness, and nobody sees it.
- On 2026-12-29 storage held 16 findings files. Seven have a check file. Nine do not, `yt-VsPfCtHwNQQ` among them. The request for this plan says those nine are unchecked on purpose, and must not be checked without the owner's yes.
- The repository was read at the commit in `reviewed_commit`, where pull request 22 merged. Since then the reader's prompt also names the subject.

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
| One pass in Codex on a short invented source | 28,808 tokens. Claude Code passes on a short real video reported 84,968 to 87,074, so the two are only roughly comparable | The same trial results |

A reported count is the size of the reader's context at its last step, not what was billed: each step sends the context again, mostly from the cache. Startup text was about 70% of a 90,000-token reader if it is still the size it was on 2026-12-24, which nobody has checked since.

Prices for a million tokens, from [Anthropic's pricing page](https://platform.claude.com/docs/en/about-claude/pricing) on 2026-12-29:

| Model | New input | Cache write, 5 minutes / 1 hour | Cache read | Output |
| --- | --- | --- | --- | --- |
| Opus 5.6 | $4 | $5 / $8 | $0.20 | $20 |
| Sonnet 5.6 | $2 | $2.50 / $4 | $0.10 | $10 |
| Haiku 5.5, prompt up to 100,000 tokens | $0.10 | $0.125 / $0.20 | $0.01 | $0.50 |
| Haiku 5.5, prompt over 100,000 tokens | $0.50 | $0.625 / $1 | $0.05 | $2.50 |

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
- If a model passes, let a person choose the reader's model, from any vendor or an open-weight one, without editing the procedure.
- Know how much of a reader's cost is startup text today.

## Non-goals

- **A cheaper parser.** First drafts have no sound baseline to compare with, a weak draft harms every later stage, and `jpvg4qad` is changing how they are drafted. The same trial method can be used once that has settled.
- **Research's second reader.** It uses `stages/_shared/fresh-reader.md` too, but tries to prove an answer wrong, which this test says nothing about.
- **Judging finished claims with a cheap model.** Backlog plan `ayjubbfg` tests that: one claim beside its quotes, never the whole source.
- **Levels for every stage.** The levels are defined here and used only by the fresh reader. Intake, first drafts, ranking and research keep whatever model the owner's tool runs, until a later plan gives them levels.
- **Testing open-weight models.** The setting can name one if the owner's tool can start it. Any model should pass this plan's kind of test before it is relied on.
- **Making startup text smaller.** This plan only measures it.
- **Checking or changing stored findings.** The trial works on copies. The nine unchecked files stay unchecked.
- Changing the three-pass limit or the verdict rules.

## Proposed design

```mermaid
flowchart TD
    A[Freeze three sources and their starting findings] -->|copies| B[Source 1: two readers per model]
    B -->|judge blind, owner checks| C{Clearly worse than Opus?}
    C -->|yes: stop early| O[Owner decides]
    C -->|no| D[Sources 2 and 3: the same]
    D -->|judge blind, owner checks| E{Which result?}
    E -->|Sonnet passes: repeat with Haiku| B
    E -->|Sonnet fails or undecided, or Haiku is done| O
    O -->|adopts a model| S[Give the fresh reader a level]
    O -->|every decision| R[Write the decision record]
```

### The three sources

All three were parsed by Opus 5.6 on 2026-12-25 and never checked, so their findings are untouched first drafts. The rules for taking claims have gained two lines since then, on naming speakers and on claims added by a check. Both models read the same drafts, so this does not favor either:

| Source | Words | Claims | Why |
| --- | --- | --- | --- |
| `yt-VsPfCtHwNQQ` (first) | 2,627 | 13 | Short |
| `yt-956DPSPX4wg` | 4,744 | 10 | Middle |
| `yt-VLonoD9m4VY` | 8,458 | 16 | Long, where a smaller model is more likely to skip something |

The owner allowed copies of these three on 2026-12-29. The copies stay outside `02-parsing/`, and the stored files stay unchanged and unchecked. If one turns out to be unusable, ask the owner before using another: `yt--K91f75tYjU` (2,910 words) could replace the short one and `yt-yeigEJPhag0` (13,297) the long one, but nothing is close to the middle one. If fewer than three sources can be used, the best result a model can get is "Undecided".

The copies are frozen before the first reader. A change to how claims are drafted then cannot affect the comparison, whichever lands first.

### Running the readers

Each reader gets its own run folder, so none sees another's pass:

```text
<trial folder>/
  before.json                        a hash of every file in the owner's storage except .DS_Store
  runs/<run code>/                   one per reader: programming/subject.md,
                                     programming/02-parsing/findings/<id>/ with findings.md and check.md,
                                     and 01-intake/sources/<id>/ where the chosen commit expects it
  keys/runs.json                     run code -> source, model, effort, tokens, cost
  keys/<id>.json                     item number -> run code, or planted
  judging/<id>/                      all the judge gets: the source, starting-findings.md,
                                     subject.md, what-to-take.md, to-judge.md;
                                     it writes verdicts.json here
  owner/<id>.md                      the items the owner judges, with no verdict shown
  reader_trial.py                    prepares, collects, shuffles and scores; standard library only
  report.md                          results, recommendation, and the owner's decision
```

1. Copy the files, then create each run's check file with `update_check.py start` on the copied findings. Use one commit of this repository for every reader, Haiku's included, and record it. Do not merge `main` into this plan's branch or edit the procedures there until the last reader has finished. Put `01-intake/` where that commit's `setup/AGENTS.md` says: inside `programming/` at `0426e82`, or beside it once `u0qhrwmp` has merged.
2. Start each reader with the prompt that command prints, plus one line: `This is a trial: use <absolute path of the run folder> as <storage>, not the one in the settings.` An earlier trial did the same. Never edit the owner's settings file for this.
3. Run each reader as a new session from the top of the repository, with the model's full name and the same effort for all (`medium`, the default for all three):

   ```bash
   claude -p "<prompt>" --model claude-sonnet-5-6 --effort medium --output-format json \
     --permission-mode acceptEdits --add-dir <run folder>
   ```

   The flags are in `claude --help` for version 2.1.309, but this command has not been run. An agent's sandbox may hide Claude Code's sign-in, so it may need permission to run outside the sandbox, or the owner's terminal. Try it on one invented source first, and check that the reader wrote its section and what the output reports about cost.
4. Take each reader's cost from that output if it gives a dollar figure that agrees with the price table on the first try. Otherwise work it out from the session's transcript, one request at a time, because the cache price depends on the kind of cache write and Haiku's price on the size of each request.
5. Run the readers of one source one after another, alternating models. Readers on the same model started close together may share cached startup text, which makes the later one look cheaper, so note each start time.

A run counts only when its check file has one complete section for pass 1, its findings file is unchanged, and it ran on the model asked for:

| What went wrong | What to do |
| --- | --- |
| A permission, sign-in or tool fault, or the wrong model | Fix the cause and run it again. It says nothing about the model |
| The reader finished but wrote no section or a broken one, or changed the findings | Run it again once in a new run folder. If that fails too, count it as a reader that found nothing, and say so in the report |

Only pass 1 is tested. Later passes depend on how the parsing agent answers pass 1, so they would mix two effects. That a model good at pass 1 is also good at passes 2 and 3 is an assumption, and the decision record says so.

### Judging

For each source, `reader_trial.py` puts every suggestion from its readers in one shuffled, numbered list, `to-judge.md`. Each item shows whether it is a missed or an unsupported claim, and whether its quote was found exactly once in the source. The script leaves out the pass headings, which name the model, and changes no wording: `yt-VLonoD9m4VY` is itself about Claude models, so their names appear in its claims.

**Planted items.** The agent running the trial adds four wrong suggestions to each list, worded like the others and marked only in `keys/`: two "missed" claims that the findings already hold in other words, and two complaints about claims that say no more than their quotes. They are left out of scoring. They catch a judge that accepts everything.

One new session judges one source, from its own `judging/<id>/` folder, which holds everything it needs. `what-to-take.md` is a copy of `stages/02-parsing/references/findings.md`.

```bash
claude -p "<judge's prompt>" --model claude-opus-5-6 --effort high --output-format json \
  --permission-mode acceptEdits --safe-mode
```

This command has not been run either. `--safe-mode` keeps the owner's rules out. The prompt holds the rules below, says that several readers wrote the list, and tells the judge to open nothing outside its folder. It mentions neither models, a trial nor planted items. For each item the judge writes in `verdicts.json`:

| Field | Values |
| --- | --- |
| Point | A number shared by all items that say the same thing |
| Verdict | `sound` or `not sound`, with one sentence of reason |

- A **missed claim** is sound when the source makes it, "What to take" in `what-to-take.md` asks for it, it is as significant as the claims already taken, and no claim already says it.
- An **unsupported claim** is sound when the claim does say more than its quotes.
- A wrong or repeated quote does not make a point unsound, because the parsing agent can copy the quote again. Count it apart.

The judge is Claude Opus 5.6, by the owner's choice. It is also the model the others are compared with, so it judges its own suggestions beside theirs and may favor them, even without being told who wrote what. Such a lean would make a cheaper model look worse, not better: a pass stands in spite of it, while a fail or an undecided result could be partly due to it. The owner's check watches for that.

**The judge is checked before any limit is applied:**

| Check | Passes when |
| --- | --- |
| Planted items, on every source | The judge calls at least three of the four not sound |
| The owner judges eight items after the first source, and eight more from the other two, without seeing the verdicts | They disagree with at most two of the eight |

The owner's eight are drawn at random from the readers' suggestions, never the planted items, four of each verdict and as evenly from the models compared as that allows; when one verdict has fewer, the other fills the eight. The report says which model each disagreement favored. If two or more disagreements all favor Opus 5.6, tell the owner before using the result. If there are fewer than eight items, they judge them all.

When a check fails, correct the rules in the judge's prompt with the owner. A new session then judges every source judged so far under the corrected rules, with new planted items, and the owner's earlier answers are compared with its verdicts. This happens once in the whole test. If a check still fails, or fails again later, the model being tested then is undecided and testing ends.

### Scoring

For each model, over the sources judged so far:

| Measure | How |
| --- | --- |
| Sound points | Distinct sound points each reader found, averaged over the model's two readers, then added up over the sources. Missed and unsupported claims are also counted apart |
| Share of Opus | The model's sound points divided by Opus's. Leave out a source where Opus has none to compare with |
| Wrong suggestions | Suggestions judged not sound, divided by all the model's readers made; zero when it made none |
| Cost | Dollars per reader, averaged. Reported tokens are given beside it |
| Noise | On each source, the difference between the two Opus readers' sound points. Add up the differences and divide by the sum of the larger counts |

A cheaper model may find sound points that Opus missed. They count for it in full, so the share can pass 100%.

### What the test should cost

By the price table, and not measured: an Opus reader that writes about 95,000 tokens to the cache, rereads them over some ten steps and produces about 10,000 tokens costs roughly $1, and a Sonnet reader half that. So the first source is about $3 for four readers, and all three about $9 for twelve, plus one to three judge sessions, also on Opus 5.6. The first tries of the commands give real figures. Tell the owner if they come out more than twice as high, before going on.

### Limits, fixed before any result

These may change only before the first reader starts. They apply to Sonnet, and then to Haiku if it is tried.

**After the first source, stop early** when the model found fewer than half of Opus's sound points, or more than half of its suggestions were wrong.

**After all three sources,** take the first row that fits:

| Result | When |
| --- | --- |
| Fail | It found under two thirds of Opus's sound points, or more than a third of its suggestions were wrong, or it cost more than 70% of an Opus reader |
| Undecided | It meets every "Pass" limit, but the noise is over 20% |
| Pass | All of these: at least 80% of Opus's sound points; at least 80% of Opus's sound missed claims; on each source, at least half of Opus's sound points of both kinds together; at most 20% of its suggestions wrong |
| Undecided | Anything else |

**Haiku is tried only if Sonnet passes.** A new judge gets all of a source's suggestions together, those from Opus and Sonnet included, so that Haiku and Opus are compared on the same verdicts. The same checks apply: planted items on every source, and eight of Haiku's items for the owner before its result is used. Haiku's early stop needs only the planted items checked, since it can only end the extra test. Sonnet's result is settled and does not change.

Recommend to the owner the first row that fits:

| Results | Recommendation |
| --- | --- |
| Haiku passes | Haiku |
| Sonnet passes | Sonnet, whatever became of Haiku |
| Sonnet is undecided | Keep Opus for now. Testing more sources would be a change to this plan, for the owner to ask for |
| Sonnet fails or stops early | Keep Opus |

The owner decides in every case.

### Startup text

This plan measures it because the test already collects most of the numbers. For each model compared, start two sessions with the prompt `Reply with ok.` and record their tokens and cost. Price the startup tokens as a cache write even when they were read from the cache, since a session started soon after another finds them there:

| Session | Shows |
| --- | --- |
| The reader command above | What every reader in this trial starts with |
| The same command with `--safe-mode` | What is left without the owner's rules, skills, hooks and tool servers |

The report divides the cost of the first session by the cost of a reader on the same model, with that reader's startup text priced as a cache write too. That is the least startup text costs, because a reader also rereads it from the cache at every step. Writing 63,800 tokens to the cache once costs $0.32 to $0.51 at Opus prices, so starting readers with less text could save as much as changing the model does.

If the share is over half, offer the owner a follow-up plan. It is a separate change: it depends on the agent tool, would help on every model, and also touches research's second reader.

### If the owner adopts a model

The procedure says how capable a model the job needs, and the person's settings say which model that is for them. `setup/AGENTS.md` defines the levels in words, with no model named:

| Level | The model to put there |
| --- | --- |
| `light` | The cheapest one that follows written steps reliably |
| `standard` | A mid-priced one for everyday work |
| `strong` | The most capable one you are willing to pay for |

A job gets the lowest level a test has shown to be good enough, not one guessed from how hard it looks. The fresh reader gets `light` if Haiku is adopted, or `standard` if Sonnet is. The decision record names the models that were tested, as evidence.

One optional group in `~/.config/research-bots/settings.yml` matches levels to models:

```yaml
# Optional. Which model does each level of work, by the name your agent tool knows it by.
# Leave out a level, or all of them, to let your tool choose.
# So far only parsing's fresh reader uses one: <light or standard, as adopted>.
# models:
#   light: <model name>
#   standard: <model name>
#   strong: <model name>
```

| File | Change |
| --- | --- |
| `setup/settings.example.yml` | The lines above, commented out |
| `setup/AGENTS.md` | A row in the settings table marked optional, and a short section, "Choose a model for an agent you start": the table of levels, which jobs use one so far, and the rule. Start the agent on the model the settings give for its level. If they give none, or the tool cannot start that model, let the tool choose. Say in the report when a model was set but not used. A missing value is never asked for |
| `stages/02-parsing/CONTEXT.md` | A row in Inputs for that section, and in step 2 of the Coverage check loop only the reader's level and a pointer to it. The file is at 1,999 words at `0426e82` and 1,998 once pull request 23 merges, and the repository check warns above 2,000. Count again after merging `main`, and shorten something nearby to make room |

- Only the agent that starts a reader can follow this. The model of a session already running is the owner's choice in their tool, and no procedure can change it.
- When a level has no model, do not take another level's: the owner did not choose that.
- `strong` has no user yet. It is defined now so that a later plan for the other stages does not have to change the setting's shape.
- `stages/_shared/fresh-reader.md` stays as it is, because research reads it too.
- `update_check.py` stays as it is. The reader already writes its model in its pass heading, and the parsing report already gives it.
- The owner's own settings file is changed only after the merge, with their yes, and once `jpvg4qad` has counted its new sources. Until then no level has a model, so their tool chooses the reader's model as it does today.

Levels are chosen over the alternatives:

| Alternative | Why not |
| --- | --- |
| Name the model in the procedure | Ties the repository to a vendor, and goes stale with each release |
| One setting for the fresh reader's model | Works for this step, but each further step would need a setting of its own |
| Say "use a low-cost model" in the procedure | Each agent would guess which, and an untested one could be picked |
| Pass it as an argument to `update_check.py` | The script starts no reader, so it could only repeat the name |

### Other work this touches

| Work | Relation | What to do |
| --- | --- | --- |
| "Write claims that their quotes already support, before a fresh reader sees them" (`jpvg4qad`), in review as pull request 23 | It has the parsing agent reread its claims before saving, then counts what pass 1 flags in the next five sources parsed, or ten if the result is unclear. That count is fair only while Opus 5.6 reads pass 1. It also edits `stages/02-parsing/CONTEXT.md`: Inputs, step 5 and step 3 of the Coverage check | The test can run before or after it merges, because it uses drafts made earlier. A level can be merged too, since it changes nothing until the settings name a model. **Give the reader's level a model only after that count is finished.** Merge `main` before editing the contract; this plan changes step 2 of the Coverage check, not step 3. If better drafts leave pass 1 with fewer than about five suggestions a source, half of today's, the gap measured here may no longer hold: repeat the test |
| "Store each source once and parse it for any subject" (`u0qhrwmp`), started | It moves `01-intake/` out of the subject folder, and edits `setup/AGENTS.md` and `stages/02-parsing/CONTEXT.md` | Either order works. The run folders follow the layout of the readers' commit, wherever the sources were copied from. If the owner's sources are moved during the test, compare the storage hashes by content, not by path. Whichever changes the contract second merges `main` first and counts its words again |
| Levels for the other stages, with no plan yet | It would use the levels defined here | The owner expects simple stages to need less capable models, and ranking and research stronger ones. Offer that plan once this one is decided. Each stage needs its own measure of good work before its level is lowered |
| `ayjubbfg`, a judge of finished claims | It also tests Haiku, on another job | Neither result stands in for the other. Its outline puts the judge's model name in the settings file; an adopted judge should use a level instead. If a judge is adopted later, readers need to look less for unsupported claims, which is why those are counted apart here |

## Implementation plan

### 1. Prepare

- [x] Get the owner's yes to copy the three findings files, leaving the originals unchanged (2026-12-29)
- [x] Show the owner the limits, the number of readers (12, or 4 after an early stop, and up to 6 more for Haiku), the judge and the expected cost, and get their yes to start the test. Start no reader or judge before it
- [x] Hash the owner's storage into `before.json`, then copy the three sources and their findings
- [x] Write `reader_trial.py`. It takes this repository's path as an argument and adds `stages/02-parsing/coverage-check/` to its import path, so that it can use `suggestions` from `update_check.py`. That function gives line numbers and text only, so look up the heading above each line to tell missed from unsupported
- [x] Check its scoring on a small example worked out by hand
- [x] Try the reader command once on an invented source, settle where the cost comes from, and record the startup text for Opus and Sonnet
- [x] Try the judge command once on an invented list, and check that it writes `verdicts.json`

### 2. Compare Opus and Sonnet

- [x] Run two Opus and two Sonnet readers on `yt-VsPfCtHwNQQ`, then have them judged
- [x] Check the planted items, and have the owner judge eight items; if either check fails, judge again as "Judging" says
- [x] Score the source, copy the counts into this plan, and apply the early stop
- [x] If it goes on, run the other eight readers and have them judged
- [x] Do both checks again on the new sources Done: the planted items passed; the owner's check failed, 6 of 8
- [x] Score all three sources, copy the counts into this plan, and take the result from the limits

### 3. Try Haiku, only if Sonnet passes

- [x] Record Haiku's startup text, then run two readers on `yt-VsPfCtHwNQQ`, have a new judge take all of that source's suggestions together, check the planted items, score, and apply the early stop Not run: Sonnet did not pass, so Haiku was not tried
- [x] If it goes on, do the same on the other two sources Not run: Sonnet did not pass, so Haiku was not tried
- [x] The owner judges eight of Haiku's items before its result is used Not run: Sonnet did not pass, so Haiku was not tried

### 4. Decide and record

- [x] Write `report.md` with the measures, the result by the limits, the startup share and a recommendation. This plan gets the counts only, never a claim or quote
- [x] Check the storage hashes, then ask the owner to decide
- [x] Write the decision record with `scripts/new-adr.sh "<decision>"`: the models and date tested, the numbers, what was not tested, and when to test again. If a model is adopted, the same record covers the levels, the alternatives turned down, and what happens when a level has no model
- [x] Offer the owner a plan for giving the other stages levels, whatever the result; if no model was adopted, that plan also defines the levels Offered as a session card on 2026-12-30
- [x] If startup text is over half of a reader's cost, offer the owner a follow-up plan It is 51% on Sonnet and 48% on Opus, at least. Offered as a session card on 2026-12-30

### 5. Put the model into use, only if the owner adopts one

- [x] Merge `main`, then make the changes under "If the owner adopts a model", in the same pull request as the decision record Not run: the owner kept Opus 5.6, so nothing was put into use
- [x] Try the changed step on an invented source: with a model for the reader's level, with a model only for another level, with no `models` group, and with a model name the tool does not know Not run: the owner kept Opus 5.6, so nothing was put into use
- [x] Update the changelog and the other documents below Not run: the owner kept Opus 5.6, so nothing was put into use
- [x] Add a `## Post-merge checks` entry to this plan: once the count in `jpvg4qad` is finished, and with the owner's yes, their settings give the reader's level a model, and the next real coverage check's pass headings show it. The entry says that it waits for that count Not run: the owner kept Opus 5.6, so nothing was put into use

## Validation

- [x] The limits and the list of sources were not changed after the first reader started
- [x] Every accepted run used the model, effort and commit it was meant to, and left its findings file unchanged All 12 ran at `965e25b` and medium effort, checked by the script; none was repeated
- [x] Nothing in a `judging/` folder says which model or run wrote an item The drafts there name Opus 5.6 as their parser. It is also one of the models compared, but nothing says which items its readers wrote
- [x] Scoring gives the right counts on the worked example, which includes a point raised by two readers, a wrong suggestion, a planted item, and a reader with nothing to add
- [x] Both checks of the judge passed before each limit was applied (for Haiku's early stop, the planted items alone), or the model was reported as undecided Reported as undecided
- [x] The storage hashes match, apart from files another session is known to have changed or moved Every moved file has the content it had; the move and the rebuilt review page belong to pull request 24. The comparison was made after the last judging. A new subject folder, `consulting/`, appeared later that day; this test wrote nothing in storage
- [x] The pull request holds no claim, quote or stored text
- [x] `python3 scripts/check_repo.py` passes
- [x] If a model was adopted, all four cases in part 5 did what the procedure says Not run: no model was adopted

If the test stops early, tick what did not run with "not run: stopped after the first source".

## Documentation impact

| Document | Update |
| --- | --- |
| `docs/adr/` | One new record in every case. If a model is adopted it amends 0019, which says nothing about the reader's model. Take the next free number after merging `main`: `u0qhrwmp` adds a record too |
| `CHANGELOG.md` | Only if adopted: a line under Added for the levels and their setting. Otherwise the pull request says why none is needed |
| `setup/AGENTS.md`, `setup/settings.example.yml`, `stages/02-parsing/CONTEXT.md` | Only if adopted, as listed above |
| `README.md` | Only if adopted: "Level" in its list of words |
| `GOALS.md`, `docs/workflow.html` | None: both already say cheaper models can do bulk work |

## Results

Counts only. A cost is dollars per reader by the price table, which agreed with what Claude Code reported in every session.

| Source | Model | Sound points, each reader | Average: all, missed, unsupported | Wrong suggestions | Cost per reader |
| --- | --- | --- | --- | --- | --- |
| `yt-VsPfCtHwNQQ` | Opus 5.6 | 13, 13 | 13, 5, 8 | 0 of 26 | $0.58 |
| `yt-VsPfCtHwNQQ` | Sonnet 5.6 | 16, 19 | 17.5, 9, 8.5 | 3 of 38 | $0.32 |
| `yt-956DPSPX4wg` | Opus 5.6 | 10, 10 | 10, 3, 7 | 0 of 20 | $0.59 |
| `yt-956DPSPX4wg` | Sonnet 5.6 | 10, 10 | 10, 2, 8 | 0 of 20 | $0.36 |
| `yt-VLonoD9m4VY` | Opus 5.6 | 13, 17 | 15, 7.5, 7.5 | 2 of 32 | $0.63 |
| `yt-VLonoD9m4VY` | Sonnet 5.6 | 14, 10 | 12, 7, 5 | 0 of 24 | $0.35 |
| All three | Opus 5.6 | | 38, 15.5, 22.5 | 2 of 78 | $0.60 |
| All three | Sonnet 5.6 | | 39.5, 18, 21.5 | 3 of 82 | $0.34 |

After the first source: 135% of Opus's sound points and 8% wrong, so the test went on.

**Result: undecided.** After all three sources the judge failed the owner's second check, with its one correction already used, so its verdicts decide nothing. Taken at face value they would have been a pass: 104% of the sound points, 116% of the missed claims, 4% wrong, 58% of the cost, noise 10%. With the owner's six differing verdicts put in place of the judge's, the share is 101%.

| Check of the judge | First judging | After the rules were corrected |
| --- | --- | --- |
| Planted items refused on `yt-VsPfCtHwNQQ` | 4 of 4 | 4 of 4, new ones |
| The owner's second eight that differ from the judge | | 6, a fail. By who had raised each point: 3 tilted toward Sonnet, 1 toward Opus, and 2 made no difference because both models had raised it |
| The owner's first eight that differ from the judge | 3, a fail; each time the judge had turned down a Sonnet suggestion the owner accepted | 0. The same eight answers shaped the corrected rules, so this is weak evidence |

The planted items on the other two sources were refused too, 8 of 8. The whole test cost $9.35 by list price.

Startup text, in tokens, measured on 2026-12-30: Opus 42,471 (21,264 with `--safe-mode`), Sonnet 54,570 (30,084 with `--safe-mode`).

## Risks

| Risk | Response |
| --- | --- |
| Three sources by one parser are still a small sample | Report counts beside percentages, use the gap between Opus readers as the measure of noise, and claim nothing about web pages or other subjects |
| The judge prefers a style of writing | It is Opus 5.6, so it may prefer Opus's suggestions. It does not see who wrote them, gives a reason for each verdict, must reject planted items, and is checked blind by the owner |
| A cheap reader looks good because it finds little | Sound points are compared before cost |
| Sonnet or Haiku takes more steps and uses up its lower price | Dollars are compared, not the reported token count |
| A Haiku prompt passes 100,000 tokens, where its price is five times higher | Use a cost that prices each request by its own size, and report how many passed it |
| A result goes stale when new models come out | The record names the exact models and date. The method is in this plan, so another model can be tried the same way even after the trial folder is gone |

## Open questions

None blocks starting the work. The owner is asked about them in the first task, and the defaults apply unless the owner changes them before the first reader starts.

| Question | Default |
| --- | --- |
| Is finding 80% of what Opus finds good enough to adopt? | Yes. Raise it if a missed claim matters more than the saving |
| Are two readers per model on three sources worth it? One each would halve the cost, but would not show how much two Opus readers differ | Yes, with the early stop |

## Decision Log

- 2026-12-29: The reader is tested before the parser, because the parsing agent checks each of its suggestions and two models can be compared on the same starting findings.
- 2026-12-29: The sources are ones never checked, because a checked file no longer holds its starting findings.
- 2026-12-29: The recommendation's limits were tightened from two thirds found and half wrong to 80% found and 20% wrong.
- 2026-12-29: Startup text is measured here and changed elsewhere.
- 2026-12-29: The owner chose levels of work, matched to models in personal settings, over one setting for the fresh reader. They want no vendor's models in the procedures, may try open-weight models, and expect stages to need different models. Only the fresh reader uses a level under this plan.
- 2026-12-29: The owner allowed copying the three unchecked findings files, with the originals left unchanged: "Yes, allow copies". The answer was given in another session and passed on to this one. It does not cover starting the test, adopting a model or promoting this plan.
- 2026-12-29: An adopted model waits for the count in `jpvg4qad` before the owner's settings use it. That plan had already decided that the reader's model must not change during its count, and an unset level changes nothing, so the pull request itself need not wait.
- 2026-12-29: Every reader runs on one commit with the storage layout that commit expects, because `u0qhrwmp` may move the sources while the test runs.
- 2026-12-29: Case study: write. The test method and the choice of levels over named models could help readers outside the project.
- 2026-12-29: The owner does not want Fable used in this test. The judge is Opus 5.5 instead: capable, not compared, and at Opus 5.6's prices. Because the two are close relatives, the owner's check now also looks for verdicts that favor Opus 5.6.
- 2026-12-30: The owner chose Opus 5.6 as the judge, in place of Opus 5.5. It is also the baseline, so the plan says which way that could tilt the result, and keeps the owner's blind check and its count of which model each disagreement favored.
- 2026-12-30: Every reader runs on commit `965e25b`, where pull request 23 has merged, with `01-intake/` inside the subject folder as that commit expects.
- 2026-12-30: A `frozen/` folder in the trial folder holds the one copy that every run folder is made from, so that no run is copied from storage later than another.
- 2026-12-30: Readers and judges start without the `CLAUDE*` variables of the session that starts them, because one of those sets the effort level. The alternative, leaving them, could have changed what the flags ask for.
- 2026-12-30: Each session has a spending stop of $5, about five times what a reader should cost, so that a runaway session cannot spend without limit.
- 2026-12-30: The owner approved the limits, the readers, the judge and the expected cost of about $15 as shown: "Yes, start as described". The limits did not change.
- 2026-12-30: Readers and judges run outside the agent's sandbox, which hides Claude Code's sign-in.
- 2026-12-30: Readers run in one lane for each model, two lanes side by side, and one after another within a lane. Running all of them in turn would take twice as long, and the plan's reason for it, that readers on the same model share cached startup text, only concerns readers within a lane.
- 2026-12-30: The judge failed the owner's first check, so its rules were corrected once, with the owner (user decision). Added: leaving out a hedge, condition or limit that a quote holds counts as saying more than the quote, whatever the claim's kind; and a step the source says a developer has to take is significant even when it is routine, while a detail of a tool's inner workings is not. No further correction is allowed: if a later check fails, the model being tested is undecided and testing ends.
- 2026-12-30: The owner answered item C of the second eight in words that fit either verdict, and was asked which one it was before any answer was compared with the judge's. They chose sound.
- 2026-12-30: The judge failed the owner's second check, so Sonnet is undecided, Haiku was not tried and testing ended, as the plan's rule says.
- 2026-12-30: The owner decided to keep Opus 5.6 for now (user decision), over adopting Sonnet anyway or extending the test.
- 2026-12-30: The owner was first told that five of the six differences tilted toward Sonnet, which was wrong. Asked again with the corrected count, they still chose to keep Opus 5.6 (user decision).

## Completion summary

Closed on 2026-12-30. The fresh reader keeps running on whatever model the agent tool chooses, which so far has been Opus 5.6. Sonnet 5.6 cost 58% as much per reader and, by the judge's count, found as much. But the judge disagreed with the owner on six of the last eight items, so by the limits set beforehand the result is undecided. Haiku 5.5 was not tried, and no levels or settings were added. Pull request 25 merged the decision record, `docs/adr/0029-keep-the-fresh-reader-s-model-as-it-is-until-a-trusted-judge-can-compare-a-cheaper-one.md`, unchanged from the approved commit.

## Verification

- Approved commit: 8aada446b0cd07a01aa01a0ae9f99a3728a29142, which is also the branch tip. The merged files are identical to it
- Absorbing commit: 9088a9f99165c4511fd876f5504d1041469f46d9
- CI: the Tests workflow passed for the absorbing commit
- `python3 scripts/check_repo.py` on main at 9088a9f, run on 2026-12-30: all repository checks passed
- The trial script's worked example, run again at close: passed
- The trial's saved verdicts and costs, scored again at close: every figure for the two models in the decision record matches (78 and 82 suggestions, 38 and 39.5 sound points, 2 and 3 wrong, $0.60 and $0.34 per reader, noise 10%). The owner's second check again gives 6 of 8 differing, a fail
- Docs of record checked against main at 9088a9f: the decision record and its row in `docs/adr/README.md`. `AGENTS.md`, `README.md`, `GOALS.md`, `setup/` and `stages/` name no Claude model, as the record says. No changelog line was needed, because no model was adopted
- Not checked again at close: the startup text figures and the comparison of the owner's storage, whose evidence is under Results and Review
- Never tested, as the decision record says: passes 2 and 3, web pages, other subjects, Haiku 5.5, and models from other vendors

## Review

### Findings

- [x] The decision record said five of six differences tilted toward Sonnet; it was three, with one toward Opus and two neutral — fixed, and the owner was asked again
- [x] The decision record overstated what loading less startup text could save — fixed with the calculated figure, about a quarter of a reader's cost
- [x] The decision record gave the reason the judge and owner differed as a fact — fixed, marked as likely
- [x] The decision record gave Sonnet's saving as the most any cheaper reader could save — fixed
- [x] A ticked check said the parser's model had written none of the judged items, but Opus readers wrote 78 of them — fixed

### Verification

- Validation pass 1 at e54e48c (fresh-context subagent): three actionable findings and two notes, all fixed in 6c35035
- Validation pass 2 at 6c35035 (fresh-context subagent): two actionable findings and four notes, all fixed in 3a896ce
- Validation: clean on pass 3 at 3a896ce (fresh-context subagent), with three optional notes. They were applied afterwards as wording only, and not validated again
- `python3 scripts/check_repo.py` passes. The trial script's worked example passes (12 tests)
- Human-review pass at 8aada44 (fresh-context validator): clean, including the wording applied after pass 3. It recomputed every number in the decision record from the raw trial files, and all matched
- CI passed at 8aada44 (tests on Python 3.9 and 3.13, ruff). `python3 scripts/check_repo.py` and the trial script's 12 tests passed in this review
- Stored content compared again with the hashes from before the test: only the known file moves, the rebuilt review page and the separate `consulting/` subject differ
- The owner approved the reviewed commit in the review session on 2026-12-30: "Approve 8aada44"

### Result

- Status: complete
- Reviewed implementation commit: 8aada446b0cd07a01aa01a0ae9f99a3728a29142
- Base commit: e134127d2b908341638b6a33e147365fff20e83c

### Approval
- Decision: approved
- Reviewed implementation commit: 8aada446b0cd07a01aa01a0ae9f99a3728a29142
- Confirmed by: human
