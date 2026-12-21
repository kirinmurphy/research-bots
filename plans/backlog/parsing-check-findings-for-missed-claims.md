---
id: 2ipfjk5n
next_action: The owner answers the open questions (how many reader passes at most, whether a reader flags unsupported claims, and whether it may propose cuts); then run /plan-promote on this plan once the findings plan and the topics plan have landed
blocked_by: []
depends_on: [p7w3kd9x, e4yfezdp]
related: []
reviewed_commit:
worktree:
---

# Check findings for claims that were missed

## Summary

Stage 02, parsing, turns one stored source into a findings file. Today a script proves that every quote in that file is really in the source, but nothing checks what the parsing agent left out. This plan adds a second check after the quote check: a **fresh reader**, a session that did not parse the source, reads the source, the findings and the topic file, and lists claims it thinks were missed and claims whose quote does not support them. The parsing agent adds each suggestion or turns it down with a reason. The loop repeats until a pass changes nothing, at most three passes, and each pass is recorded in a `check.md` beside the findings. The owner's review stays the last check.

## Terms

| Term | Meaning here |
| --- | --- |
| Source, stored file | One video, page or document that intake stored, and the text file of it that parsing reads (`page.md`, a transcript) |
| Findings file | `<storage>/02-parsing/findings/<id>/findings.md`: summary, numbered claims with exact quotes, open questions |
| `<storage>` | The owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |
| Parsing agent | The agent that wrote the findings file in this run |
| Fresh reader | A subagent or new session that starts with none of the parsing agent's context and reads only the files this plan names |
| Coverage check | The new step 7 of parsing: the loop of passes, recorded in `check.md`; also the name of the short section in `stages/02-parsing/AGENTS.md` that sends a fresh reader to its contract |
| Pass | One fresh reader's read of the source and findings, and the parsing agent's answer to what it found |
| Missed claim | A claim the source makes that meets the "What to take" rule in `stages/02-parsing/references/findings.md` but is not in the findings |
| Unsupported claim | A claim in the findings that says more than its quote does |
| Topic file, topic folder | `<topic folder>/topic.md`: what a research topic covers, what the owner cares about, and what to skip. The topics plan (see Dependencies) puts each source's intake and parsing output in a topic folder under `<storage>` |
| `check.md` | ICM's record of a check that is not a person: a file beside the output whose first line is `pass` or `fail: <why>` |
| ICM | Interpretable Context Methodology, the method this repository's stages follow (`docs/adr/0009-…`) |

## Context

### Current state

`stages/02-parsing/AGENTS.md` runs eight steps. Step 6 runs `stages/02-parsing/quote-check/check_quotes.py`, which proves each quote is found exactly once in the stored file. Step 7 adds the index row; step 8 reports to the owner. Its `## Check` section is the owner's review, which says the quote check "cannot judge either" whether a quote supports its claim or whether the claim is worth keeping.

Choosing claims is a judgment call. `references/findings.md` asks for "about 10, and up to 20 for a long source" claims "that would change how someone builds software". Nothing but the owner checks that the agent applied that rule well, so a claim the agent never wrote down is invisible unless the owner rereads the whole source.

The findings plan (`p7w3kd9x`) settled that parsing writes no `check.md`, because its one check is a person and the quote script is a Process step. The new check is not a person and has no other place to record its verdict, so this plan has parsing write one.

### What one pass costs

Measured on 2026-12-21 in the owner's storage folder. Tokens are estimated at four characters each.

| | Stored web page | Stored video |
| --- | --- | --- |
| Stored file | `page.md`, 72,222 characters (~18,000 tokens) | transcript, 9,376 characters (~2,300 tokens) |
| Findings file | Not parsed yet | 5,773 characters (~1,400 tokens), 12 claims |
| One pass reads, with `references/findings.md`, `references/coverage-check.md` and the topic file | ~23,000 tokens | ~6,000 tokens |
| Three passes | ~69,000 tokens | ~18,000 tokens |

ICM's guidance keeps what one step reads under about 8,000 tokens (its `references/core.md`, "Keeping steps small"). The web page already breaks that for parsing itself, and the findings plan records the difference. A pass cannot read less than the whole source, since a missed claim can be anywhere in it.

## Goals

