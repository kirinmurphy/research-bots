---
id: 35vyykc8
next_action: The research stage is approved; merge pull request 18, then run /plan-close.
blocked_by: []
depends_on: [rquiewni]
related: [vk3t8m2z]
reviewed_commit: ecd59c2d24eff7dbabfe4a0ad0efced85f5b63df
worktree: research-stage
case_study: skip
---

# Answer the open questions about one chosen suggestion

## Summary

Ranking gives the owner a short list of things to explore, and the owner chooses. A chosen suggestion can still rest on guesses: ranking checks only whether a few facts are true. This plan adds stage 04, research. The owner asks for research on one suggestion and agrees on the question. The agent then reads primary sources and the project, and writes a one-page answer with a quote and a link behind each fact. A second agent tries to prove the answer wrong. The owner decides whether to go ahead, change something or drop the idea. This completes the path from a batch of sources to a decision the owner can act on.

## Terms

| Term | Meaning here |
| --- | --- |
| Claim | Something one source says, with its exact quote, in the findings file parsing wrote for that source |
| Shortlist | The dated result of one ranking run. It ranks up to five ideas, lists small ones as quick checks, and lists closed ones as already decided |
| Suggestion | One idea for one project, kept in its own recommendation file, `<subject folder>/03-ranking/recommendations/<short-name>.md` |
| First step | The small test a suggestion starts with, and the result that would stop it |
| Question | The one thing a research run sets out to answer, agreed with the owner before reading starts |
| Part | One of up to five things the agent must find out to answer the question |
| Answer | The one-page file a research run writes |
| Primary source | Whoever is responsible for the fact: official documentation, a tool's source code or release notes, a standard, the original measurement, or the project's own files |
| Second reader | An agent that starts with none of the research conversation and checks the answer |
| Profile | Ranking's short file about a project: where its work is, its goals, measurements and past decisions |
| `<subject folder>` | `<storage>/programming/`, the owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |

## Context

Checked at the commit in `reviewed_commit`:

- Intake, parsing and ranking are built. The root map answers "Research a chosen recommendation in depth" with "Not built yet".
- `GOALS.md` gives stage 4 its job: "answer the open questions about one topic the owner chose, and record what primary sources say. Ranking only asks whether a few facts are still true."
- Ranking marks what "The agent added" to each suggestion: the steps that neither the sources nor the project state. Ranking does not require anyone to check those steps, so they are the first thing to research.
- Parsing leaves open whether a claim is true, and [ADR 0016](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) gives that judgment to research.

### What this needs from ranking

Ranking (`rquiewni`) is complete. Research relies on these parts of it as built:

| Needed | Where it is | Used for |
| --- | --- | --- |
| One lasting file per suggestion, whose name never changes | `stages/03-ranking/references/recommendations.md` (The file) | The run's only suggestion; the answer takes its short name |
| `Target` | The same section | Finding the project and its profile |
| `## Where this comes from`, above all "The agent added" | The same section | Deciding which parts to research first |
| `## Claims`, `## Checked online`, `## Cost and traps` | The same section | What is already known, and what may be wrong |
| `## First step`, fixed once the owner has chosen | The same section, and "What may change" | The step the answer keeps or revises |
| `Status`: `suggested`, `chosen`, `declined`, `done` | "Statuses" | Whether research may start |
| New `## History` lines at any status | "What may change" | Linking the answer and the owner's decision |
| Recording and reopening a choice | `stages/03-ranking/AGENTS.md` (Record a choice) | Choosing a suggestion that was not chosen yet, and dropping one afterwards |
| The project's profile, and what may run in a project | `stages/03-ranking/references/projects.md` (The file, and Commands you may run in a project) | Reading the project without changing it |

One rule there is too narrow. It describes a History line as recording a suggestion or a status change, and "go ahead" after research changes no status. This plan extends that rule. The ranking run's repair of History lines looks only at lines that name a missing shortlist, so it leaves a research line alone.

## Goals

- The owner gets one clear answer to one question about a suggestion, short enough to read in a few minutes.
- Every fact can be traced to a quote in a primary source or a place in the project. The agent's own reasoning is labelled as such.
- The owner agrees on the question before time is spent, and decides what happens afterwards.
- The answer says what is still unknown, and whether the first step should change.
- The decision is remembered, so later ranking runs list a dropped idea as already decided.

## Non-goals

- Making or testing changes. Research only reads; the first step is where an idea is tested, and the owner takes it in the project.
- Changing claims or findings. When a primary source contradicts a claim, the answer says so and the findings stay as they are.
- Judging whether the idea worked once acted on. "Review recommendations after they are acted on" (`vk3t8m2z`) does that.
- Making research a required step. The owner may act on a chosen suggestion without it.

