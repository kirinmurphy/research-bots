---
id: 1e5moj03
next_action: Ask the owner to approve the changes this plan lists for the other plans before "See how old, how independent and how well supported each claim is" (frc50xez) is promoted; once that one has merged, run /plan-promote on this plan.
blocked_by: []
depends_on: [frc50xez]
related: [j7bymsx8, ar2oc5nr, ix8i4hoe, ayjubbfg]
reviewed_commit: e134127d2b908341638b6a33e147365fff20e83c
worktree:
---

# See how old and how well supported every stored claim is, without parsing the sources again

## Summary

The plan "See how old, how independent and how well supported each claim is" (`frc50xez`) gives new claims a date, a speaker, a basis and a note of what would make them out of date. The claims already stored have none of these, and the owner wants them brought up to the same format without parsing the sources again.

This plan does that. Dates and channels go on each source's record, where every claim already points. Speakers and interests are written once for each source. A script fills in the dates, the channels and every basis that the stored wording settles. An agent judges only what is left. Claim numbers, claim wording and quotes do not change. A script builds the new files and proves that only the intended lines differ, and the owner approves a preview before anything in storage is touched.

## Terms

| Term | Meaning here |
| --- | --- |
| Source record | `source.md`, which intake writes beside each stored source |
| Findings file | What parsing writes for one source: a header, a summary, numbered claims with exact quotes, and open questions |
| New fields | The six that `frc50xez` defines: `Published` and `Publisher` on the record, `Speakers` and `Stake` in the findings header, `Basis` and `Goes stale with` on a claim |
| Old shape | A findings file whose claims have `Evidence offered` and no `Basis` |
| Quote check | `stages/02-parsing/quote-check/check_quotes.py`, which refuses a findings file with an unknown field or a quote it cannot find exactly once |
| Fresh reader | A second agent that rereads a whole source after parsing. Up to three run for each source |
| Vague claim | One that fails the test `frc50xez` adds: nobody can finish "if this is true, someone would…" with something specific |
| Scratch folder | The folder `roborepo scratch 1e5moj03` prints, outside this repository and the owner's storage |
| `<storage>` | The owner's content folder, outside this repository |

## Related plans

| Id | Title | What it does |
| --- | --- | --- |
| `frc50xez` | See how old, how independent and how well supported each claim is | Defines the new fields and uses them for new claims |
| `j7bymsx8` | See every notable tool the sources name | Adds a list of tools to each findings file |
| `ar2oc5nr` | Let well-supported, current claims decide what to explore | Makes ranking weigh claims by the new fields |
| `ix8i4hoe` | See how each recommendation was reached | Records ranking's reasoning and shows claims on the review page |
| `ayjubbfg` | Find out whether an automatic judge can catch claims that say more than their quotes | A trial that samples stored claims |
| `6jd0wyp9` | Find out whether a cheaper model can look for missed claims | Measured what a fresh reader costs. Merged on 2026-12-30 |

## Context

On 2026-12-30 the owner said: "we don't need to re-parse the claims necessarily, if we have a connection back to the source, just associate the claim with the source metadata if possible". `frc50xez` had recommended leaving stored claims alone, because parsing again is costly and renumbers claims that recommendations cite. This plan avoids both problems.

### Current state

Counted in the owner's storage on 2026-12-30, reading only:

| Fact | Count |
| --- | --- |
| Stored sources | 16, about 83,000 words |
| Findings files in the old shape | 18, with 352 claims and 575 quotes: 16 files and 312 claims in `programming`, and 2 files and 40 claims in `consulting`, a subject added that day |
| Quotes found in their stored source | All 575, so a script can find the words around any of them |
| Claims whose number is cited by a shortlist or recommendation | At least 78, counted by pattern |
| Files parsed more than once | None |

The connection the owner asks about exists. A findings file names its source on its `Source` line and sits in a folder with the same id, and the quote check refuses a file where the two differ. The record is at `<storage>/01-intake/sources/<id>/source.md`.

