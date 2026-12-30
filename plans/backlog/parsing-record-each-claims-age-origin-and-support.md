---
id: frc50xez
next_action: Wait for "Find out whether a cheaper model can look for missed claims" (6jd0wyp9) to finish, settle the open questions with the owner, then run /plan-promote on this plan.
blocked_by: []
depends_on: [6jd0wyp9]
related: [ix8i4hoe, ayjubbfg]
reviewed_commit: e134127
worktree:
---

# See how old, how independent and how well supported each claim is, and keep only claims someone could act on

## Summary

Ranking compares claims from different sources, but the stored claims do not say when they were made, who made them, whether that person has something to sell, or whether they measured it or only said it. Some are also too general to act on. This plan adds two lines to each source's record, two to each findings file, and at most one more to each claim. It also adds one test for what to take: if nobody could say what they would do differently, the claim is left out.

Claims and findings already stored stay as they are. The owner is asked whether to add the two new lines to the 16 source records.

## Terms

| Term | Meaning here |
| --- | --- |
| Source record | `source.md`, which intake writes beside each stored source: where it came from, when and how |
| Findings file | What parsing writes for one source: a header, a summary, numbered claims with exact quotes, and open questions |
| Parsing agent | The agent that writes the findings file |
| Fresh reader | A second agent that rereads the source and lists claims that were missed or that say more than their quotes |
| Coverage check | The loop in which fresh readers do up to three passes over one source. A pass that changes the findings opens the next one, and the check fails when pass 3 still adds or drops a claim |
| Quote check | `stages/02-parsing/quote-check/check_quotes.py`, which refuses a findings file with an unknown field or a quote it cannot find once |
| `<storage>` | The owner's content folder, outside this repository |

## Context

The owner reviewed the stored claims on 2026-12-30 and raised four concerns: claims about AI go out of date within weeks, some claims are too vague to act on, opposing sources are used without the conflict showing, and sources are not equally trustworthy. This plan records what is needed to weigh a claim. "See how each recommendation was reached, from source to decision" (`ix8i4hoe`) covers how ranking uses it and how conflicts are shown.

### Current state

Read on 2026-12-30 at the commit in `reviewed_commit`. Storage held 16 sources (15 YouTube videos and one web page) and 312 claims.

| Question about a claim | What is stored today |
| --- | --- |
| How old is it? | Only `Taken in`, the day the owner stored the source. The videos were published from May 20 to December 26, 2026 |
| Who says it? | Nothing on the record. Ranking is told to count the same speaker once (`stages/03-ranking/references/shortlist.md`, "From claims to topics"), with no field to tell it who spoke. Two channels already have two videos each, and one of the web page's two authors has the same name as one of those channels. The authors' names are in `page.html`, the backup, and not in `page.md`, the text parsing reads |
| Do they gain from it? | Sometimes a remark in the summary or beside a claim |
| How do they know? | `Evidence offered`, in free words: 167 different wordings. 96 claims start with `none` |
| Will it go out of date? | Nothing. A rough keyword count found about 62 claims that name a model, product, benchmark or default |
| Could anyone act on it? | The subject file asks for things that change what a developer does or decides. No step tests a claim against that |

Two stored claims show the cost:

- `yt-H2nWsau3ItE`, claim 13, gives a tool's default limit. The video is from December 2, and ranking's online check found a different value on December 28.
- `yt-VLonoD9m4VY`, claim 13, says what many people would now accept, and suggests nothing to do. No shortlist or recommendation cites it.

### What YouTube gives without signing in

Tested on all 15 stored videos on 2026-12-30:

| Method | Result |
| --- | --- |
| `curl` of the watch page | A publication date for all 15, such as `Nov 6, 2026` |
| The same with a German language header | `06.11.2026`, which could be read as June 11. Adding `&hl=en` to the address did not change it, so the request must ask for English in its header |
| The `oembed` address, which intake already calls for the title | The channel name for all 15, as `author_name` |
| `yt-dlp` | Refused on all 15 with a request to prove it is not a bot. Not to be worked around |
| A paid-promotion mark in the watch page | None found on any of the 15. That does not show that none was sponsored |