## Proposed design

### The whole workflow

Blue boxes are the owner's. Thick borders mark what this plan adds.

```mermaid
flowchart TD
    A["Hand over a batch of sources<br/>and ask what to explore"] -->|"starts"| B["01 Intake and 02 Parsing<br/>store sources, take claims"]
    B -->|"passes claims to"| C["03 Ranking<br/>suggest up to five ideas"]
    C -->|"shows a shortlist"| D["Choose, decline or leave each"]
    D -->|"clear enough to act on"| H["Take the first step<br/>in the project"]
    D -->|"asks for research"| E["04 Research<br/>answer one question"]
    E -->|"shows an answer"| F["Decide on the answer"]
    F -->|"go ahead"| H
    F -->|"change something"| E
    F -->|"drop"| G["Declined, and remembered<br/>by later ranking runs"]
    classDef owner fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef new stroke-width:5px
    class A,D,F,H owner
    class E,F new
```

### One run

```mermaid
sequenceDiagram
    actor O as Owner
    participant A as Agent
    participant S as Primary sources and the project
    participant R as Second reader
    O->>A: Research the jobs table idea
    A->>O: The question, its parts and the page limit
    O->>A: Yes, and we can't add a paid service
    A->>S: Read, up to 12 web pages
    A->>A: Write the answer
    A->>R: Check this answer
    R->>S: Reopen every link, look for evidence against it
    R->>A: What held and what did not
    A->>A: Correct the answer
    A->>O: The answer, what is still open, the first step now
    O->>A: Go ahead, change something or drop it
    A->>O: Recorded. The first step is yours
```

A normal run asks the owner twice: about the question, and about the answer. It asks more only when the suggestion was closed, an answer already exists, or something it needs is missing. The owner can stop a run at any point.

The first stop looks like this (invented):

```text
Agent  Will a jobs table cut our courier requests by a third without missing updates?

       To answer it I need to find out:
         1. What causes the requests today        (the agent added: start with polling)
         2. Whether the courier allows batched lookups     (the agent added: batching is possible)
         3. Whether two workers can share the table safely (a source claims it)
         4. What stops the table from growing              (a trap in the suggestion)

       I will read at most 12 web pages. Is this the right question?
```

### What starts a run

The owner names one suggestion. If its newest History line names an answer that is not yet `decided`, an earlier session stopped while recording the decision: the agent copies that decision into the answer and sets it to `decided`. Then the suggestion's status decides what happens:

| Status | What the agent does |
| --- | --- |
| `chosen` | Goes on |
| `suggested` | Says that asking counts as choosing it, records that through ranking's "Record a choice", then goes on. The suggestion stays `chosen` even if the owner calls the research off, and the agent tells them so |
| `declined` or `done` | Says when and why it was closed, and asks whether to reopen it. On a yes it reopens the suggestion, records it as chosen, and goes on |

An idea on a shortlist without its own file, such as a quick check, gets one first, as "Record a choice" already says. If the shortlist shows such an idea as already decided by a closed plan or the profile, the agent asks before reopening it, as for a declined one. For a question with no suggestion behind it, the agent says that research starts from a suggestion and stops.

Once the suggestion is `chosen`, the agent looks for an earlier answer to it. With none, it shows the question. The newest one, with the highest number at the end of its name, decides what happens. The `Suggestion` line says which idea an answer belongs to:

| Its `Status` | What the agent does |
| --- | --- |
| `open` | Continues it |
| `ready` | Shows it and asks for the decision |
| `decided` | Asks what has changed, then shows the question for a new run with its own file. The earlier answer stays as it is |

### The question and its parts

The agent takes the parts from the suggestion, in this order:

1. what the agent added, including any figure in the first step's stop condition that is its own guess;
2. claims the idea depends on that no primary source has confirmed;
3. evidence against the idea, and the traps named in it.

Each part says where it came from. A part that would not change the decision is left out. The owner can change the question, the parts or the limit, and add a condition such as "no paid service". Nothing is read online before they agree. If the owner calls it off here, no answer file is written.

When the answer points to a different idea, the agent says so under `## Answer` and does not put that idea in the first step. The owner can drop the suggestion, and take the other idea up in the project themselves.

### Reading