## Goals

- Every stored claim can be dated, traced to a speaker and weighed by its basis, in the same format as a new one.
- Numbers, claim wording, quotes, `Kind` and `Status` stay exactly as they are, so every citation still holds.
- Nothing is guessed. Where the source does not say, the file says so.
- The owner sees every change before it is made, and can undo it.
- Afterwards, no stored findings file is in the old shape.

## Non-goals

- Parsing again, looking for missed claims, or running fresh readers.
- Correcting a claim, a quote or a summary. A mistake noticed on the way is listed for the owner.
- Listing the tools a source names, which `j7bymsx8` does.
- Changing how ranking uses the fields, which `ar2oc5nr` does.
- Changing earlier shortlists, recommendations or check files.

## Proposed design

```mermaid
flowchart TD
  link[Script fetches dates and channels] -->|fills| decisions[Decisions, one file per source]
  rules[Script applies the fixed wording rules] -->|fills| decisions
  read[Agent judges what is left] -->|fills| decisions
  decisions -->|script builds from| staged[New copies in the scratch folder]
  staged -->|script checks, then writes| preview[Preview]
  preview -->|owner approves| backup[Backup in storage]
  backup -->|script then replaces| live[Stored files]
```

### 1. Date and channel: on the record, not on the claim

`Published` and `Publisher` are added to the 16 records, by the methods and forms in `frc50xez`. A script fetches both for the 15 videos. The one web page is filled in by hand. No claim repeats them. A copy on 352 claims could drift from the record and would tell a reader nothing more.

| Who needs it | How they get from a claim to the date |
| --- | --- |
| The owner, today | The review page lists every line of a record on the source's Record tab, so the new lines appear once the page is rebuilt |
| The owner, later | The claim view planned in `ix8i4hoe`, which can show them beside each claim |
| Ranking | The findings file's `Source` line, then that source's record. `ix8i4hoe` makes the record an input to ranking |
| The list of tools | `j7bymsx8` already plans to read both lines from the record |

### 2. Speakers and interests: once for each source

`Speakers` and `Stake` need some reading. The agent starts from what the findings file already says, such as a summary that names a sponsor, then reads three kinds of passage that the script prints:

- the first 300 words and the last 300;
- 40 words before and 60 after each word that signals an interest, such as "sponsor", "course", "cohort", "community", "open source", "co-founder", "our product" or "link";
- for a web page, the authors named in `page.html`, since `page.md` lost them.

A trial of these passages on 2026-12-30, with a word list a little shorter than this one, came to about 25,000 of the 83,000 words. It included every introduction and interest searched for except one: a video that sells a "cohort", which was not on the list then and is now. It also showed interests that the stored summaries leave out, such as a sponsor and a paid course. The search covered only the interests that came to mind, so the trial below tests the passages against a full reading.

One answer serves both subjects when two have parsed the same source. When a passage does not settle it, the agent reads on from there. If the text never says, it writes `not named` or `none stated`, as `frc50xez` defines.

### 3. Basis: from the wording already stored

`Basis` replaces the `Evidence offered` line in place, with one of the four words in front. The old wording stays after it, unchanged, so nothing recorded is lost:

```markdown
- Evidence offered: the speaker's own benchmark run
- Basis: measured; the speaker's own benchmark run
```

`none` is dropped only when it stands alone or is followed directly by `;`. So `none` becomes `asserted`, and `none; not tested` becomes `asserted; not tested`. Any other wording is kept whole: cutting the first word of `none measured` would reverse it.

The script sets the basis where the wording fits one of these patterns exactly, and leaves the rest to the agent. Counted with these patterns on 2026-12-30:

| Old wording | Claims | Basis | Set by |
| --- | --- | --- | --- |
| `none` alone, or starting with `none;` | 103 | `asserted` | Script |
| Starts with `credited to` or `cites`, without `none`, `in part` or the speaker's own use, logs, setup, experience or practice | 55 | `repeated` | Script |
| Starts with `the speaker's own` or `the guest's own`, then `use`, `setup`, `practice`, `experience`, `habit` or `routine`, without `credited` | 48 | `first-hand` | Script |
| Everything else, such as "the speaker's own logs", "a recorded demonstration" or "credited in part to…" | 146 | Depends | Agent, from the claim, its quotes and 60 words on each side of each quote |

The agent reads every claim anyway for the next two parts. Where the script's word does not fit the claim or its quotes, the agent's word replaces it, and the preview marks the change. Two to look at: `yt-oUxt3qG3QvE` claim 6 says `none`, though its quote mentions evals the team runs, and `yt-XUOJmBQdM5E` claim 4 is a prediction backed only by the speaker's own setup.

**When the text does not settle it,** write the weakest word that the text supports, and say what is missing: `first-hand; the speaker's own runs; no measurement shown`. A stronger word needs words in the source that show it. `asserted` is the floor, so no fifth word is needed.

### 4. What would make a claim out of date

The claim and its quotes are enough to judge `Goes stale with`, so no more text is read. The line is added when a new model, version, price or default could make the claim wrong. A dated measurement that only names a model gets no line: `ar2oc5nr` already draws that distinction.

When the agent is not sure, the claim gets no line and goes on a "Not sure" list in the preview, with the line it would have. The owner decides those. This matters because a file with `Basis` and no such line reads as "judged not to need one".

### 5. Vague claims: listed, never dropped by default

While reading each claim, the agent applies the "someone would…" test, with the subject file's `## What it covers` beside it. Each claim that fails goes on a list: its number, the claim, why nothing follows from it, and whether a recommendation, shortlist or research answer cites it. Trial, check and reasoning files do not count: a reasoning file names every claim. `yt-VLonoD9m4VY` claim 13 must be on it.

| Choice for each claim | What happens |
| --- | --- |
| Keep (the default when the owner does not answer) | The claim stays, with its new fields |
| Drop, offered only when no recommendation, shortlist or research answer cites it | The claim is removed in a separate step after the fields are in place. Its number is never reused, as the findings rules already say, and `update_index.py` corrects the count in `INDEX.md` |

A cited claim stays, because the recommendation that rests on it repeats its number and wording. Rewording is not offered: it would break the same link.

### What the script does and what the agent judges

| Script | Agent | Owner |
| --- | --- | --- |
| Fetches dates and channels | Fills in the web page's date and publisher | Approves the records |
| Sets each basis that fixed wording settles | Chooses the other bases, and names speakers and stakes with the words each comes from | Approves the findings |
| Finds passages, builds and checks the copies, writes the preview, backs up and replaces | Marks what can go stale, lists vague claims | Decides the "Not sure" and vague lists |

The script stays in the scratch folder with its tests. It runs once, on one person's files, so it is not added to the repository. It uses `records.py` to write whole files, and `check_quotes.py` to read and find quotes.

Each updated findings file gains one more header line, after `Procedure`, so that nobody mistakes the new fields for part of the first reading:

```markdown
- Updated: 2027-01-08, by a script and <model name>; Speakers, Stake, Basis and Goes stale with added without parsing again
```

### Safety

