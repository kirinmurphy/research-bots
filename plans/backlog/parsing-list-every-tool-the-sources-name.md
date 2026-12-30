---
id: j7bymsx8
next_action: Wait for "See how old, how independent and how well supported each claim is" (frc50xez), and preferably for the update of stored claims (1e5moj03), because they give the list its dates and channel names for new and stored sources; then run /plan-promote on this plan.
blocked_by: []
depends_on: [6jd0wyp9]
related: [frc50xez, 1e5moj03, ix8i4hoe, ar2oc5nr]
reviewed_commit: e134127d2b908341638b6a33e147365fff20e83c
worktree:
---

# See every notable tool the sources name

## Summary

The owner built research-bots to decide which new tools, protocols and conventions to try. Ranking only suggests what fits one of their projects, so a tool that fits none is easy to lose. This plan adds one list, "Tools seen", with every notable tool the sources name, whether or not a project needs it: what it does, who recommends or criticizes it, and how recent that is. Parsing notes the tools while it reads a source, and a script builds the list from those notes.

## Terms

| Term | Meaning here |
| --- | --- |
| Tool | A named tool, protocol or convention that someone could start using. An AI model is not one: findings already hold claims about models, and they change every few months |
| Notable | The source says what the tool does, or what the speaker thinks of it. A name in passing is not enough |
| Findings file | What parsing writes for one source: a summary, numbered claims with exact quotes, and open questions |
| Claim | One thing a source says, with its quote |
| `<subject folder>` | One research subject's folder in the owner's storage, outside this repository. `setup/AGENTS.md` says how to find it |

## Context

The owner decided on 2026-12-30 that every notable tool is listed, even when no project needs it, and apart from the ranked suggestions.

Checked that day in the `programming` subject, which has 16 sources:

- Ranking puts a topic that would change nothing in a project in one line under `## No match`. Some tools share a line, and others, such as the coding agent Pi and Warp's Skill Doctor, have none.
- **Claims alone would miss tools.** Parsing takes about 10 to 20 claims from a source, chosen for what they say, not for the tools they name. `yt-yeigEJPhag0` offers Arize Phoenix, Langfuse, LangSmith and Braintrust for storing and judging what an AI app did. `yt-dS7kaP64V_4` builds its whole method on Linear. No claim names any of the five.

So the tools have to be noted while the source is read. A list made later from claims could not find them.

## Goals

- The owner can skim one list of every notable tool and see what is new, praised or criticized.
- Every entry leads back to words in a stored source.
- The list stays current by itself: a source parsed, parsed again or rejected changes it.

## Non-goals

- Ranking tools, or checking online whether what a source says is still true.
- Saying which tools the owner's projects already use.
- Turning a listed tool into a suggestion. A suggestion still needs a project and at least one claim. If the owner wants a tool considered that no claim mentions, they ask for that claim to be added to the findings, which parsing already allows.
- Adding publication date, speaker or channel to a source. "See how old, how independent and how well supported each claim is" (`frc50xez`) does that for new sources, and "See how old and how well supported every stored claim is, without parsing the sources again" (`1e5moj03`) for the ones already stored.

## Proposed design

```mermaid
flowchart LR
  source[Stored source] -->|is read by| parsing[Parsing]
  parsing -->|notes tools in| findings[Findings file]
  findings -->|is collected by a script into| list[TOOLS.md]
  list -->|names what is new to| report[Ranking's report]
```

### What parsing notes

A new section, `## Tools named`, between the claims and the open questions of a findings file. This example is invented:

```markdown
## Tools named

- Tool: QueueKit
  - Job: background jobs
  - Does: runs jobs from a Postgres table, on your own server
  - View: recommends
  - Quote: "If you want this ready made, I would pick QueueKit, and you host it yourself."
```

| Field | Rule |
| --- | --- |
| `Tool` | Its usual name. When `TOOLS.md` already lists the tool, copy the name from there, so that one tool does not become two |
| `Job` | What someone would use it for, in one to three words. Use a job `TOOLS.md` already has when one fits |
| `Does` | At most about 15 words, and no more than the source says |
| `View` | `recommends`, `criticizes`, `both` or `describes`. It is `recommends` only when the speaker tells others to use the tool or says they prefer it |
| `Stake` | Only when the speaker sells, makes or is sponsored by the tool: which of these |
| `Quote` | One quote, by the same rules as a claim's. Two when the view is `both`: one that recommends and one that criticizes |

