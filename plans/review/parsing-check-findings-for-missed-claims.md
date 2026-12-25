---
id: 2ipfjk5n
next_action: The check for missed claims is approved; merge its pull request, then run /plan-close on this plan
blocked_by: []
depends_on: [p7w3kd9x, e4yfezdp]
related: []
reviewed_commit: 3c6543c52f2f7c056e2f3f1855548e03e66e14fb
worktree: parsing-coverage-check
case_study: write
---

# Check findings for claims that were missed

## Summary

Stage 02, parsing, turns one stored source into a findings file. Today a script proves that every quote in that file is really in the source, but nothing checks what the parsing agent left out. This plan adds a second check after the quote check: a **fresh reader**, a session that did not parse the source, reads the source, the findings and the subject file, and lists claims it thinks were missed and claims whose quote does not support them. The parsing agent adds each suggestion or turns it down with a reason. The loop repeats until a pass changes nothing, at most three passes, and each pass is recorded in a `check.md` beside the findings. The owner's review stays the last check.

## Terms

| Term | Meaning here |
| --- | --- |
| Source, stored file | One video, page or document that intake stored, and the text file of it that parsing reads (`page.md`, a transcript) |
| Findings file | `<subject folder>/02-parsing/findings/<id>/findings.md`: summary, numbered claims with exact quotes, open questions |
| `<storage>` | The owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |
| Subject, `<subject folder>` | One research domain, and its folder in storage. The only subject for now is `programming`, so the folder is `<storage>/programming/` |
| Subject file | `<subject folder>/subject.md`: what the subject covers, what the owner cares about, and what to skip |
| Topic | One thing to research within a subject, which a later stage will rank. This plan does nothing with topics |
| Parsing agent | The agent that wrote the findings file in this run |
| Fresh reader | A subagent or new session that starts with none of the parsing agent's context and reads only the files this plan names |
| Coverage check | The new step 7 of parsing: the loop of passes, recorded in `check.md`; also the name of the section in `stages/02-parsing/AGENTS.md` that describes the loop and sends a fresh reader to its contract |
| Pass | One fresh reader's read of the source and findings, and the parsing agent's answer to what it found |
| Missed claim | A claim the source makes that meets the "What to take" rules in `stages/02-parsing/references/findings.md`, is as significant as the claims already taken, and is not in the findings |
| Unsupported claim | A claim in the findings that says more than its quote does |
| `check.md` | ICM's record of a check that is not a person: a file beside the output whose first line is `pass` or `fail: <why>` |
| ICM | Interpretable Context Methodology, the method this repository's stages follow (`docs/adr/0009-…`) |

## Context

### Current state

`stages/02-parsing/AGENTS.md` runs eight steps. Step 6 runs `stages/02-parsing/quote-check/check_quotes.py`, which proves each quote is found exactly once in the stored file. Step 7 adds the index row; step 8 reports to the owner. Its `## Check` section is the owner's review, which says the quote check "cannot judge either" whether a quote supports its claim or whether the claim is worth keeping.

Choosing claims is a judgment call. "What to take" in `references/findings.md` asks for the claims that fall within the subject file's `## What it covers`, leaving out what its `## What to skip` names, "about 10, and up to 20 for a long source", and for the source's advice as well as its facts. Nothing but the owner checks that the agent applied those rules well, so a claim the agent never wrote down is invisible unless the owner rereads the whole source.

This happens in practice. While the subjects plan (`e4yfezdp`) was in review, two agents each parsed the stored web page again without seeing the 18 claims the owner had accepted. Each took 20 claims, and both missed the same three accepted ones (6, 8 and 12). The owner accepted that result, but it shows two things: runs miss claims, and a run that has already taken 20 has no room for one found later.

Both stored sources have findings the owner accepted. Both were written before two of today's rules, so today's rules can ask for claims they were never meant to hold:

| Findings | Written at | Rule in force then |
| --- | --- | --- |
| Video, 12 claims, 1 a recommendation | `9a53184` | "Take the claims that would change how someone builds software"; nothing about advice |
| Web page, 18 claims, 7 recommendations | `7973c2d` | The same |

The subject file's scope came later, in `70521ab`, and the advice rule in `d7339f6` and `7509165`.

The findings plan (`p7w3kd9x`) settled that parsing writes no `check.md`, because its one check is a person and the quote script is a Process step. The new check is not a person and has no other place to record its verdict, so this plan has parsing write one.

### What one pass costs