1. **Build apart.** New copies are built in the scratch folder. Storage is only read.
2. **Check that only the intended lines changed.** The script takes each new copy, removes the added lines, puts back each old `Evidence offered` line, and compares the result with the stored file. They must match byte for byte. The same is done for the records. Each new `Basis` must also hold its old wording, less a `none` that the rule above drops.
3. **Check the format.** Every new findings file passes the quote check, without `--older`.
4. **Preview.** For each source: the two record lines; `Speakers` and `Stake` with the words they came from; how many claims got each basis; every `Goes stale with` line; every basis the agent chose or changed, then those the script set, grouped by pattern. Then the "Not sure" and vague lists, and a full comparison of every changed line. The owner gives one yes for the records and one for the findings.
5. **Look for changes.** The script stops, before it writes anything in storage, if a stored file differs from the one the preview was built from, such as after a correction in another session. Build and preview that file again.
6. **Back up and replace.** Each step copies the files it will change to a folder of its own: `<storage>/backups/<date>-records/`, `<date>-findings/` or `<date>-dropped-claims/`. The script refuses a backup folder that already exists. The extra level matters: a folder directly inside storage that holds an `01-intake/` stops the review page from being built. Dropping claims also backs up `INDEX.md`. Backups stay until the owner removes them. Then the script replaces the files.
7. **Check again.** Repeat steps 2 and 3 on storage against the backup, confirm that no other file changed except `INDEX.md` when claims were dropped, and rebuild the review page.

**To undo,** copy the files back from the backup, leaving out any that were changed again since. After the pull request has merged, restored findings also need `--older` back in the quote check.

**Keep clear of the judge trial.** `ayjubbfg` checks that no findings file changed while it runs. Do not replace findings during it, and do not start it partway through this update.

### How much reading this takes

| | This plan | Parsing all 16 again |
| --- | --- | --- |
| Stored source text read | At most about 48,000 words: 25,000 of passages and 23,000 around quotes | 83,000 words by the parser, then again by each fresh reader |
| Findings read | About 31,000 words | The new findings, by each fresh reader |
| Fresh readers | None | Up to 48, at 87,000 to 104,000 tokens each: 4.2 to 5 million tokens |
| Trial on top | About 15,000 words, three sources read whole | None planned |
| Price, by list price | About $5, estimated from the cost of a reader, not measured | About $29 for 48 readers at the $0.60 measured in `6jd0wyp9`, before the parsing itself |
| Claim numbers | Kept | Start again at 1 |

The update runs in about four sessions, with about four sources in each, on the model that parses.

## How this fits the other plans

None of these plans was edited. The owner approves the changes below, and then `/plan-write` makes them.

### `frc50xez`: the new fields

This plan takes over everything it says about stored content, so `frc50xez` changes no stored file. **`--older` is needed until this plan has run, and not afterwards.** It lets the owner correct an old file in between, so `frc50xez` still builds it. This plan removes it, with the rule for older files.

| Where in `frc50xez` | Change |
| --- | --- |
| Summary, Non-goals, "What happens to stored content" | Stored records and claims are updated by this plan. Nothing stored changes under that one |
| Post-merge checks | Remove the step that adds two lines to the 16 records |
| "What scripts check" and "Older files keep their own shape" | Say that `--older` and its rule are temporary, and that this plan removes them |
| "Claims that can go out of date" | Add that a dated measurement that only names a model gets no line, so that parsing, this plan and ranking share one test |
| "Basis replaces Evidence offered" | Add the rule for an unsettled basis: the weakest word the text supports, and what is missing |
| "What this gives the ranking plan" | Both shapes exist only until this plan has run |
| Validation, "Stored content" | Check every findings file that an index names, now 18 in two subjects, not 16 |
| Documentation impact | Its decision record no longer says that stored claims stay as they are |
| Open questions | The first two are settled: the records get their lines, and the stored claims are updated here |
| Frontmatter | Add this plan to `related` |

### `j7bymsx8`: every tool the sources name

One reading could serve both. Its reading must cover all 83,000 words, because claims leave tools out, and a full reading would also answer everything this plan reads passages for.

| | Separate (recommended) | One shared reading |
| --- | --- | --- |
| Source text read, both plans together | About 131,000 words | About 83,000 words |
| Saved | Nothing | About 48,000 words, probably under $1, and one owner approval |
| Waits for | `frc50xez` | `j7bymsx8` as well, and so would `ar2oc5nr` |
| If one goes wrong | The other is unaffected | Both changes to the same files are undone |

The saving is small, and sharing would hold up the claims behind the list of tools. Changes to `j7bymsx8`:

| Where in `j7bymsx8` | Change |
| --- | --- |
| "Sources already parsed" | Replace "`frc50xez` leaves stored findings as they are" with a pointer to this plan. Use the same backup, preview and check that only the intended lines changed |
| The same section | While reading each source whole, list for the owner any `Speakers`, `Stake` or `Basis` that the text contradicts |
| "Where this meets the other plans" | Remove the mention of `--older`, if this plan finishes first |
| `next_action`, Context, "Sources already parsed", Acceptance and Open questions | They say 16 sources. That is right for sources, but there are 18 findings files, in two subjects |
| Frontmatter | Add this plan to `related` |

### `ar2oc5nr`: weighing claims

**Judging older claims during ranking is no longer needed.** Each claim is judged once here, with the owner looking on, instead of again in every run.

| Where in `ar2oc5nr` | Change |
| --- | --- |
| "Claims stored before these fields" | Replace it with one rule: when a findings file has no `Basis`, count its claims as `Only said` and name the file in the report |
| `judged here`, in the design and the validation cases | Remove. The case for a stored claim with no `Basis` becomes a case for the rule above |
| Frontmatter | Add this plan to `depends_on`, and name it in `next_action` |

### `ix8i4hoe`: how recommendations were reached

Optional: its claim view shows `Published`, `Publisher`, `Speakers` and `Stake` beside each claim. If it is built after this plan, its page need not show the old shape. Add this plan to its `related`.

## Implementation plan

- [ ] Confirm that `frc50xez` has merged with the fields and values used here, and count again the findings files, in every subject, that have no `Basis`, and the records that have no `Published` or `Publisher`. The counts here are from 2026-12-30
- [ ] Write the script and its tests in the scratch folder
- [ ] Copy storage to the scratch folder, run the trial below on the copy, and correct the rules where it goes wrong
- [ ] Fetch `Published` and `Publisher` for every record without them, then show the owner the lines
- [ ] With their yes, back up and update the records, and rebuild the review page
- [ ] Decide the fields for the other sources, build the copies and run every check
- [ ] Show the owner the findings preview, and settle the "Not sure" list
- [ ] With their yes, back up and update the findings files, then check storage again
- [ ] Go through the vague claims with the owner, and drop the ones they choose, with the same preview, backup and checks
- [ ] Remove `--older` from `check_quotes.py` with its tests, and the rule for older files from `stages/02-parsing/references/cases.md`, once no stored file is in the old shape. If the owner kept any file as it was, leave both and say so
- [ ] Make the changes under Documentation impact, and open the pull request. It holds no claim, quote or stored text

## Validation

### The script

| Case | Expected |
| --- | --- |
| A file with every old wording in the Basis table | The new file has the right lines, and undoing them gives the old file byte for byte |
| A decision that would change a claim, quote, number, `Kind` or `Status` | Refused |
| A claim with no decision, or a decision for a claim that is not there | Refused, naming it |
| `cites … for compression; none for the simpler approach…` and `credited in part to …` | Left to the agent |
| `none measured`, `none for clients; …` and `none beyond the speaker's own runs` | Kept whole, and left to the agent |
| A basis that is not one of the four words, or that loses old wording | Refused, naming the claim |
| A stored file changed after the preview | Nothing is backed up or replaced, and a retry the same day works |
| Running it again after it finished | Nothing changes, and it says so |
| A backup in place | The review page still builds, and the same subjects are found |

### Trial

It uses a copy of storage and the three sources that `frc50xez` uses for its own trial, with 51 claims in `programming`. One session follows this plan's short reading. A second session, which does not see the first's answers, reads each source whole and fills in the same fields.

| Source | Expected |
| --- | --- |
| `yt-VLonoD9m4VY` | Both speakers are named, and `Stake` names the programming language one of them makes. Claim 13 is on the vague list |
| `yt-H2nWsau3ItE` | Claim 13, which gives a tool's default limit, has `Goes stale with` |
| `yt-pz74r-4dGfQ` | `Speakers` names the speaker, not the channel, and `Stake` names the employer's product |

