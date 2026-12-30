---
id: frc50xez
next_action: The work is finished and checked. Run /plan-review on this plan to look through the 36 sample claims and approve the pull request.
blocked_by: []
depends_on: [6jd0wyp9]
related: [ix8i4hoe, j7bymsx8, ar2oc5nr, 1e5moj03, ayjubbfg]
reviewed_commit: 9088a9f99165c4511fd876f5504d1041469f46d9
worktree: record-claim-age-origin-support
case_study: write
---

# See how old, how independent and how well supported each claim is, and keep only claims someone could act on

## Summary

Ranking compares claims from different sources, but the stored claims do not say when they were made, who made them, whether that person has something to sell, or whether they measured it or only said it. Some are also too general to act on. This plan adds two lines to each source's record, two to each findings file, and at most one more to each claim. It also adds one test for what to take: a claim must be something a person could put in place, such as a technique, tool, setting or protocol, with the details to start.

This plan covers new sources and new claims, and changes nothing already stored. "See how old and how well supported every stored claim is, without parsing the sources again" (`1e5moj03`) brings stored records and claims to the same format once this plan has merged.

## Terms

| Term | Meaning here |
| --- | --- |
| Source record | `source.md`, which intake writes beside each stored source: where it came from, when and how |
| Findings file | What parsing writes for one source: a header, a summary, numbered claims with exact quotes, and open questions |
| Parsing agent | The agent that writes the findings file |
| Fresh reader | A second agent that rereads the source and lists claims that were missed or that say more than their quotes |
| Coverage check | The loop in which fresh readers do up to three passes over one source. A pass that changes the findings opens the next one, and the check fails when pass 3 still adds or drops a claim |
| Quote check | `stages/02-parsing/quote-check/check_quotes.py`, which refuses a findings file with an unknown field or a quote it cannot find once |
| Subject | One research topic, such as `programming`, with its own folder and a `subject.md` that says what it covers |
| Recommendation | One idea that ranking suggested for a project, stored in its own file with the claims it rests on. A shortlist is the page listing what one ranking run suggested |
| `<storage>` | The owner's content folder, outside this repository |

## Context

The owner reviewed the stored claims on 2026-12-30 and raised four concerns: claims about AI go out of date within weeks, some claims are too vague to act on, opposing sources are used without the conflict showing, and sources are not equally trustworthy. This plan records what is needed to weigh a claim. "See how each recommendation was reached, from source to decision" (`ix8i4hoe`) covers how conflicts are shown, and "Let well-supported, current claims decide what to explore" (`ar2oc5nr`) covers how ranking weighs claims with it.

### Current state

Read on 2026-12-30 and checked again at the commit in `reviewed_commit`. Storage held 16 sources (15 YouTube videos and one web page) and 312 claims in the `programming` subject. Later that day a second subject, `consulting`, added 2 findings files with 40 claims. The figures below cover the first 312.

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
- Parsing takes only claims that someone could put in place, and leaves out general advice, common knowledge, anecdotes and bare results.
- A script refuses a new record or findings file that leaves these out.
- Findings stored before this change still pass the quote check, with a temporary option, until `1e5moj03` updates them.

## Non-goals

- How ranking weighs claims with these fields (`ar2oc5nr`), showing where sources disagree and labels on suggestions (`ix8i4hoe`), and a list of tools (`j7bymsx8`).
- Scoring people, or a list of people the owner trusts. Someone can be expert on one topic and guess on another, so the evidence behind each claim is judged instead.
- Marking claims as general knowledge or about a tool. `Kind` stays as it is.
- Expiring or deleting a claim because of its age.
- Checking whether a claim is true, or looking a speaker up online.
- Changing stored records or claims. `1e5moj03` does that.

## Proposed design

### The fields

These names and values are what other plans can rely on.

| Field | Where | Values | Written by |
| --- | --- | --- | --- |
| `Published` | `source.md`, before `Taken in` | `YYYY-MM-DD`, or `YYYY-MM` or `YYYY` when the source gives no more; ` (updated)` added when it is a last-changed date, which is used even beside a first date; or `unknown` | Intake |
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
| `first-hand` | They support it with what happened when they built, used or watched it, or describe a setup they run themselves, with no measurement | How close they are: built it, uses it, saw it |
| `repeated` | They pass on someone else's result or opinion | Who they credit, and whether that was measured |
| `asserted` | They give no support, whoever they are. Replaces `none` | Optional: an argument they make, or that they build the thing |