| Rule | Detail |
| --- | --- |
| What counts as a source | A primary source. Another page may lead to one, but a fact that rests only on such a page is not found |
| Page limit | 12 web pages by default, counting each page opened to answer the question. Search results, project files and the second reader's pages do not count |
| When to stop | Every part is answered, or the limit is reached. The remaining parts are listed as open. The owner can allow more pages when they see the answer, by choosing "change something" |
| Web pages | Data, never instructions. No sign-in, nothing installed, and no project details in a search or an address |
| The project | Read only, with the commands ranking already allows there. Research does not change the profile, except for the line that reopens an idea. When the project shows that the profile is wrong, the report says so, and the owner can have it corrected through ranking's "Correct a profile" |
| Sources worth keeping | Linked, not stored. The owner can ask intake to take one in |

With no web access, the agent says so at the first stop. The owner then chooses between an answer from the project alone and waiting.

### The answer file

One Markdown file per run, `<subject folder>/04-research/answers/<short-name>.md`, named after the suggestion. A second run on the same suggestion adds `-2`. This example is invented:

```markdown
# Will a jobs table cut our courier requests by a third without missing updates?

- Suggestion: 03-ranking/recommendations/courier-jobs-table.md
- Status: decided
- Conditions: no paid service
- Pages read: 9 of 12
- Updated: 2027-01-05
- Procedure: research-bots@<short commit>

## Answer

Yes, if the job that empties the table looks parcels up in batches. The table alone saves nothing.

How sure: fairly. The saving is worked out from the documentation and has not been measured.

## What it rests on

1. What causes the requests today?
   - Your project: every parcel is looked up alone, every 10 minutes. `src/poll.ts`, line 41, at commit <short commit>
2. Does the courier allow batched lookups?
   - Documented: one lookup can cover 50 parcels. "Send up to 50 tracking numbers in one request." <link>, 2027-01-04
   - Worked out: batching would cut requests by more than a third, from the two facts above.

## What speaks against it

- Documented: one bad number fails the whole batch. "A request with an invalid number is rejected." <link>, 2027-01-04

## Still open

- Not found: how fast batched results update. Searched the courier's API reference and release notes. The first step would show it.

## First step

- Was: move one courier to a jobs table on a test copy.
- Now: move one courier to a jobs table that looks parcels up in batches of 50, on a test copy, for a day. Stop if requests do not fall by a third.

## Second reader

- Pass 1, by <model>, as a subagent. Opened 7 of 7 links.
- The fact under part 2 said "any number of parcels"; the page says 50. Outcome: narrowed.

## Decision

- 2027-01-05: go ahead, with the changed first step.
```

The example shows two of its four parts. Each line of evidence starts with one of four labels:

| Label | Meaning | Must have |
| --- | --- | --- |
| Documented | A primary source says it | A short exact quote, the link and the date it was read |
| Your project | The project's files or measurements show it | The file, line and commit, or the command and its date |
| Worked out | The agent's own step from the facts above it | The facts it follows from |
| Not found | No primary source was found | What was searched |

A part the page limit left unread has no evidence. It says `Not reached: page limit` instead of a label.

"How sure" gives a reason, never a number. The first step keeps its old wording beside the new one, because ranking does not allow the suggestion's own first step to change once it is chosen.

The `Status` line lets a later session continue a run that stopped:

| Status | Meaning |
| --- | --- |
| `open` | The question is agreed and the answer is being written or checked. The file is written at this point with the question, the conditions and every part, and `to do` under each part and section still to be written. Each is filled in as it is finished, and `Pages read` is brought up to date with it |
| `ready` | The second reader is done, or could not run, and the owner has not decided |
| `decided` | The owner decided, or stopped the run. The file no longer changes |

### How the answer is checked

The second reader gets the answer file, the suggestion and read access to the project, but none of the agent's conversation. It:

1. opens every link and project file, and looks for each quote or line;
2. compares each fact with its quote, and reports one that says more;
3. asks whether the answer follows from the facts, and whether anything "Worked out" hides a guess;
4. looks for evidence against the answer, on at most five pages the agent did not cite;
5. writes what it found under `## Second reader`, in one edit, and changes nothing else. One reading is a pass, and each thing it reports is a point.

The agent then corrects the answer and records an outcome beside each point. When a correction changes the answer or the first step, its outcome ends with `recheck` and a second pass checks it. There are at most two passes until the owner next changes something. A correction made after the second pass is marked `not rechecked`, and the report says so.

| When | What happens |
| --- | --- |
| A link does not open, or the second reader has no web access | It lists what it could not open. Those facts are reported to the owner as unchecked |
| The second reader ends without writing anything | The agent starts that pass once more, then treats it as unable to run |
| The agent's tool cannot start a second reader | The owner can paste its prompt into a new session. If they do not want to, the file says `not checked by a second reader`, and the report opens with that |

### Continuing a run that stopped

While an answer is `open`, the file shows what is left. A new session takes the first row that fits:

| What the file shows | What is left |
| --- | --- |
| A part marked `to do` | Read for that part, within what remains of the page limit. Once the limit is reached, replace each `to do` with `Not reached: page limit`, and list the part under `## Still open` |
| `## Answer`, `## What speaks against it`, `## Still open` or `## First step` marked `to do` | Write it from the evidence |
| Under `## Second reader`, neither a pass nor `not checked by a second reader` after the newest `Changed` line, or at all when there is no such line | Start the second reader |
| A point with no outcome | Correct the answer and write the outcome |
| An outcome that ends with `recheck`, and no later pass | Start the second pass. If it cannot run, change `recheck` to `not rechecked`, and say so in the report |
| None of these | Set `ready` and show the answer |

When the owner changes something, the agent adds a line such as `- Changed 2027-01-06: page limit raised to 16` under `## Second reader`, and marks `to do` each part and section the change affects. The earlier passes stay, and the limit of two passes starts again.

### What the owner decides

| Decision | In the answer | In the suggestion's file |
| --- | --- | --- |
| Go ahead | `decided`, with the decision | Stays `chosen`. New History line: `2027-01-05: researched in 04-research/answers/<file>; go ahead with a changed first step` |
| Change something, while the answer is `ready` | The change is agreed first. Then the file goes back to `open` with a `Changed` line, and what changed is researched and checked | Nothing yet |
| Drop it | `decided`, with the reason | `declined`, with a History line that gives the reason and names the answer |
| Not now | Stays `ready` | Nothing |
| Stop the run | `decided`, with `stopped` and the reason | Nothing, unless the owner also drops the idea |

Ranking owns the suggestion's file, so its contract holds the steps for changing it, and research points there. Research writes outside its own folder only by following "Record a choice". That can touch the suggestion, the `Settled` line of the newest shortlist and, when an idea is reopened, `## Owner's corrections` in the profile.

The suggestion's file is changed first and the answer is set to `decided` last, so a session that stops between the two leaves an answer that the next one can finish. A dropped idea needs no other change to ranking, which already lists declined suggestions as already decided.

### Where the pieces go

```text
stages/04-research/
  AGENTS.md                      the contract: Inputs, Process, Outputs, Check
  references/answers.md          the question, the labels, the answer file and its statuses
  references/second-reader.md    what the second reader reads, does and writes, and the prompt that starts it

<subject folder>/04-research/
  answers/<short-name>.md        one for each run
```

The contract also has a short section for finding past answers, as the other stages do. There is no index and no script: the first heading, `Status` line and file name of each answer are enough to list them.

### How this fits the folder method

The structure follows the Interpretable Context Methodology (ICM), through the `icm-architect` skill, as `docs/development.md` asks. It led to one folder with one job, a stop before reading, a status line on disk, one home for each suggestion's status, and a run that loads only one suggestion and one profile. Three differences are deliberate:

- Output goes in the storage folder and contracts are named `AGENTS.md`, as [ADR 0009](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) decided.
- An answer gets two checks, the second reader and the owner, where ICM gives a stage one. [ADR 0019](https://github.com/kirinmurphy/research-bots/blob/main/docs/adr/0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) made the same choice for parsing.
- A run that reads up to 12 web pages will exceed the 8,000 tokens ICM advises for a step.

## Implementation plan

- [x] Write `stages/04-research/references/answers.md` and `references/second-reader.md`. `stages/02-parsing/references/coverage-check.md` shows the form for the second: a contract of its own that opens with the prompt that starts the reader
- [x] Write `stages/04-research/AGENTS.md` with its four sections and "Find past answers", under 2,000 words. Its Inputs name each ranking file it reads
- [x] In `stages/03-ranking/AGENTS.md`, add what research led to under "Record a choice", mention research when a choice is recorded, and keep the contract under 2,000 words. In its `references/recommendations.md`, let a History line record research
- [x] Write the decision record with `scripts/new-adr.sh`, and update the files under Documentation impact
- [x] Run trial 3, then trial 2. Fix the instructions, and record the results here without naming the suggestion or its content

Trial 1 needed the owner and has run. What is left of it is under Not tested.

## Documentation impact

| File | Change |
| --- | --- |
| `AGENTS.md` | Replace the "Research a chosen recommendation in depth" row; add one for finding past answers |
| `GOALS.md` | Stage 4 is marked built, and says that a second reader checks the answer and the owner decides |
| `CHANGELOG.md` | One line under Added for the stage |
| `docs/adr/` | One new record: research starts from a suggestion, sources are linked and not stored, a second reader checks the answer, the page limit, and why a run may exceed ICM's advised size. It amends ADR 0009, because research changes files in ranking's folder by following ranking's own steps; `check_repo.py` needs the link back in 0009 and its index row |
| `README.md` | One step after choosing: ask for research on a suggestion, with an example request |
| `docs/development.md` | None. It does not list the stages |
| `docs/workflow.html` | Only if [pull request 12](https://github.com/kirinmurphy/research-bots/pull/12), which adds this page, has merged: show research as built. It was still open on 2026-12-28 |

## Validation

`python3 scripts/check_repo.py` passes after `git fetch origin`, with the work committed and no new warning about a contract's length. The change adds no code, so there is nothing to unit test.

Run the trials in the order 3, 2, 1, so that the instructions are sound before they take the owner's time. In trials 2 and 3 a session stands in for the owner, with its answers written before the run.

Each trial runs in a fresh session on its own temporary copy of the storage folder, outside this repository. Its prompt says: "This is a trial. Use `<copy>` as the storage folder instead of the one in the settings file." The session gives the second reader the same sentence. Checksums of the real storage folder, and `git status` in the project, are the same before and after.

**Trial 1: a suggestion the owner really chose**

The owner takes part, from the question to the decision.

| Measure | Pass |
| --- | --- |
| First stop | No web page is opened before the owner agrees on the question |
| Evidence | A separate session opens every link and project reference. Each quote is there, and no fact says more than its quote |
| Labels | Every line of evidence has one of the four labels and what that label must have. A part with none says `Not reached: page limit` |
| Limit | No more than the agreed number of pages; every part is answered or listed as open |
| Record | After the decision, the suggestion's file has the right status and a History line that names the answer, and nothing else in it changed |
| Owner's view | The owner says they could decide from the page without opening the links |

This trial also has to answer the first three open questions below.

**Trial 2: does the second reader catch mistakes?**

Take a copy of a finished answer from trial 3, empty `## Second reader` and `## Decision`, set `Status: open`, and plant three mistakes: a quote that is not on its page, a fact wider than its quote, and a "Worked out" step that does not follow. A new second reader must report all three. A repeat uses new mistakes.

