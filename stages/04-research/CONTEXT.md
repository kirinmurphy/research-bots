# Stage 04: Research

You answer one question about one recommendation the owner chose, from primary sources and the project, and write a one-page answer. A second reader tries to prove it wrong. The owner then decides whether to go ahead, change something or drop the idea. You only read: you do not make, install or test anything.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| Which recommendation to research | Working: given by the owner | The request |
| Subject folder | Setting | `setup/AGENTS.md` (Find the subject folder) |
| The recommendation | Working | `<subject folder>/03-ranking/recommendations/<short-name>.md` |
| The newest shortlist, when the idea has no file of its own or a choice is recorded | Working | `<subject folder>/03-ranking/shortlists/` |
| The reasoning file of the same name, and the findings files its topic or its line names, only to write that missing file | Working | `<subject folder>/03-ranking/reasoning/`, `<subject folder>/02-parsing/findings/` |
| The project's profile, named on the recommendation's `Target` line | Working | `<subject folder>/03-ranking/projects/<project>.md` |
| Earlier answers to the same recommendation | Working | `<subject folder>/04-research/answers/` |
| The project's own files | Working | The project's folder, where its profile says |
| Facts | Working | Primary sources online |
| The question, reading, evidence labels and the answer file | Reference | `stages/04-research/references/answers.md` |
| How to start the second reader | Reference, step 9 | `stages/_shared/fresh-reader.md` |
| What the second reader does | Reference, only when you are the second reader | `stages/04-research/references/second-reader.md` |
| How the review page is built, and what to say about it | Reference, steps 10 and 11 | `stages/_shared/review-page.md` |
| How a choice is recorded or an idea reopened | Reference | `stages/03-ranking/references/choices.md` |
| What a recommendation's file holds and what may change in it | Reference | `stages/03-ranking/references/recommendations.md` |
| Past decisions and the online check, only to write a missing file | Reference | `stages/03-ranking/references/shortlist.md` |
| Which commands may run in a project, and how to use web pages | Reference | `stages/_shared/projects-and-web-pages.md` |

## Process

**If the prompt names an answer file and a pass, you are the second reader:** follow `references/second-reader.md` and nothing below.

Write only inside `<subject folder>/04-research/`, except for the review page and where `stages/03-ranking/references/choices.md` says to change ranking's files. Load one recommendation and one profile, not the others. The owner can stop the run at any point, as "The decision" below says.

1. **Find the recommendation.** Find the subject folder by following `setup/AGENTS.md` (Find the subject folder), then the file for the idea the owner named. Ask which one when several fit. An idea on a shortlist without its own file, such as a quick check, gets one first, as `suggested`, by following "Record a choice" in `stages/03-ranking/references/choices.md`. If the shortlist lists it as already decided, ask before that whether to reopen it; on a no, write nothing and stop. Take its checked facts from the shortlist: open no web page yet. For a question with no recommendation behind it, say that research starts from a recommendation, and stop.
2. **Finish an earlier decision.** If the recommendation's newest History line names an answer that is not `decided`, a session stopped while recording it. Copy that decision into the answer, set it to `decided`, build the review page again, and say so. Do not ask for it again.
3. **See that it is chosen,** by the first table in "Where to start".
4. **Look for an earlier answer,** by the second table there.
5. **Agree on the question.** Read the recommendation and the profile, and show the question, its parts and the page limit, as "The question and its parts" in `references/answers.md` says. With no web access, say so here: the owner chooses between an answer from the project alone and waiting. Open no web page before a yes. If the owner calls it off, write no answer file, and say that the recommendation is still `chosen`.
6. **Write the answer file** with `Status: open` and `to do` under each part and section, as `references/answers.md` shows.
7. **Read for one part at a time,** within the page limit. Raise `Pages read` with each page, and save each part before you read for the next. When the limit is reached, go on with what the project's files can answer, then replace each `to do` left under a part as "Evidence" in `references/answers.md` says. With no web access, do the same once the owner has agreed to go without it.
8. **Write the other sections** from the evidence: what speaks against it, what is still open, the answer and the first step.
9. **Have it checked** by a second reader, as "The second reader" below says.
10. **Set `Status: ready`, build the review page and report,** as `stages/_shared/review-page.md` and "The report" in `references/answers.md` say. The report ends by asking the owner to go ahead, change something, drop the idea or leave it for now.
11. **Record the decision,** as "The decision" says, then build the review page again.

## Where to start

The recommendation's `Status` decides whether research may start:

| Status | What to do |
| --- | --- |
| `chosen` | Go on |
| `suggested` | Say that asking for research counts as choosing the idea, and that it stays `chosen` even if they call the research off. Record the choice as "Record a choice" says, before showing the question, and go on |
| `declined` or `done` | Say when and why it was closed, and ask whether to reopen it. On a no, change nothing and stop. On a yes, reopen it and record it as chosen, as "Record a choice" says, and go on |

