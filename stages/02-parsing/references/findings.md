# Findings files

What parsing writes for each source: one findings file, a check file beside it, and a row in the index of all findings.

## The findings file

`<subject folder>/02-parsing/findings/<source id>/findings.md`, or `findings-<YYYY-MM-DD>.md` beside it when the source is parsed again. This example is invented:

```markdown
# Findings: Queues for small teams

- Source: yt-INVENTEDvid
- File: transcript_INVENTEDvid.txt
- Speakers: Ana Example (works at QueueCo); the channel's host, not named
- Stake: Ana's employer sells the hosted queue she recommends
- Parsed: 2026-12-18, by <model name>
- Procedure: research-bots@<short commit>

## Summary

The guest argues that a small team already running Postgres can delay adding a message broker, and names the point where a hosted queue starts to cost money.

## Claims

### 1. If you already run Postgres, keep jobs in a table and lock rows with SKIP LOCKED; that will carry you a long way.

- Quote: "If you already run Postgres, put the jobs in a table and lock the rows with SKIP LOCKED, and that will carry you a long way."
- Kind: recommendation
- Basis: asserted; Ana
- Status: unverified

### 2. On QueueCo's free plan, set the daily cap to 10,000 jobs, because past that you pay.

- Quote: "Go into settings and put the daily cap at ten thousand jobs, because past that the free plan starts charging you."
- Kind: recommendation
- Basis: asserted; Ana, who works on it
- Goes stale with: QueueCo's price list
- Status: unverified

## Open questions

- At how many jobs does a Postgres jobs table stop being enough? The video gives no measurement.
```

| Field | Rule |
| --- | --- |
| Title | `# Findings: <the source's title>`, as in its `source.md` |
| `Source`, `File` | The source id, and the name of the stored file that was read, alone: for a web page `page.md`, without the backup note on the record's `File` line. The quote check refuses a file whose `Source` is not the stored file's folder or whose `File` is not its name |
| `Speakers` | Who makes the claims, each with their role when the source gives it; or `not named`, with what is known, such as `not named; the channel's host` |
| `Stake` | What the speakers sell, make or are sponsored by that the source talks about; or `none stated` |
| `Parsed` | The date, and the model that did it |
| `Procedure` | The line `python3 -I _tools/records/procedure_line.py 02-parsing` prints |
| Claim heading | `### <number>. <claim>`: one claim in one sentence, in our words. Number from 1. Once the file is written, a number is never changed or reused, so a dropped claim leaves a gap |
| `Quote` | One or more lines, each a full sentence or two from the stored file, at most about 50 words, on one line between straight quote marks. Copy it exactly, with any Markdown marks inside it. No added words and no `...`: use two quotes instead |
| `Section` | Only when the source has headings: the heading the quote sits under, on the line after that quote, without its `#` marks |
| `Kind` | `fact` (could be checked), `opinion`, `prediction` or `recommendation` |
| `Basis` | One line: `measured`, `first-hand`, `repeated` or `asserted`, then `; ` and the detail, as "How the speaker knows" below says. Only `asserted` can go without a detail. Name evidence that the stored text lost too, such as `measured; Table 2, missing from the stored text` |
| `Goes stale with` | Only on a claim that can go out of date: the model, version, price or default it depends on |
| `Status` | Always `unverified`; parsing checks nothing |

Findings written before `Basis` have `Evidence offered` in its place, in free words, and no `Speakers`, `Stake` or `Goes stale with`. "When a quote fails" in `references/cases.md` says how to correct one.

Under `## Claims`, every line is blank, a claim heading or one of these fields, each on one line. The quote check refuses anything else, so that a misspelled heading or field cannot hide a quote from it, and refuses a claim number used twice, or a file without `Speakers`, `Stake` or a `Basis` on each claim.

### What to take

- Take the claims that fall within the subject file's `## What it covers`, leaving out what its `## What to skip` names and what fails the test below: at most 20, however long the source is. When more pass, keep the ones that matter most. Never take a weaker claim to reach a number.
- Claims the coverage check adds may take the file past 20. That limit is for the first draft only.
- State advice as advice, with the kind `recommendation`, instead of keeping only the fact or reason behind it. A description of how the source's own tool or method works is not advice unless the source recommends doing it.
- A claim says no more than its quote does. Keep the source's own limits and hedges, such as "for small teams".
- A transcript does not mark who is speaking. When the words do not make it clear, write "a speaker", never a guessed name.
- Skip greetings, sponsor segments and calls to subscribe.
- The summary is two or three sentences on what the source argues, in our words.
- Keep open questions to about 5, each one something the source raises or leaves unanswered. Write `None.` when there are none.