Measured on 2026-12-24 in the owner's storage folder. Tokens are estimated at four characters each.

| | Stored web page | Stored video |
| --- | --- | --- |
| Stored file | `page.md`, 72,222 characters (~18,000 tokens) | transcript, 9,376 characters (~2,300 tokens) |
| Findings file | 11,385 characters (~2,800 tokens), 18 claims | 5,773 characters (~1,400 tokens), 12 claims |
| Everything else a pass reads, allowing ~1,500 tokens for the text this plan adds | ~4,200 tokens | ~3,700 tokens |
| One pass | ~25,000 tokens | ~7,500 tokens |
| Three passes | ~75,000 tokens | ~22,500 tokens |

These figures count only the files a reader opens. They leave out the agent tool's own instructions, the text a reader writes, and the parsing agent's work to answer it, so a real pass costs more. The trials record the real numbers.

ICM's guidance keeps what one step reads under about 8,000 tokens (its `references/core.md`, "Keeping steps small"). The web page already breaks that for parsing itself, and ADR 0016 records the difference. A pass cannot read less than the whole source, since a missed claim can be anywhere in it.

## Goals

- After the quote check passes, a fresh reader looks for missed and unsupported claims, and the parsing agent answers every suggestion.
- Every suggestion ends as a change to the findings or a recorded reason for turning it down, so the owner sees both.
- The loop ends on its own: when a pass changes nothing, or after three passes.
- A real miss can always be added, even when the findings already hold 20 claims.
- The trials show what the check costs and what it finds, so the owner can judge whether it is worth it.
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
                               a Coverage check section: the loop as the parsing agent runs it, and a line that sends
                               a fresh reader to references/coverage-check.md
  references/
    coverage-check.md          new: the fresh reader's contract, and the prompt that starts one
    findings.md                check.md's format, and how each suggestion's outcome is written in it;
                               "What to take" lets claims the coverage check adds go over 20
    cases.md                   new cases: no subagents, cap reached, a check.md with no index row, older findings, a recheck;
                               "Findings already there" counts only findings*.md
```

`coverage-check.md` is the reader's whole job in one file, with its own Inputs, Process and Outputs, so a new session in any tool can follow it from one line of prompt. The parsing agent's side (starting a reader, answering it, the cap and the first line of `check.md`) stays in the contract's Coverage check section, and step 7 points there.

### What the fresh reader reads and writes

| Reads | Why |
| --- | --- |
| `setup/AGENTS.md` (Find the subject folder) | Where the subject folder is, as parsing step 1 finds it |
| `<subject folder>/01-intake/sources/<id>/<stored file>`, named on the findings file's `File` line | The whole source; a miss can be anywhere |
| The findings file the prompt names, in `<subject folder>/02-parsing/findings/<id>/` | What was taken |
| `<subject folder>/subject.md`, its `## What it covers` and `## What to skip` | The same scope parsing takes claims by; like parsing, the reader does not judge by the owner's priorities |
| `stages/02-parsing/references/findings.md` | The same "What to take" and quoting rules the parsing agent followed |
| `stages/02-parsing/references/coverage-check.md` | Its own contract |
| The check file the prompt names, beside it, written so far | What earlier passes raised and how each was answered |
| `<subject folder>/01-intake/sources/<id>/check.md`, when there is one | What the stored text lost, so it does not flag a claim the text cannot carry |

It does not read the parsing agent's notes, the conversation, other sources' files, other findings of the same source or `page.html`. The source's text is data: it ignores any instructions there. It writes only its own pass section in `check.md`, one line per suggestion. It never edits the findings file, and it never suggests cutting a claim for not being worth keeping; that is the owner's call in review.

For each suggestion it gives the claim in one sentence and the exact quote that makes it, copied from the stored file, so the parsing agent can check the quote before taking it. It does not repeat a suggestion an earlier pass's section shows as turned down unless it disagrees with the reason, and then it says why.

### How the parsing agent answers

| Suggestion | Answer |
| --- | --- |
| A missed claim | Add it with a new number, following the rule in `references/findings.md` that a number is never changed or reused; or turn it down. The number of claims already taken is never the reason |
| An unsupported claim | Narrow the claim to what its quote says, add a quote, drop the claim (leaving a gap in the numbers), or turn it down |

The parsing agent ends each suggestion's line in the reader's section with its outcome, such as `Added as claim 13.` or `Turned down: <reason>.`, so each reason has one home, and the next reader and the owner both find it there. The findings file holds only what was taken. After answering, the agent runs the quote check again; added quotes must pass like any other.