No tool is taken from a sponsor segment, but the segment is read for `Stake`. With no notable tool, the section says `None.`

The quote check also checks these quotes. Without that, the list would be the one part of the findings that cannot be trusted back to its source. The fresh reader who looks for missed claims does not look for missed tools: a missed tool costs little, and each addition could start another pass.

### The list

`<subject folder>/02-parsing/TOOLS.md`, beside the index of findings. A new script, `stages/02-parsing/index/build_tools.py`, writes it whole from the findings files the index names. It runs wherever the index is updated, so a rejected source drops out and a source parsed again is replaced. Nobody edits the list.

```markdown
# Tools seen

3 tools from 4 sources. Tools not noted yet in: web-invented-old.

## Background jobs

| Tool | What it does | Recommended by | Criticized by | Newest |
| --- | --- | --- | --- | --- |
| QueueKit | Runs jobs from a Postgres table, on your own server | [Small Team Talks](findings/yt-INVENTEDvid/findings.md), 2027-01-04 | none | 2027-01-04 |
| OldQueue | Hosted queue | [Backend Weekly](findings/web-invented-page/findings.md), 2026-03-02 | [Small Team Talks](findings/yt-INVENTEDvid/findings.md), 2027-01-04 | 2027-01-04 |

## Label printing

| Tool | What it does | Recommended by | Criticized by | Newest |
| --- | --- | --- | --- | --- |
| PrintBridge | Sends labels from a browser to a printer | none; 1 describes it | none | 2026-11-20 |
```

What keeps it easy to skim as sources grow:

- One row for each tool, however many sources name it.
- One table for each job. The job with the newest mention comes first, and so does the newest tool in it.
- At most the two newest names in a cell, then `and 3 more`. The findings files hold the rest.
- A source with the view `both` is in both cells. One that only describes the tool is counted in `Recommended by`, as `1 describes it`.
- `What it does` comes from the newest source that says it.

A name in a cell links to its findings file, and is followed by `(has a stake)` when the notes say so. The name and date come from the `Publisher` and `Published` lines on a source's record, which `frc50xez` adds for new sources and `1e5moj03` for stored ones. Where a line is missing, the script uses the source's title, and the day of parsing written as `parsed 2026-12-25`. That day says when the owner took it in, not how old the advice is, which is why it is marked. Mentions with a publication date sort before those without.

### What ranking does with it

Ranking reads the list and does not change it:

- Its report names the tools that are new since the shortlist before, in one line, with the path of the list.
- `## No match` keeps its lines, since each holds claims. A tool that no claim mentions is on this list only.

New means that no source naming the tool was read by an earlier run, going by the source's id. The ` (new)` mark in the list of sources read is not enough, because a source parsed again gets it too.

### Sources already parsed

The 16 stored sources have 18 findings files, in two subjects, and none has a `## Tools named` section. The owner agreed on 2026-12-30 to add it to each of them, reading each source whole once more, about 83,000 words in all, with no fresh reader. No claim changes.

This is a reading of its own. `1e5moj03` updates the claims in the same files, but reads only short passages, and claims leave tools out.

- Use that plan's safety steps: build the new files apart, check that only the new section was added, show the owner a preview, back up, then replace.
- Do not run while that plan is replacing the same files, or during the trial in `ayjubbfg`, which checks that no findings file changed.
- While reading, list for the owner any `Speakers`, `Stake` or `Basis` that the text contradicts, in files that have them.

Until a source has the section, the top of the list names it. It never looks like a source with no tools.

### Where this meets the other plans

| Plan | How they meet |
| --- | --- |
| "Find out whether a cheaper model can look for missed claims, and use it if it can" (`6jd0wyp9`), completed 2026-12-30 | This plan waited for its test. It changed no parsing procedure |
| "See how old, how independent and how well supported each claim is" (`frc50xez`) | It gives the list its dates and channel names for new sources; this plan works without it, less well. Both change the findings format and the quote check, so whichever is built second keeps both changes. While that plan's temporary `--older` option exists, the new section is checked the same way with and without it |
| "See how old and how well supported every stored claim is, without parsing the sources again" (`1e5moj03`) | It gives the list its dates and channel names for the sources already stored, so it should come first. If the list is built before it, build each `TOOLS.md` again once it has updated the records. It also updates the claims in the same stored files, in a separate run, and removes `--older` when it is done |
| "See how each recommendation was reached, from source to decision" (`ix8i4hoe`) | It makes the review page cover every stage. Whichever of the two is built second gives the page a view of this list, where the rows can be filtered by job and by view |