The short reading is good enough when `Speakers` and `Stake` say the same in both, at most 5 of the 51 bases differ, those the script set included, and at most 5 claims differ on `Goes stale with`. The owner sees every difference. These sources hold few of the script's patterns, so the second session also judges 20 claims from the others whose basis the script set, spread over the three patterns. At most 2 may differ; otherwise the pattern at fault goes to the agent. If a difference comes from text the first session did not read, read the remaining sources whole: about 30,000 more words. If it comes from an unclear rule, correct the rule and try once more.

### On the owner's storage

- Every check under Safety passes, before and after the files are replaced.
- For every claim that a recommendation file cites, the number, wording and quote still match the findings file.
- The owner opens three claims of their choice and can say how old each is, who said it and what it rests on.

### In the repository

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

## Documentation impact

| File | Update |
| --- | --- |
| `stages/02-parsing/references/findings.md` | Add the optional `Updated` line, and remove the line describing the older field |
| `stages/02-parsing/references/cases.md` | Remove the rule for older files, in the three sections `frc50xez` puts it in |
| `docs/adr/` | One new record: stored claims were given the new fields from their own wording instead of being parsed again, and dates stay on the source's record |
| `CHANGELOG.md` | One line under Removed for `--older`, saying that findings in the old shape no longer pass the quote check |
| `README.md`, `GOALS.md`, root `AGENTS.md`, `docs/workflow.html` | None: no stage or action is added |

## Risks

| Risk | What limits it |
| --- | --- |
| The old wording was wrong, and the new basis repeats the mistake | The trial compares it with a full reading. The old wording stays visible beside the new word |
| An interest is mentioned outside the passages | The trial tests this, and the later full reading for `j7bymsx8` lists contradictions |
| A preview of 352 claims is too long to read | It opens with what needs a decision and what the agent chose or changed, and the full comparison comes last |
| Too many claims are marked as able to go stale, so ranking sets them aside | The preview lists every one with its line. About 62 of the first 312 name a model, product, benchmark or default |
| Someone else using this repository has findings in the old shape | The changelog says what changed. They can parse a source again, or keep using the earlier version |

## Open questions

| Question | Recommendation |
| --- | --- |
| What should happen to vague claims? | Drop the ones you pick from the list, and only where nothing cites them. Keeping them all is safe too: ranking can pass over them |
| Should the 40 `consulting` claims be updated too? They were stored after the request was written | Yes. Both of their sources are being read anyway, and `--older` could not be removed without them |
| Should this share one reading with the list of tools (`j7bymsx8`)? | No. It would save little, and hold up the claims |
| Should each source be read whole instead of in passages? | No. It would be simpler and catch more, for about 35,000 more words and probably under $1, but it is closer to the rereading the owner wanted to avoid. The trial shows whether it is needed |
| May the changes listed for the other plans be made? | Yes, before `frc50xez` is promoted, so that it is not built with steps this plan takes over |

## Decision log

- 2026-12-30: The owner asked for stored claims to be updated without parsing again, using their link to the source where possible.
- 2026-12-30: The owner chose a script for everything predictable and an LLM for the rest, over a script alone. A script alone would leave speakers, interests, staleness and vague claims blank.
- 2026-12-30: Dates and channels stay on the source's record, because every claim already leads there.
- 2026-12-30: The old evidence wording is kept inside `Basis`, so that the change loses nothing and can be undone by a script.
- 2026-12-30: An unsettled basis takes the weakest word the text supports, instead of a fifth word that every later stage would have to handle.
- 2026-12-30: The records are updated here and not by `frc50xez`, so that every change to stored content has one backup and one set of checks.
- 2026-12-30: The script is not added to the repository, because it runs once.
- 2026-12-30: Short passages were chosen over reading every source whole, which is simpler but reads much more of the text. The trial decides whether that holds.