- After the quote check passes, a fresh reader looks for missed and unsupported claims, and the parsing agent answers every suggestion.
- Every suggestion ends as a change to the findings or a recorded reason for turning it down, so the owner sees both.
- The loop ends on its own: when a pass changes nothing, or after three passes.
- The procedure works in any agent tool, including one that cannot start a subagent.
- The owner's review stays the last check, and now starts from a list of what the reader raised.

## Non-goals

- Judging whether a claim is true. That is stage 04, research.
- Replacing the owner's review, or letting the reader edit the findings file.
- Checking findings from several sources together.
- A script that judges coverage. Choosing claims is judgment; only the format of `check.md` is mechanical.
- Changing the quote check, other than running it again after each change.

## Proposed design

### Where it sits in parsing

The check becomes Process step 7 of `stages/02-parsing/AGENTS.md`, between the quote check and the index row. `## Check` stays the owner's review, as the quote check stays a Process step today.

```mermaid
flowchart TD
    W[5. Write findings] --> Q[6. Quote check]
    Q -->|fails| W
    Q -->|passes| N["Pass n starts: check.md first line set to fail: pass n not yet answered"]
    N --> S{Can the agent start a subagent or new session?}
    S -->|yes| R[7. Fresh reader pass n]
    S -->|no| H[Owner pastes the prompt into a new session]
    H --> R
    H -->|owner declines or cannot| F2["check.md: fail: no fresh reader could be run"]
    F2 --> I
    R -->|suggests nothing| P["check.md: pass"]
    R -->|suggests claims or corrections| A[Parsing agent adds each, or turns it down with a reason in check.md]
    A --> Q2[Quote check again]
    Q2 -->|fails| A
    Q2 -->|pass changed something, n < 3| N
    Q2 -->|pass changed nothing| P
    Q2 -->|changed something on pass 3| F["check.md: fail: three passes and pass 3 still changed the findings"]
    P --> I[8. Index row, 9. Report]
    F --> I
    I --> O[Owner's review]
```

### Files

```text
stages/02-parsing/
  AGENTS.md                    new step 7; steps after it renumbered; Inputs, Outputs, ## Check and Find findings name check.md;
                               a short Coverage check section that sends a fresh reader to references/coverage-check.md
  references/
    coverage-check.md          new: the fresh reader's contract, and the prompt that starts one
    findings.md                check.md's format, and how each suggestion's outcome is written in it
    cases.md                   new cases: no subagents, cap reached, a check.md with no index row, older findings, a recheck;
                               "Findings already there" counts only findings*.md
```

`coverage-check.md` is the reader's whole job in one file, with its own Inputs, Process and Outputs, so a new session in any tool can follow it from one line of prompt.

### What the fresh reader reads and writes

| Reads | Why |
| --- | --- |
| `setup/AGENTS.md` (Read the settings) | Where `<storage>` is, as parsing step 1 finds it |
| `<storage>/01-intake/sources/<id>/<stored file>`, named on the findings file's `File` line | The whole source; a miss can be anywhere |
| The findings file the prompt names, in `<storage>/02-parsing/findings/<id>/` | What was taken |
| `<topic folder>/topic.md`, its `## What it covers` and `## What to skip` | The same scope parsing takes claims by; like parsing, the reader does not judge by the owner's priorities |
| `stages/02-parsing/references/findings.md` | The same "What to take" and quoting rules the parsing agent followed |
| `stages/02-parsing/references/coverage-check.md` | Its own contract |
| The check file the prompt names, beside it, written so far | What earlier passes raised and how each was answered |
| `<storage>/01-intake/sources/<id>/check.md`, when there is one | What the stored text lost, so it does not flag a claim the text cannot carry |

It does not read the parsing agent's notes, the conversation, other sources' files or `page.html`. It writes only its own pass section in `check.md`, one line per suggestion. It never edits the findings file.

For each suggestion it gives the claim in one sentence and the exact quote that makes it, copied from the stored file, so the parsing agent can check the quote before taking it. It does not repeat a suggestion an earlier pass's section shows as turned down unless it disagrees with the reason, and then it says why.

### How the parsing agent answers

| Suggestion | Answer |
| --- | --- |
| A missed claim | Add it with a new number, following the rule in `references/findings.md` that a number is never changed or reused; or turn it down |
| An unsupported claim | Narrow the claim to what its quote says, add a quote, drop the claim (leaving a gap in the numbers), or turn it down |