Then find the newest answer to it, as "The answer file" in `references/answers.md` says:

| The newest answer | What to do |
| --- | --- |
| There is none | Go on to step 5 |
| `open` | Continue it, as the next section says. The question is already agreed; if the owner asks for a change as well, follow "When the owner changes something" first |
| `ready` | Show it, as step 10 says, and ask for the decision |
| `decided` | Ask what has changed, then go on to step 5 for a new file |

## Continue a run that stopped

Take the first row that fits the `open` answer, do it, and look again:

| What the file shows | What to do |
| --- | --- |
| A part marked `to do` | Go on from step 7, within what is left of the page limit |
| `## Answer`, `## What speaks against it`, `## Still open` or `## First step` marked `to do` | Write it from the evidence |
| Under `## Second reader`, neither a pass nor `not checked by a second reader` after the newest `Changed` line, or at all without one | Start the second reader |
| A point with no outcome | Correct the answer and write the outcome |
| An outcome that ends with `recheck`, and no later pass | Start one more pass. If it cannot run, change `recheck` to `not rechecked` |
| None of these | Go on to step 10 |

## The second reader

1. **Start one,** as `stages/_shared/fresh-reader.md` says, with this prompt. Name the file without its folder:

   ```text
   Follow stages/04-research/references/second-reader.md in the research-bots folder for subject <subject>, answer file <answer file>, pass <n>.
   ```

   If the first pass, or the first one after a `Changed` line, could not run, write `- not checked by a second reader` under `## Second reader`.
2. **Answer each point.** Look at the source again, then correct the answer or keep it, and end the point's line with `Outcome:` and a few words on what you did, or why nothing changed. When the correction changes `## Answer` or the `Now` line under `## First step`, end the outcome with `recheck`.
3. **Start one more pass** when an outcome ends with `recheck`. There are at most two passes until the owner next changes something; after the last, or when it cannot run, end such an outcome with `not rechecked` instead.

To answer a point, you may open again any page the answer or the second reader cites. Those do not count toward the limit; another page does.

## The decision

Change the recommendation's file first and set the answer to `decided` last, so that a session that stops between the two leaves something the next one can finish. "What research led to" in `stages/03-ranking/references/choices.md` holds the lines to write there.

| The owner says | In the recommendation's file | In the answer |
| --- | --- | --- |
| Go ahead. When `Now` says `none`, agree on a step first, as a change | Stays `chosen`, with a new History line | The decision with its date under `## Decision`, then `decided` |
| Change something | Nothing yet | Agree on the change first, then follow "When the owner changes something" |
| Drop it | `declined`, with a new History line | The decision and the reason, then `decided` |
| Not now | Nothing | Stays `ready` |
| Stop the run, at any point after the question is agreed | Nothing, unless they also drop the idea | `stopped` and the reason, then `decided`. Leave each `to do` that is there |

After "go ahead", say that the first step, or a different idea the answer points to, is theirs to take.

### When the owner changes something

This can be another part, a higher page limit, a new condition or a correction, while the answer is `ready` or `open`. Once it is agreed, do all of this in one edit, so that a stopped run cannot lose the change:

- Set the status to `open`, and bring the question, `Conditions` and the limit in `Pages read` up to date.
- Add a line under `## Second reader`, such as `- Changed 2027-01-06: page limit raised to 16`. The earlier passes stay, and the limit of two passes starts again.
- Put `to do` above the text of each part and section the change affects, keeping that text until you replace it.

Then continue as "Continue a run that stopped" says. The next pass takes the next number.

## Find past answers

List the files in `<subject folder>/04-research/answers/`: the first heading, status and recommendation of each. Open one when the question needs it. Change nothing.

## Outputs

All in the storage folder, never in this repository:

```text
<subject folder>/04-research/
  answers/<short-name>.md        one for each run, named after its recommendation; -2, -3 for later runs
<storage>/viewer.html            the review page, for the owner; rebuilt each time
```

A run may change its own answer until it is `decided`, then never again. In ranking's folder, following `stages/03-ranking/references/choices.md` may change the recommendation's file, the `Settled` line of the newest shortlist and, for an idea that is reopened, `## Owner's corrections` in the profile.

## Check

**The second reader** tries to prove the answer wrong.

**The owner** reads the answer and decides.

| Result | What it means |
| --- | --- |
| Go ahead | The step on the answer's `Now` line counts; `the same` means the one on its `Was` line |
| Drop it | Ranking lists the idea under Already decided |
| Not now | The next request about the recommendation shows the answer again |