#### Could someone put it in place?

Take a claim only when it is an initiative: a specific technique, tool, setting or protocol that someone who does the work the subject covers could set up, run, change or stop. Both of these must hold:

1. You can finish "Someone would put this in place by …" with a concrete first step, using only what the claim and its quotes say.
2. It tells them more than they would do anyway. Common knowledge fails, however true it is.

Write the claim as that step. When the source advises it, say what to do: "Set the daily cap to 10,000 jobs". Offering a named technique, as in "you can make the check a script", counts as advice; saying that a tool is good does not. When the source only shows a practice someone already follows in their own work, in enough detail to copy, say who does it: "Ana's team caps retries at five", with the kind `fact`. When its quotes support neither, leave it out, even if a step could be guessed from it. A plan to try something is not a practice, and neither is a habit mentioned beside a result.

Leave the claim out when it is only:

- general advice: it names a goal or a quality, such as "keep it simple" or "be specific", and no method for reaching it;
- an observation, a result or a benchmark, such as how a model or tool behaves, what something cost, or which model or setting did better;
- what people think, do or expect: "many people", "most teams", "teams now", or a prediction;
- a story about one case, unless it gives steps that someone else could repeat;
- a description of what a tool is or does, or of how a tool, study or benchmark was made, unless the source advises doing the same;
- a step with its key detail missing: which setting, which tool, or what to do with it.

An observation, limit or measurement that supports an initiative belongs in that initiative's claim, with its own quote, and in `Basis`. It is not a claim by itself. If the source says a missing detail elsewhere, add it to the claim with its quote. Never stretch a claim to make it pass, and do not write the ending in the findings file.

Many sources hold only a few initiatives, and some hold none. The summary says what else the source argues.

These examples are invented:

| Claim | First step | Result |
| --- | --- | --- |
| Keep an attempts column on each job and move a job to a failed table after five tries; in the speaker's logs, half the failed jobs had been retried more than ten times | Add the column and the check in the worker | Take: a method with its details, and the measurement that supports it |
| Set QueueCo's daily cap to 10,000 jobs, because past that you pay | Change the cap in the settings | Take: a named setting and its value |
| Half the failed jobs in the speaker's logs had been retried more than ten times | None: it says what happened, not what to do | Leave out by itself |
| Retry limits should be sensible | None: which limit, and where? | Leave out: general advice |
| Many teams now care more about reliable queues than fast ones | None | Leave out: what people think |
| QueueCo rebuilt its dashboard on top of its own queue | None: it says what they built, and advises nobody to do the same | Leave out: a description |
| QueueCo is great for small jobs, but not for large ones | None: nobody is told to use it, or shown using it | Leave out: how a tool behaves |
| A simpler queue has fewer bugs | None: "simplify it" names no method | Leave out: common knowledge |

### Who speaks and what they gain

- Take a name only from the stored text, the record's title or its `Publisher` line. Never assume that the channel is the speaker, and never guess.
- When several people speak, `Basis` says whose word the claim is, if the text makes that clear.
- Read sponsor segments for `Stake`, even though no claim is taken from them.
- `none stated` says what the source did not show, not that there is no stake.

### How the speaker knows

`Basis` starts with one of four words. Judge the evidence the source gives for this claim, not the person:

| Word | When | The detail says |
| --- | --- | --- |
| `measured` | The speaker counted or tested it | What was measured, and by whom |
| `first-hand` | They support it with what happened when they built, used or watched it, or describe a setup they run themselves, with no measurement | How close they are: built it, uses it, saw it |
| `repeated` | They pass on someone else's result or opinion | Who they credit, and whether that was measured |
| `asserted` | They give no support, whoever they are | Optional: an argument they make, or that they build the thing |

- When it is in doubt whether a word fits, use the weaker one and say what is missing, such as `first-hand; the speaker's own runs; no measurement shown`. A stronger word needs words in the source that show it.
- Someone who builds a product and only says it is good gets `asserted; builds it`, not `first-hand`: their position is not evidence.
- When the source clearly gives several kinds of support, use the first in the table's order and name the others in the detail.
- When the support covers only part of the claim, say which part, such as `measured; the cost only, not the quality`.
- When someone describes a setup they run and shows no result, say so.

### What can go out of date

Add `Goes stale with` only when a new model, version, price or default could make the claim wrong. What a product does today counts as its version. A method that works with any tool needs no line, and neither does a dated measurement that only names a model. It never removes a claim: a later stage reads it with the record's `Published` line and decides what to check.