The parsing agent ends each suggestion's line in the reader's section with its outcome, such as `Added as claim 13.` or `Turned down: <reason>.`, so each reason has one home, and the next reader and the owner both find it there. The findings file holds only what was taken. After answering, the agent runs the quote check again; added quotes must pass like any other.

### Starting a fresh reader

| The agent's tool can | Then |
| --- | --- |
| Start a subagent or a new session | Start one with the prompt from `coverage-check.md`, wait for its section in `check.md`, then answer it |
| Neither | Stop and give the owner the prompt to paste into a new session, in this tool or another. Continue when the owner says the pass is written. If the owner declines or cannot, end the loop with `fail: no fresh reader could be run` |

The prompt names only the contract, the source id, the findings file, its check file and the pass number:

```text
Follow stages/02-parsing/references/coverage-check.md in the research-bots folder for source <id>, findings file <findings file>, check file <check file>, pass <n>.
```

A pass that was not run by a fresh reader does not count. The reader names its model and how it was started at the top of its section, and the report repeats both.

### The `check.md` file

It sits beside the findings file it checks and takes that file's name with `findings` replaced by `check`: `check.md` for `findings.md`, `check-<YYYY-MM-DD>-2.md` for `findings-<YYYY-MM-DD>-2.md`, so a parse again never overwrites an earlier check. A later check of the same findings file, which the owner asks for, never changes the earlier check either: it writes `recheck-<YYYY-MM-DD>.md` beside it, with `-2`, `-3` added if that name is taken, as findings files are named, and its `Findings` line names the file it checks. This example is invented:

```markdown
pass

# Coverage check: Queues for small teams

- Findings: findings.md
- Passes: 2 of at most 3

## Pass 1, by <model>, as a subagent

### Missed

- Retrying a failed job needs a visible attempt count. Quote: "Keep an attempts column, or you will retry a poison job forever." Added as claim 3.
- Managed queues cost more than a small team expects. Quote: "The bill was the surprise, not the latency." Turned down: the speaker gives no figure, and cost is under the topic file's What to skip.

### Unsupported

- Claim 1 says "any team"; its quote says "if you already run Postgres". Narrowed claim 1.

## Pass 2, by <model>, as a new session

Nothing to add.
```

Who writes what:

| Part | Written by |
| --- | --- |
| First line, title, `Findings` and `Passes` | The parsing agent: it creates the file before pass 1 and updates the first line and `Passes` as the loop goes |
| A pass heading and its suggestions | The fresh reader, one line per suggestion |
| The outcome at the end of each suggestion's line | The parsing agent, after the pass |

| Line | Rule |
| --- | --- |
| First line | Rewritten when each pass starts, as `fail: pass <n> not yet answered`, so a stopped run leaves a fail naming the pass it stopped in. When the loop ends: `pass` if the last pass changed nothing in the findings; `fail: three passes and pass 3 still changed the findings` if the cap ended it; `fail: no fresh reader could be run` if the tool has no subagents and the owner declines or cannot start a new session |
| `Passes` | How many ran, of the cap |
| Pass heading | Number, model, and `as a subagent` or `as a new session` |
| Each suggestion | The claim, its quote, and its outcome |

`pass` means the last pass changed nothing, not that the reader agreed with every answer. The report names how many suggestions were turned down, so the owner reads those reasons first.

### The report and the owner's review

The line after the steps, which today says corrections "do steps 6 and 7 again", becomes steps 6 and 8: the quote check and the index row. Step 7 runs again only when the owner asks for a coverage check.

Step 9, the report, keeps the quote check's last line and adds `check.md`'s first line, the number of passes, the model and way each reader was started, and counts of claims added, corrected and turned down. `## Check` gains one sentence: the owner reads `check.md`, with its turned-down reasons, beside the claims. A `fail` verdict does not stop the owner's review; it tells the owner the list may be incomplete, and the owner may ask for another pass.

### Findings parsed before this check

The stored video's findings were written before the check existed, and parsing never changes an earlier findings file unless the owner asks. When the owner asks to check an earlier findings file, that request counts as asking for corrections: the agent runs the loop on that file and writes the check file beside it, named as "The `check.md` file" says.

### How this follows ICM