## Goals

- Each new claim can be dated, traced to a speaker, and weighed by how the speaker knows it and what they gain.
- A claim that can go out of date says what would make it so.
- A new findings file holds no claim that nobody could act on.
- A script refuses a new record or findings file that leaves these out.
- Findings stored before this change still pass every check.

## Non-goals

- How ranking uses these fields, showing where sources disagree, a list of tools, and labels on suggestions: `ix8i4hoe` covers those.
- Scoring people, or a list of people the owner trusts. Someone can be expert on one topic and guess on another, so the evidence behind each claim is judged instead.
- Marking claims as general knowledge or about a tool. `Kind` stays as it is.
- Expiring or deleting a claim because of its age.
- Checking whether a claim is true, or looking a speaker up online.
- Changing the stored claims.

## Proposed design

### The fields

These names and values are what other plans can rely on.

| Field | Where | Values | Written by |
| --- | --- | --- | --- |
| `Published` | `source.md`, before `Taken in` | `YYYY-MM-DD`, or `YYYY-MM` or `YYYY` when the source gives no more; ` (updated)` added when it gives only a last-changed date; or `unknown` | Intake |
| `Publisher` | `source.md`, after `Published` | The channel, site or organization that put it out, or `unknown`. A written source's named author goes first: `Ana Example, on Small Team Notes` | Intake |
| `Speakers` | Findings header, after `File` | Who makes the claims, each with their role when the source gives it; or `not named`, with what is known | Parsing |
| `Stake` | Findings header, after `Speakers` | What they sell, make or are sponsored by that the source talks about; or `none stated` | Parsing |
| `Basis` | Each claim, in place of `Evidence offered` | `measured`, `first-hand`, `repeated` or `asserted`, then `; ` and the detail | Parsing |
| `Goes stale with` | Each claim that needs it, after `Basis` | The model, version, price or default the claim depends on | Parsing |

An invented record and findings file:

```markdown
- Source: https://www.youtube.com/watch?v=INVENTEDvid
- Published: 2026-11-06
- Publisher: Small Team Talks
- Taken in: 2026-12-18
```

```markdown
- Source: yt-INVENTEDvid
- File: transcript_INVENTEDvid.txt
- Speakers: Ana Example (works at QueueCo); the channel's host, not named
- Stake: Ana's employer sells the hosted queue she recommends

### 2. QueueCo's free plan stops at 10,000 jobs a day, so a busier team has to pay or host its own.

- Quote: "The free plan stops at ten thousand jobs a day, and past that you pay or you run it yourself."
- Kind: fact
- Basis: asserted; Ana, who works on it
- Goes stale with: QueueCo's price list
- Status: unverified
```

`none stated` and `unknown` are deliberate. They say what the source did not show, not that there is no stake or no date.

### Who speaks and what they gain are recorded by parsing

Speakers and their interests come out in what is said, and only parsing reads the text. Intake is told not to judge or parse it. So both go in the findings header, not on the source record. The channel stays on the record, because intake gets it with the title and it can differ from the speaker.

- Take a name only from the stored text, the record's title or `Publisher`. Never assume that the channel is the speaker, and never guess.
- When several people speak, `Basis` says whose word the claim is, if the text makes that clear.
- Read sponsor segments for `Stake`, even though no claim is taken from them.

### Basis replaces Evidence offered

`Evidence offered` already says how the speaker knows, but in words that cannot be compared. `Basis` keeps those words and puts one of four in front:

| Word | When | The detail says |
| --- | --- | --- |
| `measured` | The speaker counted or tested it | What was measured, and by whom |
| `first-hand` | They support it with what happened when they built, used or watched it, with no measurement | How close they are: built it, uses it, saw it |
| `repeated` | They pass on someone else's result or opinion | Who they credit, and whether that was measured |
| `asserted` | They give no support, whoever they are. Replaces `none` | Optional: an argument they make, or that they build the thing |