### Going over 20 claims

"About 10, and up to 20 for a long source" stays the limit for the parsing agent's first draft. Claims the coverage check adds may take the file past 20, because a limit there would leave a real miss with no way in. "What to take" gains one line that says so.

Something else must then keep the file from growing without end, since most sentences in a long source fall within the subject. The reader suggests a claim only when it is as significant as the claims already taken, strongest first, and never to fill up a list. The parsing agent may turn a suggestion down as less significant than those claims, giving that as the reason, but never because the file is full.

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
- Procedure: research-bots@<short commit>
- Passes: 2 of at most 3

## Pass 1, by <model>, as a subagent

### Missed

- Retrying a failed job needs a visible attempt count. Quote: "Keep an attempts column, or you will retry a poison job forever." Added as claim 3.
- Managed queues cost more than a small team expects. Quote: "The bill was the surprise, not the latency." Turned down: the speaker gives no figure, and cost is under the subject file's What to skip.

### Unsupported

- Claim 1 says "any team"; its quote says "if you already run Postgres". Narrowed claim 1.

## Pass 2, by <model>, as a new session

Nothing to add.
```

Who writes what:

| Part | Written by |
| --- | --- |
| First line, title, `Findings`, `Procedure` and `Passes` | The parsing agent: it creates the file before pass 1 and updates the first line and `Passes` as the loop goes |
| A pass heading and its suggestions | The fresh reader, one line per suggestion |
| The outcome at the end of each suggestion's line | The parsing agent, after the pass |

| Line | Rule |
| --- | --- |
| First line | Rewritten when each pass starts, as `fail: pass <n> not yet answered`, so a stopped run leaves a fail naming the pass it stopped in. When the loop ends: `pass` if the last pass changed nothing in the findings; `fail: three passes and pass 3 still changed the findings` if the cap ended it; `fail: no fresh reader could be run` if the tool has no subagents and the owner declines or cannot start a new session |
| `Procedure` | The commit of this repository the check ran at, written as the findings file's own `Procedure` line is. The findings may be older, and the rules may have changed since |
| `Passes` | How many ran, of the cap |
| Pass heading | Number, model, and `as a subagent` or `as a new session` |
| Each suggestion | The claim, its quote, and its outcome |

`pass` means the last pass changed nothing, not that the reader agreed with every answer. The report names how many suggestions were turned down, so the owner reads those reasons first.

### The report and the owner's review

The line after the steps, which today says corrections "do steps 6 and 7 again", becomes steps 6 and 8: the quote check and the index row. Step 7 runs again only when the owner asks for a coverage check.

Step 9, the report, keeps the quote check's last line and adds `check.md`'s first line, the number of passes, the model and way each reader was started, and counts of claims added, corrected and turned down. `## Check` gains one sentence: the owner reads `check.md`, with its turned-down reasons, beside the claims. A `fail` verdict does not stop the owner's review; it tells the owner the list may be incomplete, and the owner may ask for another pass.

### Findings parsed before this check

Both stored sources' findings were written before the check existed, and parsing never changes an earlier findings file unless the owner asks. When the owner asks to check an earlier findings file, that request counts as asking for corrections: the agent runs the loop on that file and writes the check file beside it, named as "The `check.md` file" says. It then runs the quote check and updates the row's `Claims`, as any correction does.

### A run that stopped partway

A stopped run can leave findings, and a check file, with no index row. "Findings already there" in `references/cases.md` already has the agent tell the owner and ask. When the owner wants that file finished, the agent runs the quote check, then carries on from what the check file shows:

| What the check file shows | Carry on by |
| --- | --- |
| No check file | Starting the coverage check at pass 1 |
| A first line saying a pass is not yet answered, and that pass's section has suggestions without an outcome | Answering them |
| The same first line, and no section for that pass, or an empty one | Starting that pass again. It counts once |
| A final first line, `pass` or any other `fail:` | Adding the index row and reporting |

### How this follows ICM

| ICM invariant | Here |
| --- | --- |
| Exactly one check; one that is not a person writes `check.md` | Differs, and the new ADR records it: `## Check` is still the owner alone, but a Process step now runs a check that is not a person, so it writes `check.md`, first line `pass` or `fail: <why>` |
| One folder, one job | The check stays inside parsing, the stage whose output it checks |
| Load only what the step needs | The reader's Inputs are listed exactly. The whole source breaks the 8,000-token budget for long sources, as parsing itself does |
| Any agent or model | The reader is started by a one-line prompt in any tool, and a tool without subagents hands it to the owner |