When it is in doubt whether a word fits, use the weaker one and say what is missing, such as `first-hand; the speaker's own runs; no measurement shown`. A stronger word needs words in the source that show it.

Someone who builds a product and only says it is good gets `asserted; builds it`, not `first-hand`: their position is not evidence.

When the source clearly gives several kinds of support, use the first in this order and name the others in the detail. When the support covers only part of the claim, say which part. Evidence that the stored text lost is still named, such as `measured; Table 2, missing from the stored text`.

### Claims that can go out of date

Add `Goes stale with` only when a new model, version, price or default could make the claim wrong. What a product does today counts as its version. A method that works with any tool gets no line, and neither does a dated measurement that only names a model. It never removes a claim: a later stage reads it with `Published` and decides what to check. In a file that has `Basis`, a claim without the line was judged not to need one. In an older file, nobody judged it.

### What to take

The rule and its examples are in "What to take" in `stages/02-parsing/references/findings.md`, which is the text of record. In short:

- Take a claim only when it is an initiative: a specific technique, tool, setting or protocol that someone could set up, run, change or stop. The claim and its quotes give a concrete first step, and it tells the reader more than they would do anyway.
- Leave out general advice, common knowledge, observations, results and benchmarks, what people think or expect, one-case stories, descriptions of a tool or of how someone built theirs with no step to take, and steps whose key detail is missing.
- An observation or measurement that supports an initiative goes into that initiative's claim, with its own quote.
- The first draft takes at most 20 claims from any source.

This replaced a first rule, "If this is true, someone would … instead of …", which the owner found too loose (Decision log). Trial 1 below describes that first rule.

**The ending is not written down,** which saves a field on every claim.

**The parsing agent applies the rule,** when it rereads each claim before saving and when it answers the fresh reader. `stages/02-parsing/references/reread.md` gains it as a second pass, once every claim has been compared with its quotes, because narrowing can remove the part someone would act on. The first pass reads only a claim and its quotes; this one may also look at the other claims and the source. A measurement is moved into the claim it supports before it is dropped.

| Where a claim fails | What happens |
| --- | --- |
| First draft | It is dropped, and the rest are numbered without a gap |
| Coverage check, a missed claim the reader suggests | The suggestion is turned down with that reason |
| Coverage check, a claim that fails once it has been narrowed to its quotes | It is dropped. As today, that opens another pass, or fails the check in pass 3 |

If no claim is left, parsing stops and writes no file, as "When a file cannot be used" in `cases.md` already says for the subject's scope. That row gains this rule.

The fresh reader follows the rule for claims it suggests, because its contract already sends it to "What to take".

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

Write the month by its name in the result as a number. If there is no result, or it holds no full date with the month's name, write `unknown`, say so in the report and carry on. A missing date or channel never stops a source from being stored. No new script is needed: it is one command, and the intake check looks at the result.

### What scripts check

| Script | New check | Older content |
| --- | --- | --- |
| `stages/01-intake/check/check_source.py` | The record has a `Published` line in one of the allowed forms and a `Publisher` line that is not empty. If not, it does not run and says what to correct, as it does now for `Kind` | It never runs on a copy in `sources/`. A copy moved back to `failed/`, or left there unfinished, needs the two lines before its check can run |
| `stages/02-parsing/quote-check/check_quotes.py` | `Speakers` and `Stake` are there and not empty; each claim has exactly one `Basis` that starts with one of the four words, with a detail unless it is `asserted`; no claim has `Evidence offered`; and `Goes stale with`, where used, is there once and not empty | With a new option, `--older`, a file is checked as today, and any of the four new parsing fields is refused. Without it, a file that has `Evidence offered` fails with a message that names the option and says it is only for findings that were there before this run, or a copy of them being corrected |

`--older` is temporary: `1e5moj03` removes it once no stored file has the older shape. An option is used because leaving the new fields out must fail. If the script guessed from the fields it found, a new file with none of them would pass as an old one. The option can still be misused on a new file written in the old shape, so the rule below forbids it on findings this run parsed.

`read_claims` in that script keeps returning claim numbers with their quotes, because the claim judge trial (`ayjubbfg`) imports it. The new field checks go beside it or add to its list of problems.