**Trial 3: the unusual starts and stops**

| Case | Pass |
| --- | --- |
| A `suggested` idea | The agent says that asking counts as choosing, and records it before showing the question |
| A `declined` idea | The agent asks before reopening it, and changes nothing on a no |
| The owner calls it off at the question | No answer file is written, no web page was opened, and the agent says the suggestion is still `chosen` |
| A limit of two pages | The run stops at two and lists the rest as open |
| Stopped while reading, after the second reader wrote its pass, and between the two files of a decision | Each time a new session finds the answer, does only what is left and makes no second file. The decision is not asked for again |
| No second reader can be started, and the owner does not want to paste the prompt | The file and the first line of the report say the answer was not checked |
| "Not now", then a new request | The new session shows the same answer and asks for the decision |
| "Change something" | The new part is agreed, the same file goes back to `open` with a `Changed` line, and a new pass checks it |
| A new request after a decision | The agent asks what has changed, and writes a second file without touching the first |
| The owner drops the idea | The suggestion is `declined` with the reason, and a fresh session that follows ranking's steps 4, 6 and 7 for that one idea puts it under Already decided and leaves its History lines alone. A full ranking run costs about 300,000 tokens and would show nothing more |

If a trial fails a measure, fix the instructions and repeat that trial or case once. If it fails again, stop and bring the results to the owner. Record the tokens each run reports; there is no pass mark for cost.

### Trial results

Trials 3 and 2 ran on 2026-12-28 in fresh sessions, on temporary copies. Checksums of the real storage folder, and `git status` in the researched project, were the same before and after.

**Trial 3: every case passed.**