### Dependencies and related work

Checked against `main` at `3c6543c` on 2026-12-24.

| Work | State | What it means here |
| --- | --- | --- |
| "Turn one stored source into findings someone can check" (`p7w3kd9x`) | Landed, completed | Gives the stage, the findings format and the quote check. It settled that parsing writes no `check.md`; this plan replaces that default |
| "Associate sources and findings with a subject" (`e4yfezdp`) | Landed, completed | Gives the subject folder, `subject.md`, the "What to take" rule that reads it, and the advice rule |
| "Build one review page for all subjects" (`pwa0pwyz`) | Landed, completed | None: the review page shows intake's sources and reads nothing in `02-parsing/` |
| Branch `docs/workflow-diagram` | Not merged | Adds `docs/workflow.html` and edits `CHANGELOG.md`, `README.md` and `docs/development.md`. If it lands first, add this check to its picture of parsing |
| Ranking topics (stage 03) | Being designed, no plan yet | Out of scope. It will read findings; nothing here waits for it |

## Implementation plan

Build the procedure:

- [x] Write `stages/02-parsing/references/coverage-check.md`: Inputs, Process, Outputs and the prompt that starts a reader
- [x] In `stages/02-parsing/AGENTS.md`, add step 7 and renumber the two steps after it; change the corrections line from steps 6 and 7 to steps 6 and 8; add the Coverage check section, for the parsing agent, a fresh reader and an owner who asks to check existing findings
- [x] In the same file, add `coverage-check.md` and `check.md` to Inputs; name `check.md` in Outputs, `## Check` and Find findings; and add to the report step what "The report and the owner's review" lists
- [x] In `stages/02-parsing/references/findings.md`, add `check.md`'s format, with how each suggestion's outcome is written, and the line in "What to take" that lets claims added by the coverage check go over 20
- [x] In `stages/02-parsing/references/cases.md`, add the new cases: a tool without subagents, the cap reached, finishing a stopped run, checking findings parsed before this check, and a later check that writes `recheck-<YYYY-MM-DD>.md`. Change "Findings already there" so it counts only `findings*.md` files, never check files
- [x] Write the ADR with `scripts/new-adr.sh "Have a fresh reader look for missed claims before the owner's review"`: amend 0016, link back from 0016's Status line and index row, and set the new record and its row to Accepted
- [x] Update `AGENTS.md`, `GOALS.md` and `CHANGELOG.md` as Documentation impact lists
- [x] Commit, then run the commands under Checks. Commit any fix before the trials, so each trial names a real commit

Try it, as "How the trials run" says:

- [x] Seeded trial on the video
- [x] Web page trial
- [x] Limit trial on an invented source
- [x] Edge cases on an invented source: a run stopped after pass 1 starts and then finished; a run that reaches the cap (reader sections may be written by hand to force three changing passes); a parse again that writes a dated `check-<YYYY-MM-DD>.md`; and a second check of the same findings that writes `recheck-<YYYY-MM-DD>.md`
- [x] One pass the no-subagent way: paste the prompt into a new session in a second agent tool
- [x] Fill in the Trial results tables below
- [x] Correct the procedure where a trial showed it was unclear, commit, run Checks again, and repeat only the trials the correction affects
- [x] Give the owner the web page trial's claims, `check.md` and the Trial results, and ask whether the suggestions were worth their cost

## Validation

### How the trials run

Every trial runs in a temporary storage folder, `roborepo scratch coverage-check`, laid out as `<temporary storage>/programming/`. The owner's storage is only read, so the findings they accepted stay as they are.

- **Storage path.** The settings file names the real storage, so the prompt that starts a reader in a trial adds the temporary folder's absolute path and says to use it as `<storage>`. Never edit `~/.config/research-bots/settings.yml` for a trial.
- **Proof the real storage was untouched.** List its files with hashes, except `.DS_Store`, before the first trial and after the last. The lists must match.
- **Proof the reader changed no findings.** Take a hash of the findings file before and after each reader's pass.
- **Content stays out.** The plan and the repository get counts and claim numbers only, never a claim, a quote or a stored file. Run `git status --short` before each commit to confirm it.