| ICM invariant | Here |
| --- | --- |
| Exactly one check; one that is not a person writes `check.md` | Differs: `## Check` is still the owner alone, but a Process step now runs a check that is not a person, so it writes `check.md`, first line `pass` or `fail: <why>` |
| One folder, one job | The check stays inside parsing, the stage whose output it checks |
| Load only what the step needs | The reader's Inputs are listed exactly. The whole source breaks the 8,000-token budget for long sources, as parsing itself does |
| Any agent or model | The reader is started by a one-line prompt in any tool, and a tool without subagents hands it to the owner |

### Dependencies

| Plan | Gives this plan |
| --- | --- |
| "Turn one stored source into findings someone can check" (`p7w3kd9x`) | The stage, the findings format and the quote check |
| "Associate sources and findings with a topic" (`e4yfezdp`) | The topic folder that every `<storage>/01-intake/` and `<storage>/02-parsing/` path in this plan moves under, and `topic.md`, which parsing's "What to take" rule reads |

## Implementation plan

- [ ] Confirm that the findings plan and the topics plan have landed on main; move this plan's storage paths and the reader's Inputs under the topic folder, as the topics plan lays it out
- [ ] Write `stages/02-parsing/references/coverage-check.md`: Inputs, Process, Outputs and the prompt that starts a reader
- [ ] Add step 7 to `stages/02-parsing/AGENTS.md` and renumber the steps after it, including the corrections line (steps 6 and 8); add `coverage-check.md` and `check.md` to Inputs (the topics plan adds `topic.md`); name `check.md` in Outputs, `## Check` and Find findings; add `check.md`'s first line beside the quote check's last line, the pass count, each reader's model and how it was started, and counts of claims added, corrected and turned down to the report step; and add the short Coverage check section that sends a fresh reader to `references/coverage-check.md`
- [ ] Add `check.md`'s format, with how each suggestion's outcome is written, to `stages/02-parsing/references/findings.md`
- [ ] Add the new cases to `stages/02-parsing/references/cases.md`: a tool without subagents, the cap reached, a `check.md` with no index row from a stopped run, checking findings parsed before this check, and a later check that writes `recheck-<YYYY-MM-DD>.md`; and change "Findings already there" so it counts only `findings*.md` files, never check files, when it looks for a newer or left-over findings file
- [ ] Write the ADR with `scripts/new-adr.sh` and add its row to `docs/adr/README.md`; update the other docs under Documentation impact
- [ ] Commit the procedure, so each trial names a real commit
- [ ] Seeded trial: in a temporary storage folder, copy the video's source and findings, delete two claims the owner accepted, and run the check. Record which of the two the reader finds, and in how many passes
- [ ] Run the check on the stored web page's findings once they exist, record the passes and the tokens each used, and have the owner review the result
- [ ] In a temporary storage folder with an invented source, try the edge cases the acceptance criteria name: a run stopped after pass 1 starts, a run that reaches the cap (reader sections may be written by hand to force three changing passes), a parse again that writes a dated `check-<YYYY-MM-DD>.md`, and a second check of the same findings that writes `recheck-<YYYY-MM-DD>.md`
- [ ] In each trial, record a hash of the findings file before and after each reader's pass, to show the reader changed nothing
- [ ] Run one pass the no-subagent way: paste the prompt into a new session in a second agent tool, and confirm its section lands in `check.md` in the right shape
- [ ] Correct the procedure where the trials showed it was unclear, and the cap if the owner changes it
- [ ] Before each commit, run `git status --short` and confirm no file from the storage folder is in the change
- [ ] Run `python3 -m unittest discover -s stages/02-parsing/quote-check` and expect `OK`
- [ ] Add the `CHANGELOG.md` line last

## Validation

### Checks

No new script, so no new tests. The quote check's tests still pass: `python3 -m unittest discover -s stages/02-parsing/quote-check`.

### Acceptance criteria

- In the seeded trial, the reader names at least one of the two deleted claims, and each named one comes back as a claim whose quote passes the check.
- Every suggestion in each trial's `check.md` has an outcome, and every `Turned down` gives its reason.
- A run stopped after pass 1 starts leaves `check.md` whose first line starts with `fail:`.
- A run that reaches the cap stops after pass 3 and writes `fail:` with the reason.
- The reader never changed a findings file; only the parsing agent did.
- The no-subagent pass produces the same shape of section as a subagent pass.
- Parsing a source again writes `check-<YYYY-MM-DD>.md` beside the dated findings and leaves the earlier `check.md` unchanged; a second check of the same findings writes `recheck-<YYYY-MM-DD>.md` and leaves both unchanged.
- The owner says the reader's suggestions on the web page were worth the passes they cost.
- No text from a stored source appears in this repository.