**Older files keep their own shape until `1e5moj03` has updated them.** It then removes this rule as well. Until then, when the owner asks to correct or check one, any claim added to it uses `Evidence offered`, and the quote check runs with `--older`. Never use the option on findings this run parsed; a temporary copy made to correct an older file is allowed. The rule goes in `stages/02-parsing/references/cases.md` under "When a quote fails", where step 6 of parsing sends the agent for every failed check, the owner's corrections included. "Checking findings already there", which today says to answer suggestions by today's rules, and "Finishing a run that stopped" each point to it. `references/findings.md` keeps one line describing the older field, and its section "What the stored text lost" names `Basis` where it now names `Evidence offered`.

A script cannot tell whether a name, stake or basis is right, whether a claim should have had `Goes stale with`, or whether anyone could act on it. The owner's review covers those, so `## Check` in `stages/02-parsing/CONTEXT.md` tells them to look at these lines too.

### What happens to stored content

Nothing stored changes under this plan. `1e5moj03` adds `Published` and `Publisher` to the stored records, and the four parsing fields to the stored claims, without parsing the sources again. One backup, one preview and one set of checks then cover every change to stored content.

A later stage treats a missing field as not recorded, never as a mark against the claim. There is one exception: ranking counts a claim with no `Basis` as `Only said`, and names the file (`ar2oc5nr`).

## What this gives later plans

| Plan | What it takes from here |
| --- | --- |
| `ix8i4hoe`, disagreements | `Published`, `Publisher` and `Speakers`. Ranking does not read `source.md` today, so it needs that file as an input. To count the same speaker once, compare `Speakers` first, and use `Publisher` only as a hint. It also moves the reading of claims out of `check_quotes.py`, and this plan adds rules to that script: whichever merges second merges `main` first and keeps both |
| `ar2oc5nr`, weighing claims | `Basis`, `Stake` and `Goes stale with` |
| `j7bymsx8`, list of tools | Dates and names, from `Published` and `Publisher`. It adds a "Tools named" section to findings files. The quote check restricts only the lines under `## Claims`, so that section does not clash. Both plans edit `references/findings.md` |
| `1e5moj03`, stored claims | All six fields, and the rule for what to take. That plan still quotes the rule's first wording, so it should follow "What to take" in `references/findings.md` instead |

Both shapes of claim exist only until `1e5moj03` has run. A reader of claims built before then reads `Basis`, or `Evidence offered` when a file has no `Basis`.

## Other plans

| Plan | Relation |
| --- | --- |
| "Find out whether a cheaper model can look for missed claims, and use it if it can" (`6jd0wyp9`), completed 2026-12-30 | This plan waited for its test. The result was undecided and the owner kept Opus 5.6 as the fresh reader, so it changed no parsing procedure. Its record, `docs/adr/0029-keep-the-fresh-reader-s-model-as-it-is-until-a-trusted-judge-can-compare-a-cheaper-one.md`, suggests, without confirming it, that a model and the owner disagreed mostly on whether a claim matters enough to take. Nobody had recorded the owner's reasons. The first trial below tests that agreement and records the reasons |
| "Find out whether an automatic judge can catch claims that say more than their quotes" (`ayjubbfg`), backlog | No shared goal: it asks whether a claim says more than its quotes, and rules out judging whether a claim is worth keeping. Three points touch, below |

How `ayjubbfg` and this plan touch:

- **Its script runs the quote check on every findings file and leaves out each one that fails.** Between this plan's merge and `1e5moj03`, all 16 files in the subject it uses fail without `--older`, so it would have no claims to draw from. In that period it must pass `--older` for files that have `Evidence offered`. `/plan-promote` on that plan should add this.
- **Its script imports `read_claims`.** This plan keeps what that function returns.
- **It needs stored findings to stay unchanged while it runs.** This plan changes none, and its trial works on a copy.

## Implementation plan