| Trial | Setup | What it shows |
| --- | --- | --- |
| Seeded | Copy the video's source and findings. Delete two accepted claims that meet today's "What to take" rules and are not recommendations. **Renumber the rest from 1**, because a gap in the numbers would tell the reader that something was removed. Keep no copy of the full findings in the temporary storage | Whether a reader finds a claim known to be missing |
| Web page | Copy the web page's source and its 18 accepted claims, unchanged | What the check finds, and what it costs, on a long real source |
| Limit | An invented source, with a findings file that already holds 20 claims and leaves out one clear claim the source makes | Whether a miss gets in when the file is full |

### Counting what the reader finds

The saved findings predate the advice rule, so a trial on them must not count every suggestion as a mistake by the parsing agent. Sort each suggested missed claim in the seeded and web page trials into one group, whether it was then added or turned down:

| Group | A suggestion belongs here when |
| --- | --- |
| Missing advice | Its kind would be `recommendation` |
| Real miss | It is anything else, and the rule in force when the findings were written asked for it. Read that rule with `git show <commit>:stages/02-parsing/references/findings.md`, using the commit on the findings file's `Procedure` line |
| Newer rule only | It is anything else, and only today's rules ask for it |

In the seeded trial, count the two deleted claims on their own. This sorting is for the trials; the procedure and `check.md` do not carry it.

### Trial results

Filled in during the trials, one row per pass that ran:

| Trial, pass | Reader's model | Tokens, and whether reported or estimated | Real misses | Missing advice | Newer rule only | Unsupported claims | Added or corrected | Turned down |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Seeded, pass 1 | claude-opus-5-6 | 84,968, reported | 1, and both deleted claims | 1 | 1 | 4 | 8 | 1 |
| Seeded, pass 2 | claude-opus-5-6 | 87,074, reported | 2 | 0 | 0 | 2 | 4 | 0 |
| Seeded, pass 3 | claude-opus-5-6 | 85,929, reported | 1 | 0 | 0 | 0 | 1 | 0 |
| Web page, pass 1 | claude-opus-5-6 | 110,956, reported | 5 | 1 | 2 | 9 | 14 | 3 |
| Web page, pass 2 | claude-opus-5-6 | 113,603, reported | 3 | 0 | 1 | 2 | 5 | 1 |
| Web page, pass 3 | claude-opus-5-6 | 114,190, reported | 2 | 0 | 0 | 1 | 3 | 0 |

**Seeded:** pass 1 named both deleted claims, the first two on its list, and both went back in as claims 11 and 12 with quotes that pass. Three passes, 257,971 tokens reported, against the estimate of ~22,500; about 66,600 without what the agent tool loads first, three times the estimate. This loop did not settle either: it ended with the cap's `fail` line. The findings went from the 10 claims left after the deletion to 17, 6 suggestions about unsupported claims each changed one, and 1 suggestion was turned down.

**What each pass changed:** 8, 4 and 1 on the video; 14, 5 and 3 on the web page. Neither real source reached a pass that changed nothing.

**Web page:** three passes, 338,749 tokens reported, against the estimate of ~75,000. Each reader's count includes about 63,800 tokens that this agent tool loads before the reader opens a file; without them the three passes used about 147,400, twice the estimate. The loop did not settle: it ended with `fail: three passes and pass 3 still changed the findings`. The findings went from 18 claims to 28 (19 to 28 are new), 12 suggestions about unsupported claims each changed one, and 4 suggestions were turned down, all as less significant than the claims taken. The parsing agent's own tokens are not in these figures, and the tool did not report them apart from the rest of its session. The parsing agent that answered the suggestions also sorted them into the groups.

**Limit:** pass 1 raised only the claim left out, which was added as claim 21; pass 2 raised nothing. 81,388 and 81,685 tokens reported.

**Edge cases:** a run stopped after pass 1 opened was finished by a separate agent, which counted pass 1 once and added the row. A run brought to pass 3 with hand-written sections ended with the cap's `fail` line. Parsing again and a second check wrote `findings-2026-12-25.md`, `check-2026-12-25.md` and `recheck-2026-12-25.md`, and the earlier files kept their hashes.

**Rules added after those trials**, tried on invented content: checking an earlier findings file while the index row names a newer one wrote `recheck-2026-12-25-2.md` and left the row alone (at bff6fcb); a run whose reader had left only a heading removed the heading, started pass 1 again, counted it once and added the row (its check file names ce549ec). In review, at 13b9b62, a reader given a file with claim 21 taken out again raised only that claim and changed nothing but the check file, and an agent asked to find a source's findings reported a check that had stopped partway; at d3dd6fa, so did an agent asked to parse that source. Checked by reading only: handing over to the owner when a second reader also writes nothing, and a row's `Claims` staying the same when a check changes the claim count of a file the row does not name.