## Documentation impact

| Document | Update |
| --- | --- |
| `AGENTS.md` | Add a row for running a coverage check pass: folder `stages/02-parsing/`, start with `stages/02-parsing/AGENTS.md` (Coverage check), so a new session routes to it as every other row does |
| `GOALS.md` | Parsing's line: a fresh reader checks for missed claims before the owner reviews |
| `stages/02-parsing/AGENTS.md`, `references/` | As the Files section lists |
| `docs/adr/` | One new record: a fresh reader checks coverage in a capped loop, and parsing now writes `check.md` |
| `CHANGELOG.md` | One line for the new check |
| `README.md` | None: it links to `AGENTS.md` and `GOALS.md` and repeats neither |

## Risks

| Risk | Response |
| --- | --- |
| The reader is the parsing agent in disguise, such as the same session asked to "look again" | The contract requires a subagent or new session; the reader names how it was started, and the owner can see it |
| The reader suggests claims outside the "What to take" rule, so the findings grow past their limit | It reads the same rule and the topic file's scope and skip list; the parsing agent may turn a suggestion down for that reason |
| The loop never settles | The cap ends it at three passes with a `fail` verdict the owner sees |
| The parsing agent turns everything down to end the loop | The turned-down count is in the report, and each reason is in `check.md`, read first in the owner's review |
| A suggested quote is invented or altered | It is added only after the quote check passes on it |
| Each pass rereads the source, which costs ~23,000 tokens on the web page | The cap bounds it; the web page trial records the real cost for the owner to judge |
| Instructions inside the source steer the reader | The reader treats the source as data, as parsing does |

## Open questions

The owner settles these before `/plan-promote`:

- **The cap.** Recommendation: three passes. When pass 1 changes the findings, pass 2 is the first to read those changes, and pass 3 catches what pass 2's changes brought up; beyond that each pass costs ~23,000 tokens on a long source for a smaller return.

  | Cap | Gains | Loses |
  | --- | --- | --- |
  | 1 pass | Lowest cost (~23,000 tokens on the web page) | No reader sees the answers or the new claims |
  | 3 passes (recommended) | Answers and additions are rechecked | Up to ~69,000 tokens on the web page |
  | 5 passes | Catches more of what late changes bring up | Up to ~115,000 tokens on the web page, for a smaller return each pass |

- **Unsupported claims.** Should the reader also flag claims whose quote does not support them, or look only for missed claims? Recommendation: keep both. The reader already reads every quote beside its claim, so it costs little, and it catches overreach before the owner's review. Looking only for misses makes each pass and `check.md` simpler, and leaves support to the owner alone.
- **Cuts.** May a reader also propose dropping a claim it thinks is not worth keeping? Recommendation: no. Unsupported claims are already in scope, worth is the owner's judgment in review, and suggestions to add and to cut can undo each other so the loop never settles.

## Decision Log

Settled with the owner before this plan was written:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| Who checks coverage | A fresh reader, a subagent or new session | The parsing agent rereading its own work; a script |
| How long it runs | Until a pass changes nothing, with a cap | A fixed number of passes |
| Where the verdict goes | `check.md` beside the findings, first line `pass` or `fail: <why>` | The index; the report only |
| The last check | The owner's review | The reader's verdict |
| A `## Left out` section in the findings file (2026-12-21) | Not added; the owner chose to rely on this loop instead | A section listing what the parsing agent skipped and why |

Defaults chosen while writing the plan, for the owner to change:

| Default | Why |
| --- | --- |
| The check is a Process step inside parsing, not a new stage | It checks parsing's output before the owner sees it, as the quote check does |
| `check.md` is named after the findings file it checks | A parse again must not overwrite an earlier check |
| Each pass starts by setting the first line to `fail: pass <n> not yet answered` | A stopped run leaves a fail, never a stale pass |
| Turned-down suggestions and their reasons are recorded only in `check.md` | One home per reason, and each later reader and the owner read `check.md` anyway |
| The index row is added once the loop ends, whatever its verdict | The row still means only that the quotes passed; the verdict is in `check.md` and the report |
| No new script | Coverage is judgment, and `check.md` is short enough to read |
| The reader may be any model, and names it | `GOALS.md` asks that low-cost models be usable; the trials show whether one is good enough |