### What the stored text lost

- If the source has a `check.md`, read it before the text. Its notes and `## Missing` list say what the stored text has lost. Never quote from it: its words are only the first words of each lost block.
- If its first line starts with `fail`, the owner accepted the copy anyway, with the reason on the `Accepted` line of `source.md`. Parse it, and repeat that reason in the report.
- With no `check.md`, carry on.
- If `check.md` lists a loss that affects a claim, or the text introduces an example, table or list that is not there, say so in the report. Write `Basis` as the field rule says. Do not fill the gap from `page.html`, from `check.md` or from memory.

### Quoting

- A quote must appear exactly once in the stored file, so searching for it lands on the one place it came from. When a sentence appears more than once, quote the sentence next to it as well, on the same line.
- Copy from the stored file named on the `File` line, never from `check.md`, `page.html` or memory.
- Keep transcript errors, such as a misheard name, as they are in the quote. The claim may use the correct name when the context makes it clear.
- The check treats any run of spaces and line breaks as one space, and curly quote marks as straight ones. Capital letters, punctuation and every word must match, and a quote may not start or end in the middle of a word.

## The check file

What the fresh readers of the coverage check raised about one findings file, and how the parsing agent answered. `stages/02-parsing/coverage-check/update_check.py` writes everything in it but the readers' passes. It sits beside that file:

| The check | Its name |
| --- | --- |
| The first of a findings file | The findings file's name with `findings` replaced by `check`: `check.md`, `check-<YYYY-MM-DD>.md`, `check-<YYYY-MM-DD>-2.md` |
| A later one of the same findings file, when the owner asks | `recheck-<YYYY-MM-DD>.md`, with today's date, and `-2`, `-3` added if that name is taken |

A finished check file is never changed. This example is invented:

```markdown
pass

# Coverage check: Queues for small teams

- Findings: findings.md
- Procedure: research-bots@<short commit>
- Passes: 2 of at most 3

## Pass 1, by <model>, as a subagent

### Missed

- Keep an attempts column on each job, so that a poison job is not retried forever. Quote: "Keep an attempts column, or you will retry a poison job forever." Added as claim 3.
- Teams now care more about reliable queues. Quote: "Everybody wants a queue they can trust now." Turned down: it says what people think and gives nothing to put in place.

### Unsupported

- Claim 1 says "any team"; its quote says "if you already run Postgres". Narrowed claim 1.

## Pass 2, by <model>, as a new session

Nothing to add.
```

| Part | Written by | Rule |
| --- | --- | --- |
| First line | The parsing agent | `fail: pass <n> not yet answered` from the moment a pass opens, so a run that stops leaves a fail. When the loop ends, `pass`, with a note when pass 3 corrected claims, or `fail: <why>` |
| Title, `Findings` | The parsing agent | `# Coverage check: <the source's title>`, and the name of the findings file checked |
| `Procedure` | The parsing agent | As in the findings file, but printed when this check runs |
| `Passes` | The parsing agent | How many passes have opened, `of at most 3` |
| Pass heading and suggestions | The fresh reader | The pass number, its model, and `as a subagent` or `as a new session`; then one line for each suggestion |
| Outcome, at the end of each suggestion's line | The parsing agent | `Added as claim <n>.`, `Narrowed claim <n>.`, `Added a quote to claim <n>.`, `Dropped claim <n>.` or `Turned down: <reason>.` One suggestion can have several changes: `Narrowed claim 1. Added a quote to claim 1.` |

`pass` means the last pass added and dropped no claim, not that the reader agreed with every answer. Older check files say `fail: three passes and pass 3 still changed the findings` even when pass 3 only corrected a claim; its outcomes show which. The reasons for turning suggestions down are kept only here.

## The index

`<subject folder>/02-parsing/INDEX.md`, one row per source. `Findings` names the one file later stages read, relative to `02-parsing/`; `Claims` counts its claim headings. `stages/02-parsing/index/update_index.py` writes it from the findings file:

```markdown
# Findings

| Source | Title | Findings | Claims | Parsed |
| --- | --- | --- | --- | --- |
| yt-INVENTEDvid | Queues for small teams | findings/yt-INVENTEDvid/findings.md | 2 | 2026-12-18 |
```

A row means the file's quotes passed the quote check. The coverage check's verdict is in the check file. A row does not mean the owner has approved the findings.

When the owner rejects a findings file, its row stays and its `Parsed` cell ends with ` (rejected)`, such as `2026-12-18 (rejected)`. Ranking skips that row. The mark goes when the owner accepts the file, or when the row is pointed at another one.