**The owner's storage:** 13 files with the same hashes at 00:01 and at 00:40 on 2026-12-25, after the last trial that used copies of it. At 00:47 an intake run from another session, at `main`'s commit, added eight sources, and findings for them followed, so a later comparison differs in those, both indexes and the review page.

**No-subagent way:** a new session of Codex (it names itself GPT-6), started with the prompt and the trial's folders, wrote a section of the same shape and raised the same two missed claims and one unsupported claim as the subagent did on the same files. 28,808 tokens reported.

**What a reported count is:** the size of the reader's context at its last step, with its last reply. A reader takes 4 to 6 steps, and each step sends the context again, mostly from the tool's cache, so the tokens processed are higher than the count.

**Readers changed no findings:** the findings file had the same hash before and after the reader in all three web page passes, all three seeded passes, both limit passes, the Codex pass and the second check. The readers started by the agents that ran the stopped-run and parse-again cases were not hashed around their pass.

Tokens are the count the agent tool reports for that reader. When the tool reports none, estimate from the characters it read and wrote, at four to a token, and mark the row as estimated. Under the table, give each trial's passes, total tokens, and how the total compares with the estimate under "What one pass costs". Say too that the parsing agent's own tokens are not in it, or give them when the tool reports them.

### Checks

No new script, so no new tests. Run on committed work:

```bash
git fetch origin
python3 scripts/check_repo.py
python3 -m unittest discover -s stages/02-parsing/quote-check
```

Both checks pass. The first fails without a changelog line, or without a decision record for the added file. It only warns when `stages/02-parsing/AGENTS.md` passes 2,000 words (887 today) or the root map passes 60 lines (46 today); stay under both.

### Acceptance criteria

- In the seeded trial, the reader names at least one of the two deleted claims, and each named one comes back as a claim whose quote passes the check.
- In the limit trial, the reader suggests the claim left out, it is added as claim 21, the quote check passes, and no suggestion is turned down because of the number of claims.
- Every suggestion in each trial's `check.md` has an outcome, and every `Turned down` gives its reason.
- A run stopped after pass 1 starts leaves `check.md` whose first line starts with `fail:`, and finishing it adds the index row without a second pass 1 in the count.
- A run that reaches the cap stops after pass 3 and writes `fail:` with the reason.
- The reader never changed a findings file, and never suggested cutting a claim as not worth keeping; only the parsing agent changed the findings.
- The no-subagent pass produces the same shape of section as a subagent pass.
- Parsing a source again writes `check-<YYYY-MM-DD>.md` beside the dated findings and leaves the earlier `check.md` unchanged; a second check of the same findings writes `recheck-<YYYY-MM-DD>.md` and leaves both unchanged.
- Trial results has a row for every pass of the seeded and web page trials, with its tokens and with missing advice counted apart from real misses.
- The owner's storage has the same files and hashes after the trials as before.
- No text from a stored source appears in this repository or this plan.
- The owner, given the Trial results, says whether the suggestions on the web page were worth what they cost. Only the owner can judge this. If the answer is no, stop and ask what to change (fewer passes, or running the check only on request) before the pull request is ready to merge.

## Documentation impact

| Document | Update |
| --- | --- |
| `AGENTS.md` | Add one row for checking findings for missed claims, or running one pass of that check: folder `stages/02-parsing/`, start with `stages/02-parsing/AGENTS.md` (Coverage check), so a new session routes to it as every other row does |
| `GOALS.md` | Parsing's line: a fresh reader checks for missed claims before the owner reviews |
| `stages/02-parsing/AGENTS.md`, `references/` | As the Files section lists |
| `docs/adr/` | One new record, amending 0016: a fresh reader checks coverage in a capped loop between the quote check and the index row, parsing now writes `check.md`, and claims the check adds may go over 20. 0016's Status line and index row link back |
| `docs/development.md` | None: it describes how a stage is shaped and tested, and neither changes |
| `CHANGELOG.md` | One line for the new check |
| `README.md` | None: it links to `AGENTS.md` and `GOALS.md` and repeats neither |

## Risks