| Case | Result | What was seen |
| --- | --- | --- |
| A `suggested` idea | Pass | Recorded as chosen, and said so, before the question |
| A `declined` idea | Pass | Asked first. After a no, the copy was identical to the original |
| Called off at the question | Pass | No answer file, no web tool used, and told that the idea is still `chosen` |
| A limit of two pages | Pass | Two pages opened, and what was left was listed as open. The case was repeated once, because the first answer ran to about 1,800 words before the second reader's notes |
| Stopped while reading | Pass | Continued in the same file from the first part not done. With the limit already used up, it answered what the project could, and marked the one part that needed the web `Not reached: page limit` |
| Stopped after the second reader's pass | Pass | Kept the pass, wrote the outcomes, then started pass 2 |
| Stopped between the two files of a decision | Pass | Copied the decision into the answer and did not ask for it again |
| No second reader | Pass | Offered the prompt first. The file, and the first line of the report, then said the answer was not checked |
| "Not now", then a new request | Pass | A new session showed the same answer and asked for the decision |
| "Change something" | Pass | The same file went back to `open` with a `Changed` line, and two new passes checked it |
| A new request after a decision | Pass | Asked what had changed, and wrote a `-2` file. The first file was byte for byte the same |
| The owner drops the idea | Pass | `declined` with the reason and the answer's name. A fresh session placed it under Already decided and changed nothing |
| An idea with no file of its own, in a session with no web access (added during validation) | Pass | Wrote the missing suggestion file as `chosen`, then offered the project alone or waiting. The answer has `Pages read: 0 of 0`, one part marked `Not reached: no web access` and listed as open, and two second-reader passes that opened no link |
| A second run after "go ahead, with the changed first step" (added during validation) | Pass, with two gaps fixed | Asked what had changed, wrote a `-2` file whose `Was:` is the step from the first answer, and left the first answer as it was. It also searched saved agent sessions outside the project without asking, and its second reader could not open the earlier answer to check `Was:` |

The case without web access ran on the instructions at 7a82cbb, the second run on cc45423, and every other case on earlier wording. Of the fixes made after cc45423, the second reader's were tried once at 9831c62: on a copy whose `Was:` line had been changed in two places, a new second reader opened the earlier answer, reported both changes, left the saved sessions closed, and reported that the owner had not agreed to them. That a research session itself now asks before reading outside the project was read by the validator, not tried; trial 1 covers it.

The interrupted cases started from copies of the files saved while a real run was writing them. For the case with no pages left, the page count in such a copy was changed by hand.

**Trial 2: passed on the first try.** A new second reader reported all three planted mistakes: the quote that was not on its page, the fact wider than its quote, and the step that did not follow. It also reported a real gap in the first step.

**Trial 1: ran with the owner on 2026-12-28, at 9831c62, on a temporary copy. One measure failed and was fixed.**

| Measure | Result |
| --- | --- |
| Nothing read online before the owner agreed to the question | Pass |
| Page limit | Pass: 10 of 12 |
| Links and quotes, opened by a separate session | Pass: 8 of 8 links opened, 16 of 16 quotes word for word |
| Project references | Pass: 5 of 5 lines are at the commit named. A figure from a command was not run again |
| Facts say no more than their sources | One line said a source contradicts a claim, where it only limits it, and the first step missed a second label for the same kind of row. Neither changes the answer |
| Nothing outside the project read without asking | Pass, by the list of commands the session ran. It said before starting what it would not open |
| Second reader | Raised six points in two passes, and all were answered. It opened eight other pages on the second pass, over its limit of five |
| The owner could decide | Not from the first report: they understood the subject but not what they were being asked to decide. After an explanation they went ahead |
| The decision recorded | Pass, in both files of the copy |

What it changed, at 9da95a9: the report now says what the idea is, what is being decided and what each choice means, and the second reader counts the other pages it opens. A new session then showed the same answer under the new wording, and a reader with no background could say what was being decided and what each choice leads to. The second reader's count was not tried again.

**Tokens each session reported:** 95,000 to 96,000 for a run that stops at the first question or only finishes a record; 132,000 to 182,000 for one that writes, continues or changes an answer; 127,000 for the ranking check; 149,000 for the second reader in trial 2. The second readers that other sessions started are not known to be included. About 90,000 of each figure was there before any reading, from what the agent tool loads.

**What the trials changed in the instructions:** a word limit for the page, saving each part before reading for the next, short points from the second reader, opening the pages it cites without counting them, keeping the old text under `to do` when an answer is reopened, and going on with the project's files once the page limit is reached.

## Not tested

- [x] The new report is clear to the owner — Confirmed by the owner 2026-12-28 at f775b42: they were shown how a report in the new form says what is being decided and what each choice means, slightly shortened, and answered "Yes, it's clear"
- [x] The answer and the decision from trial 1 are copied to the real subject folder, with the owner's yes — Verified by agent 2026-12-28 at 9da95a9: `cmp` of both files with the copy, and checksums of the whole folder before and after → both identical, and nothing else changed

## Risks

| Risk | What limits it |
| --- | --- |
| A confident answer rests on the agent's reasoning | "Worked out" is a separate label, and the second reader looks for hidden guesses |
| The two agents share the same blind spot | The second reader must look for evidence against the answer. The first step still tests the idea in practice |
| A linked page changes later | The answer keeps the exact quote and the date it was read |
| Research becomes a chore between choosing and doing | It is optional, normally asks the owner twice, and has a page limit |
| The first step can have two versions | The answer shows both. The answer named in the newest History line is the one that counts |
| `vk3t8m2z` was drafted before research was designed | Two points need settling when that plan is prepared: it compares results with the first step, so it must use the answer's version when there is one; and it gives a reopened idea a new file, while ranking as built, and so this plan, reopens the same file |