Someone who builds a product and only says it is good gets `asserted; builds it`, not `first-hand`: their position is not evidence.

When several fit, use the first in this order and name the others in the detail. Evidence that the stored text lost is still named, such as `measured; Table 2, missing from the stored text`.

### Claims that can go out of date

Add `Goes stale with` only when a new model, version, price or default could make the claim wrong. Most claims need no line. It never removes a claim: a later stage reads it with `Published` and decides what to check. In a file that has `Basis`, a claim without the line was judged not to need one. In an older file, nobody judged it.

### What to take

One rule joins "What to take" in `stages/02-parsing/references/findings.md`:

> Take a claim only when you can finish the sentence "if this is true, someone would…" with something specific they would do or decide differently. "Know more about it" is not an answer. General knowledge stays only when it bears on such a decision.

The answer is not written down, which saves a field on every claim. A bare fact can pass: a price or a limit changes a choice.

**The parsing agent applies the test,** when it rereads each claim before saving and when it answers the fresh reader. `stages/02-parsing/references/reread.md` gains it. The fresh reader follows it for claims it suggests, because its contract already sends it to "What to take".

**The fresh reader still may not suggest cutting a claim.** Dropping one opens another pass over the whole source, or fails the check when it happens in pass 3. The parsing agent's own reread has worked for a similar fault: on five sources, claims flagged for saying more than their quotes fell from 32% to 6% (Decision Log of the completed plan "Write claims that their quotes already support", `jpvg4qad`). If the owner still finds claims nobody could act on, that decision can be looked at again.

### Getting the date and the channel

| Source | `Published` | `Publisher` |
| --- | --- | --- |
| YouTube video | The command below | `author_name` in the `oembed` answer intake already fetches for the title |
| Web page | The date the page shows for this version, in `page.md` or `page.html` | The author and the site or organization the page names. Look in `page.html` too, since the extracted text can lose the author. Step 4 of `stages/01-intake/CONTEXT.md` allows opening that file only when content seems missing, so it gains this exception |
| Document file | The date it states, never the file's own date | The author and the organization it names |
| Pasted text | What the text or the owner says | What the text or the owner says |

```bash
curl -sS -L --fail -H "Accept-Language: en-US" "https://www.youtube.com/watch?v=<video id>" \
  | grep -oE '"publishDate":\{"simpleText":"[^"]*"' | head -1
```

Write the month by its name in the result as a number. If there is no result, or it is not a full date with the month's name, write `unknown`, say so in the report and carry on. A missing date or channel never stops a source from being stored. No new script is needed: it is one command, and the intake check looks at the result.

### What scripts check

| Script | New check | Older content |
| --- | --- | --- |
| `stages/01-intake/check/check_source.py` | The record has a `Published` line in one of the allowed forms and a `Publisher` line that is not empty. If not, it does not run and says what to correct, as it does now for `Kind` | It never runs on a copy in `sources/` |
| `stages/02-parsing/quote-check/check_quotes.py` | `Speakers` and `Stake` are there and not empty; each claim has exactly one `Basis` that starts with one of the four words, with a detail unless it is `asserted`; no claim has `Evidence offered`; and `Goes stale with`, where used, is there once and not empty | With a new option, `--older`, a file is checked as today, and any of the four new parsing fields is refused. Without it, a file that has `Evidence offered` fails with a message that names the option and says it is only for findings written before this change |

An option is used because leaving the new fields out must fail. If the script guessed from the fields it found, a new file with none of them would pass as an old one.

**Older files keep their own shape.** When the owner asks to correct or check one, any claim added to it uses `Evidence offered`, and the quote check runs with `--older`. The rule goes in `stages/02-parsing/references/cases.md` under "When a quote fails", where step 6 of parsing sends the agent for every failed check, the owner's corrections included. "Checking findings already there", which today says to answer suggestions by today's rules, and "Finishing a run that stopped" each point to it. `references/findings.md` keeps one line describing the older field.

