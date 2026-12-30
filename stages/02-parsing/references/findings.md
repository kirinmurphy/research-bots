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

### 1. A Postgres jobs table can take a team that already runs Postgres a long way.

- Quote: "If you already run Postgres, a jobs table with row locks will carry you a long way."
- Kind: opinion
- Basis: asserted
- Status: unverified

### 2. QueueCo's free plan stops at 10,000 jobs a day, so a busier team has to pay or host its own.

- Quote: "The free plan stops at ten thousand jobs a day, and past that you pay or you run it yourself."
- Kind: fact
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

- Take the claims that fall within the subject file's `## What it covers`, leaving out what its `## What to skip` names and what fails the test below: about 10, and up to 20 for a long source. Fewer is fine.
- Claims the coverage check adds may take the file past 20. That limit is for the first draft only.
- Take what the source advises as well as what it reports. State advice as advice, with the kind `recommendation`, instead of keeping only the fact or reason behind it. A description of how the source's own tool or method works is not advice unless the source recommends doing it.
- A claim says no more than its quote does. Keep the source's own limits and hedges, such as "for small teams".
- A transcript does not mark who is speaking. When the words do not make it clear, write "a speaker", never a guessed name.
- Skip greetings, sponsor segments and calls to subscribe.
- The summary is two or three sentences on what the source argues, in our words.
- Keep open questions to about 5, each one something the source raises or leaves unanswered. Write `None.` when there are none.

**Could someone act on it?** Take a claim only when you can finish this sentence: "If this is true, someone would … instead of …". The someone does the work the subject covers, or decides about it. The first gap names a step, setting, tool, limit or design they would choose, change, avoid or check; its exact value can be missing. The second names what they would otherwise do.

Leave the claim out when the best ending you can write:

- is empty: "know more about it", "keep it in mind", "be more careful", "look into it";
- only says the claim again and adds no specific step;
- would fit almost any claim on the topic;
- needs a detail that neither the claim nor its quotes give.

What people think, want or expect is not enough unless it changes a choice in this way. Advice has to pass too, and passes when it names the step itself. A fact, price, limit or measurement passes when it would tip a choice. A measurement also passes when it makes a choice in another claim you took stronger or weaker. One more example of a claim already taken does not.

If the source says the missing specific part elsewhere, add it to the claim with its quote. Never stretch a claim to make it pass. Do not write the ending in the findings file.

These examples are invented:

| Claim | Best ending | Result |
| --- | --- | --- |
| QueueCo's free plan stops at 10,000 jobs a day | Someone with more jobs than that would budget for the paid plan or host their own, instead of building on the free one | Take |
| In the speaker's logs, half the failed jobs had been retried more than ten times | Someone would set a retry limit, instead of leaving retries open | Take |
| Teams now care more about reliable queues | "Pick a reliable queue": the claim again, and it does not say which or how | Leave out |
| Good queue design makes a system easier to maintain | "Design the queue well": fits any claim about queues | Leave out |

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
| `first-hand` | They support it with what happened when they built, used or watched it, with no measurement | How close they are: built it, uses it, saw it |
| `repeated` | They pass on someone else's result or opinion | Who they credit, and whether that was measured |
| `asserted` | They give no support, whoever they are | Optional: an argument they make, or that they build the thing |

- When the text does not settle which word fits, use the weakest one it supports and say what is missing, such as `first-hand; the speaker's own runs; no measurement shown`. A stronger word needs words in the source that show it.
- Someone who builds a product and only says it is good gets `asserted; builds it`, not `first-hand`: their position is not evidence.
- When several fit, use the first in the table's order and name the others in the detail.

### What can go out of date

Add `Goes stale with` only when a new model, version, price or default could make the claim wrong. A dated measurement that only names a model gets no line. Most claims need none. It never removes a claim: a later stage reads it with the record's `Published` line and decides what to check.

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

- Retrying a failed job needs a visible attempt count. Quote: "Keep an attempts column, or you will retry a poison job forever." Added as claim 3.
- Managed queues cost more than a small team expects. Quote: "The bill was the surprise, not the latency." Turned down: it needs a figure the speaker does not give, so nobody could act on it.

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