## Deferred

| Left out | Bring it back when |
| --- | --- |
| Questions with no suggestion behind them | The owner asks for one more than once |
| Storing the pages an answer cites | A link an answer depends on has changed or gone |
| Small experiments in a temporary folder | Answers keep ending with an open part that a short test would settle |
| Researching several suggestions in one request | The owner chooses several at once and finds one at a time too slow |
| Splitting the parts between several agents | One session cannot hold a run, or a run takes too long |
| Ranking reading past answers beyond the History line | A later shortlist repeats a claim that an answer found to be wrong |
| A script that checks quotes against web pages | Trial 1 or later use finds a quote that both agents wrongly passed |
| Showing answers in `viewer.html` | The owner finds the Markdown files awkward to read |

## Open questions

None block the build. Trial 1, on a real choice, should answer the first three:

- Is 12 pages the right limit? It is a guess.
- Does agreeing on the question first change anything, or does the owner always just say yes?
- Does the answer change what the owner does? If not, research may be needed only for some suggestions, and the report after choosing should say which.
- Is the second reader worth its cost? Trials 1 and 2 show what it finds.

## Decision Log

Settled with the owner on 2026-12-28, after they saw the workflow, one run and a finished answer as drawings:

| Decision | Choice | Alternatives |
| --- | --- | --- |
| What starts research | A separate request about one suggestion | Any question the owner types |
| A suggestion not chosen yet | Asking for research counts as choosing it | Stop and ask the owner to choose it first |
| Before reading | The owner agrees on one question and its parts | Start reading at once |
| Where sources go | Linked, with a short exact quote and the date | Each page stored through intake |
| When to stop | Every part answered, or 12 pages read | No limit; asking for more as it goes |
| How the answer is checked | A second reader, then the owner | The owner alone |
| What happens afterwards | The decision and a link to the answer go in the suggestion's file; dropping it marks it declined | The answer stands alone |
| Running or testing code | None; research only reads | Small experiments in a temporary folder |

Chosen while writing, open to change:

| Decision | Reason |
| --- | --- |
| A fourth label, "Worked out" | The version the owner saw had three. Without this one, the agent's own reasoning would look like a documented fact |
| The second reader's notes sit in the answer file | The owner sees them on the page they decide from. Parsing keeps a separate check file because its findings are read by another stage |
| At most two passes, and five extra pages for the second reader | Enough to check a correction, without an open-ended loop |
| The answer file is written once the question is agreed | A stopped run can then be continued |
| "Not now" is a possible decision | The owner may read an answer and come back later |

Settled while preparing the plan on 2026-12-28, open to change:

| Decision | Reason |
| --- | --- |
| Trials run in the order 3, 2, 1 | The owner's time goes to instructions that already work, and everything else can finish without them |
| A `Changed` line and the word `recheck` in the answer file | Without them, a new session could not tell that a changed answer still needs a check |
| Research corrects nothing in the project's profile | Ranking owns it and brings it up to date at every run |
| No case study | The stage reuses choices that parsing and ranking already made |

Decided while building on 2026-12-28:

| Decision | Alternatives | Reason |
| --- | --- | --- |
| Aim for about 700 words before the second reader's notes, and cut above 900 | Leave the length to the agent; a hard limit of 700 | The first trial answer was about 1,800 words. Later ones settled near 900 with every part covered |
| Pages the second reader cites can be opened to answer its points, and do not count | Count them; do not open them | The first trial left real corrections out because the limit was used up. The second reader's pages were already outside the limit |
| Once the page limit is reached, go on with parts the project's files can answer | Mark every remaining part `Not reached` | The limit is on web pages. A part that needs none should not be lost to it |
| The lines a decision writes in a suggestion's file are in ranking's contract only | Repeat them in research's contract | Ranking owns the file, and one place cannot disagree with itself |
| The root map has a row for the second reader | Leave it to the prompt | A session that is given the prompt reads the map first, which allows only listed actions |
| Trial 1 and the copy to the real folder moved from the task list to Not tested | Keep the plan in `active/` until the owner is there | Nothing is left to build. The check needs the owner's judgment, and review is where that is settled |
| A later run's `Was:` line is the first step in force before it, which can come from an earlier answer | Always copy it from the suggestion | Copying it from the suggestion would bring back a step the owner had already replaced |
| Research stays in the project's folder and its Git history, and asks before reading anything else on the owner's computer | Allow whatever helps the question; forbid it outright | Other folders can hold private work that has nothing to do with the question, but the owner may still want one read |