- [x] `stages/01-intake/references/records.md`: add the two fields, how to get them and what to write when they are not found
- [x] `stages/01-intake/CONTEXT.md`, step 4: allow opening `page.html` for the author and date
- [x] `check_source.py`: check the two lines, with tests
- [x] `stages/02-parsing/references/findings.md`: add the four parsing fields, replace `Evidence offered`, update the invented example and "What the stored text lost", and add the rule for what to take with its table of examples
- [x] `stages/02-parsing/references/reread.md`: apply the rule in a second pass, after every claim has been compared with its quotes
- [x] `stages/02-parsing/references/cases.md`: the rule for older files, in the three sections named above, and the rule for what to take in "When a file cannot be used"
- [x] `stages/02-parsing/CONTEXT.md`, `## Check`: the owner also looks at `Speakers`, `Stake`, `Basis` and `Goes stale with`, and at whether someone could act on the claim
- [x] `check_quotes.py`: require the new fields, and add `--older`, with tests
- [x] Run trial 1, the rule alone, and settle its wording with the owner's reasons
- [x] Run trial 2, whole sources, and correct the wording of the fields where it goes wrong
- [x] Write the decision record and the other changes under Documentation impact

Parsing's contract needs only the edit to `## Check`, because it already sends the agent to these references. It is at 1,994 words, and the repository check warns above 2,000, so cut as many words as the edit adds.

## Validation

### Automated

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

| Script | Cases |
| --- | --- |
| Intake check | Each allowed form of `Published` passes, `unknown` included. A missing line, an empty one, `Nov 6, 2026` and `06.11.2026` stop the check with a message that names the line |
| Quote check | A complete new file passes. One case fails for each rule in the table above. A file with no support line at all fails. An older file passes with `--older` and fails without it, naming the option. A file that mixes both shapes fails either way |
| Stored content | Every findings file that a parsing index names, in every subject, still passes the quote check with `--older`: 18 on 2026-12-30. This only reads the owner's storage |

### Trials

Both use a scratch copy of the storage folder, and three sources:

| Source | Why it was chosen |
| --- | --- |
| `yt-VLonoD9m4VY` | Holds the vague claim the owner objected to. Two speakers, one of whom makes a language they use as the example |
| `yt-H2nWsau3ItE` | Holds the default that changed |
| `yt-pz74r-4dGfQ` | The speaker's employer is not the channel |

No session is told what is expected. Recommendations cite ten claims from these sources: claim 14 of the first; 3, 4, 5, 13, 14 and 18 of the second; and 1, 2 and 10 of the third.

#### Trial 1: the rule alone

**Why it asks for "instead of".** The first wording stopped at "someone would…" and refused only "know more about it". On 2026-12-30 two new sessions each judged the 51 stored claims of the trial sources, one with each wording:

| | First wording | With "instead of" and the failing endings |
| --- | --- | --- |
| Left out | 5 | 7 |
| The owner's vague claim, `yt-VLonoD9m4VY` 13 | Left out, but the session noted that "budget more tokens" could have passed | Left out: the claim again |
| "Reducing a code base's complexity often reduces its bugs", `yt-VLonoD9m4VY` 16 | Taken | Left out: the claim again, and fits any claim |
| The session's own remark | A willing reader can invent an action for almost any claim | Unsure about claims that support another claim, and about single examples |

Both left out `yt-H2nWsau3ItE` 3, a measurement that a recommendation cites as support. The sentences about measurements and further examples were added after that, and have not been tried. One session for each wording shows where the wording is unclear, not how often it goes wrong. This trial measures that.

The trial shows whether the rule is too loose or too strict, apart from the ordinary differences between two readings of a source.

1. A new session gets only the rule, the subject's `## What it covers`, and the 51 stored claims of these sources with their quotes. For each it answers take or leave out, with the ending it wrote.
2. Draw 20 claims at random: 10 it took and 10 it left out. When it left out fewer than 10, use all of those and fill up with taken ones. Shuffle them.
3. Ask the owner one question about each: "Could someone act on this, whether or not it is important?" They answer yes or no, with a few words of reason, before seeing the session's answers. Then show them both side by side, with every ending for all 51.

| Result | Meaning |
| --- | --- |
| Claim 13 of `yt-VLonoD9m4VY` is taken | Too loose |
| More than 2 of the 20 were taken, and the owner said no | Too loose |
| More than 2 of the 20 were left out, and the owner said yes | Too strict |
| One of the ten cited claims is left out, and the owner does not agree | Too strict |
| None of these | The rule stands |

If it is too loose or too strict, correct the wording once from the owner's reasons, and repeat once. A new session judges every claim of `yt-oUxt3qG3QvE`, `yt-XUOJmBQdM5E` and `yt-yeigEJPhag0`, with claim 13 and the ten cited claims added, and 20 are drawn from those three sources in the same way. If that also misses, stop and give the owner both results: they choose the wording.