## Implementation plan

- [ ] Add the section, its fields and the invented example to `stages/02-parsing/references/findings.md`
- [ ] Extend `stages/02-parsing/quote-check/check_quotes.py` to check the section's fields and quotes, with tests. A findings file without the section still passes
- [ ] Write `stages/02-parsing/index/build_tools.py` with tests
- [ ] Update `stages/02-parsing/CONTEXT.md`: note tools in step 5, read `TOOLS.md` for its names and jobs, run the script after the index in step 8 and after a rejection, and name the file under Outputs. The contract is six words under its 2,000-word guideline, so move at least as many words out as go in
- [ ] Update `stages/03-ranking/CONTEXT.md` (Inputs, the report) and `stages/03-ranking/references/shortlist.md` (No match says where such tools are)
- [ ] Add a row to the root map: look through the tools the sources name
- [ ] Add the section to the findings already stored, as "Sources already parsed" says, once the owner has approved the preview, and build each subject's list
- [ ] If the review page already covers every stage, add the view of this list
- [ ] Make the changes under Documentation impact

## Validation

`python3 scripts/run_tests.py`, `uvx ruff@0.17.8 check` and `python3 scripts/check_repo.py` pass.

| Area | Cases |
| --- | --- |
| Quote check | A tool's quote that is missing from the source fails, as does one found twice. A misspelled field is reported. The view `both` with one quote fails. `None.` passes. No section passes |
| The list | Two sources naming one tool give one row, whatever the capital letters. A third name in a cell becomes `and 1 more`. A rejected source's tools go. A source parsed again counts once, from the file the index names. A source without the section is named at the top. Running it twice changes nothing |
| Odd content | A `\|` in a name or description does not break the table. An unreadable findings file is named, and the old list is kept |

**On real sources.** Copy the owner's storage to a scratch folder, and have a fresh session note the tools in these three without being told what they hold:

| Source | Must be listed |
| --- | --- |
| `yt-yeigEJPhag0` | Arize Phoenix, Langfuse, LangSmith and Braintrust |
| `yt-dS7kaP64V_4` | Linear |
| `yt-VsPfCtHwNQQ` | Open Code Review as recommended. PR Agent as `both`: the speaker now prefers the other tool, and still says PR Agent is worth a look. `yt-gEJ26rECifc`, noted as well, recommends PR Agent |

**Acceptance.** The owner skims the list built from all 16 sources in about two minutes, and can name a tool they want to look into and one that a source warns about.

## Documentation impact

| File | Change |
| --- | --- |
| `docs/adr/` | One record: parsing notes the tools a source names, and a script collects them into a list for each subject. It adds to what 0016 says a findings file holds |
| `GOALS.md` | Stage 2 also notes the tools a source names |
| `AGENTS.md` | One new row, as above |
| `README.md` | Mentions the list where it says what the owner gets |
| `docs/workflow.html` | Shows the list beside parsing |
| `CHANGELOG.md` | Lines under Added and Changed |

## Risks

| Risk | What limits it |
| --- | --- |
| The list fills with names nobody would try | The source must say what the tool does or what the speaker thinks of it. The acceptance check asks the owner |
| One tool appears under two names, or one job under two headings | Parsing reads the list first and copies the names there. The owner can ask for a correction to a findings file |
| Praise from someone paid for it looks like advice | The `Stake` field says so, and the list shows it. When the advice comes only from a sponsor segment, it is skipped |

## Open questions

None.

## Decision Log

Settled with the owner on 2026-12-30:

| Decision | Choice |
| --- | --- |
| What is listed | Every notable tool, protocol or convention, even when no project needs it |
| Where it shows | Apart from the ranked suggestions |
| Findings already stored | They get the section too, in a separate full reading of the sources |

Chosen while writing, open to change:

| Decision | Reason | Alternative |
| --- | --- | --- |
| Parsing notes the tools | It is the only stage that reads the whole source, and claims leave tools out | Ranking collects them from claims, which misses at least the five named in Context |
| A script writes the list | It cannot drift from the findings, and costs no reading | An agent keeps a list by hand in every ranking run |
| Models are left out | They would crowd the list, and claims cover them | List them under a job of their own |
| A plan of its own | It changes parsing, and is useful before ranking changes at all | Part of `ix8i4hoe`, which is already large |