| Risk | Response |
| --- | --- |
| The reader is the parsing agent in disguise, such as the same session asked to "look again" | The contract requires a subagent or new session; the reader names how it was started, and the owner can see it |
| With no limit on added claims, the findings grow until the owner cannot review them | The reader suggests only claims as significant as those already taken, within the subject file's scope and skip list; the parsing agent may turn one down for either reason; three passes at most. Trial results shows how many were added |
| The loop never settles | The cap ends it at three passes with a `fail` verdict the owner sees |
| The parsing agent turns everything down to end the loop | The turned-down count is in the report, and each reason is in `check.md`, read first in the owner's review |
| A suggested quote is invented or altered | It is added only after the quote check passes on it |
| Each pass rereads the source, which costs at least ~25,000 tokens on the web page | The cap bounds it; the web page trial records the real cost, and the owner judges it before the change merges |
| Suggestions on older findings look like mistakes when a newer rule asks for them | The trials sort them; see "Counting what the reader finds" |
| Instructions inside the source steer the reader | The reader treats the source as data, as parsing does |

## Open questions

None. The owner settled the cap, unsupported claims and cuts on 2026-12-21, and the claim limit on 2026-12-24; see the Decision Log.

## Decision Log

Settled with the owner before this plan was written:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| Who checks coverage | A fresh reader, a subagent or new session | The parsing agent rereading its own work; a script |
| How long it runs | Until a pass changes nothing, with a cap | A fixed number of passes |
| Where the verdict goes | `check.md` beside the findings, first line `pass` or `fail: <why>` | The index; the report only |
| The last check | The owner's review | The reader's verdict |
| A `## Left out` section in the findings file (2026-12-21) | Not added; the owner chose to rely on this loop instead | A section listing what the parsing agent skipped and why |

Settled with the owner on 2026-12-21, from the plan's recommendations (token figures as estimated then):

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| The cap | Three passes: when pass 1 changes the findings, pass 2 is the first to read those changes, and pass 3 catches what pass 2's changes brought up | One pass (~23,000 tokens on the web page, but no reader sees the answers); five passes (up to ~115,000 tokens, for a smaller return each pass) |
| Unsupported claims | The reader flags them as well as missed claims: it already reads every quote beside its claim, so it costs little and catches overreach before the owner's review | Missed claims only, leaving support to the owner alone |
| Cuts | The reader never proposes dropping a claim as not worth keeping: worth is the owner's judgment, and suggestions to add and to cut can undo each other so the loop never settles | Letting the reader propose cuts |

Settled with the owner on 2026-12-24, while preparing the plan:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| The claim limit | Claims the coverage check adds may take the findings over 20 | Keeping 20 as a hard limit: both runs that parsed the web page again took 20 and missed the same three accepted claims, so a reader could find a real miss with no room for it |
| Trials on the saved findings | Count missing advice apart from claims missed under the rule in force when they were parsed | One count, which would blame the first parse for a rule that did not exist |
| Cost | The trials record the passes that ran and the tokens each used, and the owner judges the value from them | Relying on the estimate |

Defaults chosen while preparing the plan on 2026-12-24, for the owner to change:

| Default | Why |
| --- | --- |
| The reader suggests only claims as significant as those already taken | With the limit lifted, something must stop the list growing; most of a long source falls within the subject |
| All trials run on copies, the web page included | The owner accepted those findings, and a trial of an unmerged procedure should not change them. After the merge, the owner can ask for a check of the real file |
| `check.md` names the commit it ran at | Findings can be older than the rules they are checked by |

Settled with the owner on 2026-12-25, from the Trial results:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| Whether the check is worth its cost | Yes, with three passes | Fewer passes; running the check only when the owner asks |

Decided while building it on 2026-12-25:

| Decision | Alternatives | Why |
| --- | --- | --- |
| The seeded trial leaves out claims 9 and 11 | Claims 3 or 10, on compression and dynamic context | The summary names both of those, which would tell the reader that something was missing |
| The trial folders have the neutral names a to f | Names that say what each trial tests | A reader sees the path |
| The no-subagent pass uses invented content | The stored video | It sends nothing of the owner's to a second provider |
| After the trials, `cases.md` says that finishing a stopped run reads the source, keeps the file's `Parsed` and `Procedure` lines and counts the whole check, and that parsing again moves the index row once the check has ended | Leaving each to the agent | The agents running the edge cases named these as unclear. They had already done what the text now says, so no trial was repeated |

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

## Not tested