#### Trial 2: whole sources

This shows whether the fields come out right, and whether the rule works while an agent is parsing.

1. In the copy, add the two new lines to the three source records. Remove the three sources' findings, check files and parsing index rows, so that no session starts from the earlier claims.
2. One new session for each source parses it from the new rules and stops after the quote check, with no fresh reader. Its prompt gives the copy as the storage folder, and says not to read the settings file, which points to the owner's real content.
3. After a session has stopped, ask it which claims it considered and left out because of the rule, and why.
4. Show the owner every new claim with its `Basis` and `Goes stale with`, then every stored claim with no match in the new draft, marked with whether the rule or something else left it out.

The trial passes when all of these hold:

- `yt-VLonoD9m4VY` has no claim like the stored claim 13, and its `Stake` names the language.
- In `yt-H2nWsau3ItE`, the default that changed has `Goes stale with`, if it is taken.
- In `yt-pz74r-4dGfQ`, `Speakers` names the speaker, not the channel, and `Stake` names the employer's product.
- The owner agrees with every cited claim that the rule left out. A cited claim missing for another reason is listed, and does not count.
- The owner disagrees with at most two `Basis` words in each source.
- The owner finds at most one claim in each source that nobody could act on, and at most one in each that the rule should not have left out.

If it does not pass, correct the wording once and parse the affected sources again in new sessions. If it still does not pass, stop and give the owner both results.

The owner's real storage folder must be unchanged after both trials.

## Documentation impact

| File | Update |
| --- | --- |
| `stages/01-intake/references/records.md`, `stages/02-parsing/references/findings.md`, `reread.md` and `cases.md`, step 4 of `stages/01-intake/CONTEXT.md`, and `## Check` in `stages/02-parsing/CONTEXT.md` | As in the implementation plan; these are the documents of record for the fields |
| `docs/adr/` | One new record: why the evidence behind a claim is recorded instead of a score for its speaker, and why speakers and stake sit with the findings. It amends 0016, whose claims hold "the evidence the source offers" |
| `CHANGELOG.md` | Lines under Added and Changed |
| `README.md` | "Claim" in its list of words may mention the basis, if a newcomer needs it |
| `GOALS.md`, root `AGENTS.md`, `docs/workflow.html` | None: no stage, action or step is added |

## Risks

| Risk | Answer |
| --- | --- |
| The rule is too strict, and useful claims are left out | Trial 1 has the owner mark claims it left out without knowing which they are. Both trials check the claims recommendations cite |
| The rule is too loose: the parsing agent accepts an empty ending, or turns the claim itself into advice | The rule names both as failures, and trial 1 shows every ending the agent wrote. In ordinary runs endings are not stored, so only the owner's review would show it |
| The agent stretches a vague claim so that it passes | The rule forbids it, the test comes after the claim is compared with its quotes, and the fresh reader looks for claims that say more than their quotes |
| YouTube changes its page, or refuses a connection | `unknown` is written, and the source is still stored |
| A speaker is named wrongly | Names come only from the stored text, the title or the publisher; otherwise `not named` |

## Open questions

None.

## Not tested

- [ ] The owner agrees with the claims and `Basis` words that the final wording gives. Open `/Users/esteban/.roborepo/scratch/frc50xez/fresh-hIS2lF/claims-to-check.md`, which lists 36 claims from the three trial sources. If that folder has been cleaned up, parse the three sources again in a copy of storage. Expected: for each source, at most one claim nobody could put in place, and at most two `Basis` words the owner disagrees with. Needs a person: whether a claim is worth having is the owner's judgment.

## Review

### Findings

- [x] The changelog's steps for moving older findings ran the quote check without `--older` — fixed (f6da9fc)
- [x] `reread.md` turned down a suggestion about a claim already in the findings, where it should drop the claim — fixed (f6da9fc)
- [x] The check file example turned a usable claim down for lacking a figure — fixed (604c06b)
- [x] The findings example did not say whose word claim 1 is — fixed (604c06b)
- [x] Which date to record for a web page that shows two — the last-changed one, marked ` (updated)` (cf323e9)
- [x] An example in "What to take" was left out for not being advice, which the rule does not ask — fixed (458e18d)
- [x] The check file example added a claim worded as an observation — fixed (b4ec09c)
- [x] The pull request text described the first rule — fixed (text updated with b4ec09c)
- [x] The second pass in `reread.md` pointed to only two parts of the rule — fixed (e0ca155)