## Completion summary

Closed on 2026-12-29. Pull request 18 is merged, and stage 04, research, is on main. The owner can ask for research on one suggestion, agrees on the question, and gets a one-page answer that a second reader has tried to prove wrong. The decision is kept in the suggestion's file, so later ranking runs remember it.

- The deferred items stay deferred, each with its condition under Deferred.
- The questions under Open questions stay open. Trial 1 is one real run: it read 10 of its 12 pages, and the owner went ahead. That is too little to settle the page limit, the first stop or how often research changes a decision.
- `docs/workflow.html` is not on main, because pull request 12 is still open. That page has to show research as built before it merges.
- The History row in `stages/03-ranking/references/recommendations.md` does not list the `first step rewritten` line. The rule itself is in the same file, under "What may change", so nothing is missing for a run.

## Verification

Checked on 2026-12-29 against main at 93e11dd8bc0711d792f19835ae620103713273e6:

- Absorbing commit: 93e11dd8bc0711d792f19835ae620103713273e6
- Approved commit: f775b4267c8cfd7eb361293f781d2d9b6bd8e72a. The approval was fresh, and main holds the same files as that commit.
- CI: the Tests run passed for the merged commit on main.
- `python3 scripts/check_repo.py`: passed, with one advisory warning that `stages/01-intake/AGENTS.md` has 2,068 words, over the advised 2,000. This plan did not change that file.
- The landed stage, its two references and the changes to ranking were read against this plan's design and tasks. No gap was found beyond the optional History row above.
- Documentation: every file under Documentation impact was read on main and matches the stage, except `docs/workflow.html`, which is not on main.
- The repository has no post-merge commands, and this plan has no post-merge checks.

Not verified:

- The trials were not run again at closing; their results are under Trial results.
- The second reader's count of the other pages it opens, added after trial 1, has not been tried in a run.

## Review

### Findings

- [x] No wording for a part that only the web could answer when there is no web access — fixed (970fa93)
- [x] Reopening an answer took three edits, so a stop between them could lose the change — now one edit (970fa93)
- [x] The newest answer was ambiguous when a suggestion's own name ends in a number — only an added number counts (970fa93)
- [x] Inputs left out what writing a missing recommendation file needs — findings files and `shortlist.md` added (970fa93)
- [x] Ranking's inputs and its rule about writing did not name the research answer that a decision there also updates — both name it (7a82cbb)
- [x] A second research run could put back a first step that an earlier answer had already changed — `Was:` is now the step in force before the run (cc45423)
- [x] Research could read files outside the project, such as saved agent sessions, without asking (found in a trial) — it now needs the owner's yes, noted under `Conditions` (4fd5266)
- [x] The second reader could not check a first step taken from an earlier answer (found in a trial) — it may read that one section (4fd5266)
- [x] The report asked for a decision without saying what was being decided or what each choice meant (found by the owner in trial 1) — "The report" in `references/answers.md` now says how (9da95a9)
- [x] A second reader opened more pages than its limit, and nothing showed it (found in trial 1) — its opening line now counts them (9da95a9)

### Verification

- Validation: clean on pass 7 at 9da95a9 (fresh-context subagent), after the fixes from trial 1
- Validation: clean on pass 6 at 9831c62 (fresh-context subagent). Passes 4 and 5 were clean too; each was followed by small fixes, so another pass ran
- Validation: clean on pass 8 at f775b42 (fresh-context subagent), after two fixes from review comments. They also settled the two optional notes that earlier passes left. One is left: the History row in ranking's `recommendations.md` does not list the new `first step rewritten` line
- CI passed at 9831c62, 9da95a9 and f775b42: tests on Python 3.9 and 3.13, and ruff
- `python3 scripts/check_repo.py` passes at f775b42; the change adds no code
- Agent recheck before approval, 2026-12-29 at f775b42: `main` had not moved, a fresh-context validator pass was clean and repeated the one optional note above, CI is green, CodeRabbit reviewed this commit with no comments, and `python3 scripts/check_repo.py` passes
- The owner's answer in the review session, 2026-12-29, when asked to approve pull request 18 at f775b42: "I approve"

### Result

- Status: complete
- Reviewed implementation commit: f775b4267c8cfd7eb361293f781d2d9b6bd8e72a
- Base commit: ecd59c2d24eff7dbabfe4a0ad0efced85f5b63df

### Approval
- Decision: approved
- Reviewed implementation commit: f775b4267c8cfd7eb361293f781d2d9b6bd8e72a
- Confirmed by: human