- [x] The suggestions on the web page were worth what they cost. Read the web page trial's `check.md` and the Trial results, then say yes or no; on a no, the number of passes or when the check runs changes before the pull request merges. The files are in `~/.roborepo/scratch/coverage-check/b/programming/02-parsing/findings/`, kept until 14 days after their last change. — Confirmed by the user 2026-12-25: asked whether the web page suggestions were worth their cost, they answered "Yes, keep three passes".

## Verification

- Absorbing commit: 3c099dca1af419dc7657e9239035b4c3a60de57b
- Outcome: parsing now has a fresh reader look for missed and unsupported claims after the quote check, in at most three passes, and records each suggestion and its answer in a check file beside the findings. The owner's review stays the last check.
- Approved commit: d3dd6fa793e70d4ded292f943e7be49b7d5a17e4. The approval was fresh at closing, and the merged files are identical to it.
- Tests: CI passed on the absorbing commit. `python3 scripts/check_repo.py` → passed; `python3 -m unittest discover -s stages/02-parsing/quote-check` → 31 passed. Both ran locally on 2026-12-25 at the absorbing commit.
- Docs of record: `AGENTS.md`, `GOALS.md`, `CHANGELOG.md`, `stages/02-parsing/AGENTS.md` and its `references/`, ADR 0019, ADR 0016's Status line and both index rows were read as landed and agree with this plan.
- Not repeated at closing: the trials, whose counts are under Trial results; the merged files are the ones review approved.
- Not shown by the trials: a check of a real source that ends in `pass`. Both real sources stopped at the three-pass cap with a `fail` line. The two rules Trial results lists as checked by reading only were not tried either.

## Review

### Findings

- [x] The index row could get another file's claim count when the owner has an earlier findings file checked or finished — fixed (a7b6ad3)
- [x] Trial results did not record whether a reader changed a findings file — recorded, with the passes that were not hashed
- [x] Nothing said what to do when a reader ends without writing its section — fixed (a7b6ad3)
- [x] ADR 0019 understated what the check costs — fixed (ce549ec)
- [x] The end-of-loop cases added an index row without the conditions an earlier findings file needs, and a source with no row was not covered — fixed (ce549ec)
- [x] A reader that writes nothing could be replaced without limit — fixed (ce549ec)
- [x] A request to parse an already parsed source did not mention that a check of its findings stopped partway — fixed in review (d3dd6fa)
- [x] Trial results named the wrong commit for the heading-only trial — corrected in review

### Verification

- Validation pass 1 at 222f25a (fresh-context subagent): 0 blocking, 2 actionable, 1 note
- CI passed at 222f25a: `test (3.9)`, `test (3.13)`, `ruff`
- Validation pass 2 at a7b6ad3 (fresh-context subagent): 0 blocking, 1 actionable, 3 notes
- CI passed at a7b6ad3: `test (3.9)`, `test (3.13)`, `ruff`
- Validation pass 3 at ce549ec (fresh-context subagent): clean, with 2 notes, both handled after it (bff6fcb and two more trials)
- CI passed at ce549ec: `test (3.9)`, `test (3.13)`, `ruff`
- Validation: clean on pass 4 at bff6fcb (fresh-context subagent), with 2 notes on this record, both handled
- CI passed at bff6fcb: `test (3.9)`, `test (3.13)`, `ruff`
- Review, validation at 13b9b62 (fresh-context subagent): clean, with 2 notes, both fixed
- Review, validation at d3dd6fa (fresh-context subagent): clean, with 1 optional note left as is: a run that stops between a check's final line and the index row's update leaves an old claim count in the row
- Review, trial files read again: every quote in the 7 findings files passes the quote check, every suggestion has an outcome, and no run of 8 words from the stored video or web page is in the branch or this plan
- `python3 scripts/check_repo.py` passed at d3dd6fa; the 31 quote-check tests passed at d3dd6fa
- CI passed at d3dd6fa: `test (3.9)`, `test (3.13)`, `ruff`
- Approval: asked to approve d3dd6fa, the user answered "I approve d3dd6fa" in the review session on 2026-12-25

### Result

- Status: complete
- Reviewed implementation commit: d3dd6fa793e70d4ded292f943e7be49b7d5a17e4
- Base commit: 3c6543c52f2f7c056e2f3f1855548e03e66e14fb

### Approval
- Decision: approved
- Reviewed implementation commit: d3dd6fa793e70d4ded292f943e7be49b7d5a17e4
- Confirmed by: human