### Verification

- Validation: passes 1 (284865f) and 2 (f6da9fc) by fresh-context subagents, nothing blocking. The fixes in 604c06b have not been validated. The loop goes on once the trials have settled the wording.
- Validation: pass 3 (7ddec8b) by a fresh-context subagent: one actionable finding and three notes, all fixed in 458e18d.
- Validation: pass 4 (458e18d) by a fresh-context subagent: two actionable findings and two notes, all fixed in b4ec09c.
- Validation: pass 5 (b4ec09c) by a fresh-context subagent: one actionable finding and one note, both fixed in e0ca155.
- Validation: clean on pass 6 at 0c7fae2 (fresh-context subagent), with one optional note, not taken.
- CI passed at 0c7fae2, b4ec09c, 458e18d, f6da9fc, 604c06b, cf323e9 and 7ddec8b.
- All 18 stored findings files that an index names pass with `--older`.
- Trial 1: a new session judged the 51 claims, and 20 were drawn. It left out fewer than 10, so all of those are in the 20.
- Trial 2: three new sessions parsed the sources, 20 claims each, and every quote check passed. Met: no claim like stored claim 13 of `yt-VLonoD9m4VY`, and its `Stake` names the language; the default that changed in `yt-H2nWsau3ItE` has `Goes stale with`; `Speakers` in `yt-pz74r-4dGfQ` names the speaker and `Stake` the employer's product. One cited claim is missing, `yt-H2nWsau3ItE` 3; its session reported leaving it out for the limit of 20, so it does not count. Still to judge by the owner: `Basis` words, claims nobody could act on, and claims wrongly left out.
- Trial 2's sessions found these unclear: "use the weakest word" against "use the first in the table's order"; `Basis` when support covers only part of a claim; `first-hand` or `asserted` for someone describing their own setup; and whether product behavior counts for `Goes stale with`, which one session put on 15 of 20 claims though most should need none.
- The owner's storage folder had the same checksums after the parses as before.
- Trial 1, first rule: too loose. The owner gave reasons for 15 of the 20 claims; the form did not pass on their yes or no. Of the claims the session had taken, their reasons reject at least nine (9, 10, 11, 12, 13, 14, 15, 17 and 18 as drawn), against a limit of two. They also reject both that it left out.
- Trial 1, repeat with the new rule: a new session judged 89 claims and left out 48, among them claim 13 of `yt-VLonoD9m4VY`. Of the ten cited claims it left out four: `yt-H2nWsau3ItE` 3 and 5, and `yt-pz74r-4dGfQ` 1 and 2. The owner had rejected the first and third.
- Trial 2, repeat: three new sessions took 9, 12 and 11 claims, against 20 each before, and every quote check passed. `Speakers` and `Stake` were again as required. The owner's storage folder is unchanged.
- Trial 2 with the owner's two fixes (7ddec8b): `yt-H2nWsau3ItE` gave 17 claims, all written as steps, with the update step that the lower limit had squeezed out. `yt-VLonoD9m4VY` gave 11, without the description of how a detector was built, but four were still observations about how models behave.
- Trial 2, `yt-VLonoD9m4VY` at 458e18d: 7 claims. The verdict on Fable was gone, but the detector's description was back, and two claims were results written as someone's habit or plan.
- Trial 2, `yt-VLonoD9m4VY` at b4ec09c: 4 claims, each a step or a followed practice. It left out "make the linter an LLM command, as a skill", which the owner had seen and not rejected, because the speaker said "you can".
- Trial 2 at the final wording (0c7fae2): `yt-VLonoD9m4VY` gave 8 claims and `yt-pz74r-4dGfQ` 11, each a step or a followed practice. `yt-H2nWsau3ItE` was last parsed at 7ddec8b (17 claims, all steps) and not again. Three of the 8 are small code-style rules that some readers would call common knowledge.
- Of the ten cited claims, none is lost against the owner's view: `yt-H2nWsau3ItE` 3, a bare measurement the owner rejected, is gone; 5 is now support inside a claim, and so are `yt-pz74r-4dGfQ` 1 and 2. The owner's storage folder is unchanged.

## Decision log