A script cannot tell whether a name, stake or basis is right, whether a claim should have had `Goes stale with`, or whether anyone could act on it. The owner's review covers those.

### What happens to stored content

| Content | Recommendation | Why |
| --- | --- | --- |
| 16 source records | Add `Published` and `Publisher` to each, with the owner's yes | It adds 32 lines and changes none. Every video's date and channel was found on 2026-12-30, and ranking can then date all 312 claims |
| 312 claims | Leave them | Parsing all 16 again could take up to 48 fresh readers, three for each source, at 87,000 to 104,000 tokens each (figures in `6jd0wyp9`), and would renumber claims that recommendations cite |
| One source that matters to a decision | Parse it again when the owner asks | The existing "Parsing a source again" steps keep the earlier file |

A later stage treats a missing field as not recorded, never as a mark against the claim.

## What this gives the ranking plan

For `ix8i4hoe`, which plans how ranking uses this:

- The six fields and values in "The fields" above. Ranking does not read `source.md` today, so it needs that file as an input to get `Published` and `Publisher`.
- Both shapes of claim will exist side by side. Read `Basis`, or `Evidence offered` when a file has no `Basis`.
- To count the same speaker once, compare `Speakers` first. Use `Publisher` only as a hint.
- A "Tools named" section in findings files is planned there, not here. The quote check restricts only the lines under `## Claims`, so a section of its own does not clash. Both plans edit `references/findings.md`.
- That plan, or one split from it, moves the reading of claims out of `check_quotes.py`, and this one adds rules to it. Whichever merges second merges `main` first and keeps both.

## Other plans

| Plan | Relation |
| --- | --- |
| "Find out whether a cheaper model can look for missed claims, and use it if it can" (`6jd0wyp9`), active | This plan starts only when it has finished. Changing what is taken during its test would spoil the comparison. It may also edit `stages/02-parsing/CONTEXT.md` |
| "Trial a claim support judge" (`ayjubbfg`), backlog | It tests whether a cheap model can judge a finished claim against its quotes. This plan changes neither claims nor quotes in stored files. Only its outline was read for this plan, so `/plan-promote` should check for overlap |

## Implementation plan

- [ ] Confirm that `6jd0wyp9` has finished, and record the owner's answers to the open questions here
- [ ] `stages/01-intake/references/records.md`: add the two fields, how to get them and what to write when they are not found
- [ ] `stages/01-intake/CONTEXT.md`, step 4: allow opening `page.html` for the author and date
- [ ] `check_source.py`: check the two lines, with tests
- [ ] `stages/02-parsing/references/findings.md`: add the four parsing fields, replace `Evidence offered`, update the invented example, and add the rule for what to take, with an invented claim that passes and one that fails
- [ ] `stages/02-parsing/references/reread.md`: apply the test to each claim
- [ ] `stages/02-parsing/references/cases.md`: the rule for older files, in the three sections named above
- [ ] `check_quotes.py`: require the new fields, and add `--older`, with tests
- [ ] Run the trial below, and correct the wording where it goes wrong
- [ ] Write the decision record and the other changes under Documentation impact

Parsing's contract should need no edit, because it already sends the agent to these references. It is at 1,994 words, and the repository check warns above 2,000.

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

| Script | Cases |
| --- | --- |
| Intake check | Each allowed form of `Published` passes, `unknown` included. A missing line, an empty one, `Nov 6, 2026` and `06.11.2026` stop the check with a message that names the line |
| Quote check | A complete new file passes. One case fails for each rule in the table above. A file with no support line at all fails. An older file passes with `--older` and fails without it, naming the option. A file that mixes both shapes fails either way |
| Stored content | All 16 findings files that the index names still pass the quote check with `--older`. This only reads the owner's storage |

### Trial