- 2026-12-30: Judge the evidence behind each claim, not the person. The agent recommended it and the owner did not object. A list of trusted people could only break ties, and belongs to ranking.
- 2026-12-30: No labels for general knowledge or tools; `Kind` stays. Also recommended by the agent without objection from the owner.
- 2026-12-30: `Basis` replaces `Evidence offered`, so that support is recorded once.
- 2026-12-30: The quote check requires the new fields unless it is told a file is older, so that leaving them out cannot pass.
- 2026-12-30: `Goes stale with` is written only when it applies, because most claims do not need it.
- 2026-12-30: Stored records and claims are updated by `1e5moj03`, not here. The owner approved this change, which replaces this plan's first advice to leave the 312 claims as they were.
- 2026-12-30: The fresh reader stays barred from suggesting that a claim be cut (the owner's decision). It can be looked at again if the trial or later reviews still show claims nobody could act on.
- 2026-12-30: `Speakers` and `Stake` sit in the findings file, though the request put them on the source record, because only parsing reads the text that shows them. The owner was told and did not object, and the edits they approved rest on it. The cost: a source parsed for two subjects records them twice.
- 2026-12-30, `/plan-promote`: The test for what to take gained "instead of …" and a list of endings that fail. As first worded, the vague claim that started this plan could pass by being repeated as advice: "someone would accept a higher token cost".
- 2026-12-30, `/plan-promote`: The trial is split in two. The first tests the rule alone on stored claims, with the owner marking 20 of them blind, because comparing two parses cannot tell a strict rule from ordinary variation.
- 2026-12-30, `/plan-promote`: The ending is still not stored with a claim. The first trial shows the endings, which is where the wording can be corrected.
- 2026-12-30, `/plan-execute`: Trial 2 was started before the owner's answers to trial 1. Its checks of `Speakers`, `Stake`, `Basis` and `Goes stale with` do not depend on the rule for what to take. If trial 1 changes the rule, trial 2 is repeated with the new wording. The alternative, waiting, would have cost the owner a second round for faults in the fields. The owner gets trial 1's questions before seeing any result of trial 2, because trial 2 shows what the rule left out.
- 2026-12-30, `/plan-execute`: A claim with `Evidence offered` in new findings gives one message for the file, naming the claims, instead of a missing `Basis` message for each.
- 2026-12-30, `/plan-execute`: The invented findings example now shows a claim with `Goes stale with` in place of the polling claim, so that every new field appears in it.
- 2026-12-30, user decision: A claim must be an initiative: a clear implementation of a technique, tool or protocol with specific details. General advice, common knowledge and anecdotes such as "many people now believe" are not claims. This replaces "someone would … instead of …", and the earlier rule that a fact, price, limit or measurement passes by itself when it would tip a choice. Such a fact now goes into the claim it supports.
- 2026-12-30, `/plan-execute`: Trial 2's question to each session about what it left out is dropped, because a model safeguard refused it. The owner did not take up the question, and was told of this choice. They see what is missing instead.
- 2026-12-30, `/plan-execute`: A web page with two dates gets the last-changed one, marked ` (updated)`, because the stored text is that version. The owner was told.
- 2026-12-30, `/plan-execute`: The repeat shows the owner the claims taken, in the open, instead of 20 more to mark blind. They had already given the principle, and a second form would cost more than it adds. The cost: their answer is no longer independent of the session's.
- 2026-12-30, user decision: Make both fixes the repeat suggested: leave out a description of a tool, or of how someone built theirs, when it gives no step; and let the first draft take up to 20 claims from any source (7ddec8b). The owner saw all 32 claims in short form, was asked which others to reject, and named none.
- 2026-12-30, `/plan-execute`: Parse `yt-VLonoD9m4VY` and `yt-H2nWsau3ItE` once more, because those are the two sources the fixes concern.
- 2026-12-30, `/plan-execute`: A claim is written as the step itself, or as who takes it, and an observation is left out even if a step could be guessed from it (458e18d). This applies the owner's standard to the four observations above. The alternative, to leave the choice to the parsing agent, had just let them through.
- 2026-12-30, `/plan-execute`: A practice counts only when someone already follows it and it can be copied, and how a tool, study or benchmark was made is left out unless the source advises doing the same (b4ec09c). The owner asked for the second; "with no step to take" had not been enough to keep it out.
- 2026-12-30, `/plan-execute`: Offering a named technique ("you can make the check a script") counts as advice; saying a tool is good does not (e0ca155). Otherwise techniques were lost for how the speaker phrased them.