In a scratch copy of the storage folder, one new session for each source parses these again from the new rules. Stop after the quote check, with no fresh reader. Each prompt gives the copy as the storage folder and says not to read the settings file, which points to the owner's real content. It does not say what is expected. Before starting, add the two new lines to the copied source records, and remove the three sources' findings, check files and parsing index rows from the copy, so that no session starts from the earlier claims:

| Source | Why | Expected |
| --- | --- | --- |
| `yt-VLonoD9m4VY` | Holds the vague claim the owner objected to; two speakers, one of whom makes a language they use as the example | No claim like the stored claim 13. `Stake` names the language |
| `yt-H2nWsau3ItE` | Holds the default that changed | If that default is taken, it has `Goes stale with` |
| `yt-pz74r-4dGfQ` | The speaker's employer is not the channel | `Speakers` names the speaker, not the channel, and `Stake` names the employer's product |

Then show the owner two lists: every stored claim with no match in the new draft, and every new claim with its `Basis`. The trial passes when:

- the expected results hold;
- the ten claims from these sources that recommendations cite are still taken, or the owner agrees with each one left out;
- the owner finds no more than one claim in each source that nobody could act on.

The owner's real storage folder must be unchanged afterwards.

## Post-merge checks

- [ ] If the owner said yes, add `Published` and `Publisher` to the 16 stored source records, showing the owner the 32 lines first. Expected: each record gains two lines and changes in no other way, and `python3 -I stages/01-intake/index/build_index.py <storage>` exits 0 and prints only its row count. Needs the merge: the records should follow rules that are on `main`.

## Documentation impact

| File | Update |
| --- | --- |
| `stages/01-intake/references/records.md`, `stages/02-parsing/references/findings.md`, `reread.md` and `cases.md`, and step 4 of `stages/01-intake/CONTEXT.md` | As in the implementation plan; these are the documents of record for the fields |
| `docs/adr/` | One new record: why the evidence behind a claim is recorded instead of a score for its speaker, why speakers and stake sit with the findings, and why stored claims stay as they are |
| `CHANGELOG.md` | Lines under Added and Changed |
| `README.md` | "Claim" in its list of words may mention the basis, if a newcomer needs it |
| `GOALS.md`, root `AGENTS.md`, `docs/workflow.html` | None: no stage, action or step is added |

## Risks

| Risk | Answer |
| --- | --- |
| Useful claims are left out | The trial compares with the stored claims, and with the ones recommendations cite |
| The parsing agent answers the test with something empty, such as "be more careful" | The rule rejects that kind of answer, and the owner reads the trial's claims |
| YouTube changes its page, or refuses a connection | `unknown` is written, and the source is still stored |
| A speaker is named wrongly | Names come only from the stored text, the title or the publisher; otherwise `not named` |

## Open questions

| Question | Recommendation |
| --- | --- |
| May the two new lines be added to the 16 stored source records? | Yes. It adds to them and changes nothing already there |
| Should the 312 stored claims stay as they are, with single sources parsed again on request? | Yes. Parsing everything again costs far more than it would tell ranking |
| May speakers and stake sit in the findings file, though the request put them on the source record? | Yes. Only parsing reads the text that shows them. The cost: a source parsed for two subjects records them twice |
| Should the fresh reader stay barred from suggesting that a claim be cut? | Yes, unless the trial or later reviews still show claims nobody could act on |

## Decision log

- 2026-12-30: Judge the evidence behind each claim, not the person. The agent recommended it and the owner did not object. A list of trusted people could only break ties, and belongs to ranking.
- 2026-12-30: No labels for general knowledge or tools; `Kind` stays. Also recommended by the agent without objection from the owner.
- 2026-12-30: `Basis` replaces `Evidence offered`, so that support is recorded once.
- 2026-12-30: The quote check requires the new fields unless it is told a file is older, so that leaving them out cannot pass.
- 2026-12-30: `Goes stale with` is written only when it applies, because most claims do not need it.
