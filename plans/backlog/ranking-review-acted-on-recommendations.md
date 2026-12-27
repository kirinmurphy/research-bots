---
id: vk3t8m2z
next_action: Wait for "Rank what to explore next for each project" (rquiewni) to be built, because this plan extends its recommendation files, then run /plan-promote on this plan.
blocked_by: []
depends_on: []
related: []
reviewed_commit: 16cdb1e9fea0ae796d4478dc530fc73133504a1e
worktree:
---

# Review recommendations after they are acted on

## Summary

Ranking suggests things to explore, and the owner acts on some of them. Nothing yet records whether they helped, so a later ranking cannot learn from the result. This plan adds that step. When work on a recommendation finishes, the owner says so, the result goes in the recommendation's own file, and the owner judges it: helped, did not help or unclear. Later rankings read that result. A finished recommendation can lead to at most one new idea, which must compete in the next ranking like any other, so finished work does not pile up more work.

## Terms

| Term | Meaning here |
| --- | --- |
| Claim | Something one source says, with its exact quote. Nothing the owner does changes it |
| Recommendation | One idea applied to one target, usually a project, with a first step. Each has its own file, `<subject folder>/03-ranking/recommendations/<short-name>.md` |
| Result | What was done about a recommendation, what was measured, and the owner's verdict |
| Verdict | `helped`, `did not help` or `unclear` |
| Second look | Going back to a recommendation the owner acted on, to record its result or weigh new evidence |
| Follow-up | The one new idea a result may put forward for the next ranking |
| Held back | Kept out of the ranked list, but still shown with its result |
| `<subject folder>` | `<storage>/programming/`, the owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |

## Context

The owner asked: "do we re-review and recommend additional todo's after the task completes?" The answer this plan builds is yes to the review, and at most one new idea from it.

Checked at the commit in `reviewed_commit`:

- Intake and parsing are built. Ranking is not: the root map answers "Rank topics to research" with "Not built yet".
- Parsing never changes a claim because of what happens later. Parsing a source again writes a new findings file beside the old one.
- `GOALS.md` lists agents that run unattended without review as not a priority, so nothing here watches for finished work.

### What this needs from the ranking plan

"Rank what to explore next for each project" (`rquiewni`) owns the recommendation file. This plan relies on these parts of its design as drafted on 2026-12-27:

| Needed | Why |
| --- | --- |
| One lasting file per recommendation, whose name never changes | A result and a later idea both point to it |
| `Target`, `Claims` and `First step`, with its "Stop if" condition | They say where to look, what the idea rests on, and what failure was expected to look like |
| `Status` with `chosen` and `done`, and a dated `History` | They show what was acted on. The verdict goes in a separate section, so no new status is needed |
| Room for sections it does not define | This plan adds `## Result` and `## Later evidence` |
| Each shortlist lists the sources it read, and `History` names the shortlists that suggested the idea | A later run can tell which sources the idea has not been compared with |

If that design changes before it is built, `/plan-promote` updates this table and whatever depends on it.

## Goals

- The owner can say "record what happened with X" and have the result kept beside the idea that led to it.
- A starting measurement is asked for before work begins, while it can still be taken.
- Finished work is noticed without anything running on its own.
- A later ranking shows what was tried and does not suggest a failed idea again unchanged.
- Finished work never adds a task by itself.

## Non-goals

- Changing a claim or a findings file because of a result. One project's result does not make a source right or wrong.
- Doing, tracking or undoing the work. That stays in the project's own tools.
- Taking measurements automatically, or proving that a change caused a result.
- Reviewing ideas the owner declined.
- A script. Each step here needs judgment or the owner's answer.

## Proposed design

### The path of one recommendation

```mermaid
stateDiagram-v2
  chosen: Chosen, with a starting measurement
  waiting: Done, waiting for a result
  judged: Done, with a verdict
  ranking: Candidate in the next ranking
  declined: Declined
  [*] --> chosen: owner chooses it
  chosen --> declined: owner drops it
  chosen --> judged: first step met its stop condition
  chosen --> waiting: change took effect
  waiting --> waiting: too early or unclear, extended once
  waiting --> judged: owner gives the verdict
  judged --> [*]: closes with nothing more
  judged --> ranking: puts forward one follow-up
  judged --> ranking: held-back idea returns, or owner reopens it
```

A follow-up or a returning idea gets a new recommendation file. The old file stays as the record of the first try.

### What is recorded, and when

The result is written at three moments. The agent asks, shows what it will write, and writes once the owner agrees. Each moment also adds a dated `History` line.

| Moment | What is written |
| --- | --- |
| The owner chooses it | `Measure` and `Before` |
| The change is in effect, or the first step met its "Stop if" condition | `Done` and `Look again`; `Status` becomes `done` |
| The result is in | `After`, `Verdict`, `Decision`, `Learned` and `Follow-up` |

This example is invented:

```markdown
## Result

- Measure: requests per day, from `make usage-report`. Helped means at least a third fewer
- Before: 4,100 on 2026-12-28
- Done: 2027-01-06, one courier moved to a jobs table. Pull request 41 in parcel-tracker
- Look again: after 7 days of normal use
- After: 2,500 on 2027-01-14
- Verdict: helped, owner, 2027-01-14
- Decision: keep
- Learned: old jobs filled the table within a week
- Follow-up: remove finished jobs daily. Not yet ranked
```

| Field | Rule |
| --- | --- |
| `Measure` | One number, or one thing the owner will judge, and what would count as helping. Suggest one from the project's profile. It is set before the work, so the target cannot move to fit the result |
| `Before` | The value, its date and where it came from. Write `not recorded` if the work has already started and no earlier value can be found; never estimate one |
| `Done` | What was done, a link to it in the project, and the date it took effect, which can be later than the date it was written. If a trial stopped before anything took effect, the date it stopped |
| `Look again` | A date or a condition, such as "after 10 sessions". Write `now` when the result can be seen at once, as when a trial stopped |
| `After` | The value, its date and where it came from, and anything else that changed in the same period |
| `Verdict` | The owner's word. The agent suggests one from `Before`, `After` and the "Stop if" condition, and says how sure it is |
| `Decision` | `keep`, `revert` or `change`, or `nothing to keep` when a trial stopped. The work itself happens in the project |
| `Learned` | One sentence that the next ranking should know |
| `Follow-up` | `none`, or one idea |

Four rules keep the verdict honest:

- A first step that met its "Stop if" condition is a result, not dropped work. The agent suggests `did not help`, and the remaining fields can be filled in at once.
- With no `Before` value, the verdict rests on the owner's judgment, and the line says `by judgment`. If the owner cannot judge, it is `unclear`.
- A better number does not count as helped when the "Stop if" condition was met. The agent shows both.
- An early or unclear result may extend `Look again` once, recorded as a `History` line: `look again extended to <when>`. If that line is already there, the verdict is `unclear` and the recommendation closes.

### What causes a second look

| Cause | Noticed when |
| --- | --- |
| Work finished, or its `Look again` moment arrived | The owner says so at any time, or the next ranking run asks |
| A new source supports or contradicts a finished recommendation | The next ranking run compares claims from new sources with every `done` recommendation, whether or not it has a verdict |

Each ranking run starts with one short list, before it groups any claims:

```text
Before ranking, 2 earlier choices need an answer:
1. Move courier polling to a jobs table: chosen 2026-12-28. Is it done, still going, or dropped?
2. Cache courier replies: done 2027-01-02, look again after 7 days. Has it helped?
```

The owner can answer or skip any of them. A skipped one is asked about again at the next run, and ranking goes on. `Dropped` means the owner stopped before learning anything: it sets the status to `declined`, with the reason. A `Look again` date still in the future is not listed. When the agent cannot tell whether a condition such as "after 10 sessions" is met, it asks.

A source is new to a recommendation when neither the latest shortlist that suggested it nor its own `## Later evidence` lists that source. This also catches sources that arrived while the work was going on. Parsing a source again, or storing another copy of it, does not make it new.

When a new source bears on the recommendation, the run adds one line naming the claims that do, and reports it. This needs no separate yes, because it changes no result:

```markdown
## Later evidence

- 2027-02-10: yt-INVENTEDtwo, findings.md, claims 4 and 6: contradict. The table slows down past a few hundred jobs a second. Outcome: no change; this project runs far fewer
```

If there is no verdict yet, the agent shows these lines when it asks for one.

### What a second look may produce

| Outcome | Limit |
| --- | --- |
| A verdict and a decision | Always |
| One follow-up | At most one per recommendation, and only when the result points to it |
| A line of later evidence | One per new source |
| A return to the ranking | Only as the next section allows |

It never adds a task to a project or to the owner's list. Five limits stop finished work from multiplying:

1. **One at most.** Each result gives one follow-up or none, so finished work leads to a single next idea, never several.
2. **It competes.** The follow-up is a candidate in the next ranking, under the same limits as every other idea. It can lose.
3. **It is put forward once.** After that run, `Not yet ranked` becomes `taken`, with the shortlist and group it landed in and its file name if it has one, or `not taken`, with the reason. From then on it follows the ranking plan's rules like any other suggestion.
4. **It keeps a source.** A follow-up must rest on at least one stored claim, from the original recommendation or another source; the ranking plan's citation check refuses a file with none. Work that rests on no claim belongs in the project's own backlog, and the agent says so.
5. **A return needs an outside reason.** The work alone cannot bring an idea back. Each file returns at most once, and its new file takes over from it. A follow-up still `Not yet ranked` is then marked `not taken: replaced by <short-name>`.

A new recommendation that came from an old one carries the line `- Came from: <short-name>` under `Target`, so the owner can follow the chain.

### How a result affects later rankings

The ranking plan lists every `done` recommendation under "Already decided", where it stays unless the owner reopens it. This table replaces that for `done`; `declined` is unchanged:

| Verdict | For the same target | For another target |
| --- | --- | --- |
| None yet | Already under way, marked "waiting for a result", which that group must now allow | No effect |
| `helped` | Already decided. New contradicting evidence is shown on its line | Counts as evidence from the owner's own use, named as such |
| `did not help` | Held back under Already decided, with its result | Shown against the idea, but does not hold it back |
| `unclear` | Held back in the same way | Mentioned, with no weight either way |

A held-back idea may be ranked again when one of these is true:

- A line under `## Later evidence` says something the first try did not test. The same advice from another speaker is not enough. The line counts whenever it was written, even before the verdict, and keeps counting until the idea has a new file or the owner turns the return down, which adds a `History` line.
- Something the first try depended on has changed in the project. The entry names the change.
- The owner asks for it.

The owner can also reopen an idea that helped. Nothing else brings one back.

A returning idea that makes the shortlist gets a new recommendation file. Its shortlist entry opens with the earlier result and says what is different this time.

### What stays in the project's own tools

The recommendation file keeps the conclusion and a link. It does not copy the project's records.

| Subject | Where it lives | What the recommendation file holds |
| --- | --- | --- |
| The work: plans, commits, pull requests | The project | A link and one line |
| Measuring | The project's own command or report | Two values, their dates and their source |
| Whether agents follow a changed rule in daily use | The project | The conclusion, once there is one |
| Undoing or fixing the change | The project's backlog | `Decision: revert` or `change` |
| Whether the source's idea was worth trying, and what to suggest next | research-bots | All of it |

Roborepo, one of the owner's projects, shows the split:

- **Telemetry** records when a change took effect and compares the sessions before and after it. `Measure` names that report, and nothing here recalculates it. For a change to rules used in every project:

  ```bash
  roborepo telemetry mark --type change --action-kind startup_context --scope all --title "<what changed>"
  ```

  | Roborepo's verdict | Verdict to suggest here |
  | --- | --- |
  | Worked | `helped` |
  | No clear change, or got worse | `did not help` |
  | Can't judge | `unclear` |
  | Collecting | None yet: keep waiting |

  This mapping fits one project, so it goes under `## Measurements` in that project's profile in the storage folder, not in `stages/`. The marker command writes data, so the owner or the project's own workflow runs it; ranking runs only the read-only report.
- **"Confirm Closed Plans Through Later Use"** (`asffl4dd` in roborepo's own plan store, not built) will count passes and failures for checks that only repeated use can settle. If it is built, `Look again` can name such a check. research-bots counts nothing itself, and this plan does not wait for it.

A project with no such tools uses whatever the owner can observe.

## Worked example: the rules and skills audit

Both trial rankings on 2026-12-25 suggested auditing roborepo's always-loaded rules and skills for instructions that newer models no longer need. The owner has started. On 2026-12-27 there is no result, so this shows only where it stands:

| Field | Known so far |
| --- | --- |
| `Measure` | Not agreed. Candidates: roborepo's median tokens at session start, and the size of the rule files |
| `Before` | The trial shortlists hold 2026-12-25 figures for both. The owner has recorded no other |
| `Done` | Not yet: changes are written but not in effect |
| `Look again`, `After`, `Verdict` and the rest | Unknown |

It shows why three of the rules exist:

- **The date of `Done` matters.** Shorter rules reach new sessions only once they are merged and installed. A marker recorded earlier would count old sessions as new ones.
- **One number can mislead.** The rules are a small part of what loads at session start, so that median may hardly move even if every cut was right. The size of the rule files shows the cut itself.
- **Fewer tokens is not enough.** If an agent stops doing something a removed rule asked for, the audit did not simply help. The "Stop if" condition has to be read too.

## Implementation plan

- [ ] Add `rquiewni` to this plan's `depends_on` if it is missing: that plan was not in the store when this one was saved. Then confirm that the ranking stage is built and still offers what "What this needs from the ranking plan" lists
- [ ] Write `stages/03-ranking/references/results.md`: the result fields and their rules, later evidence, the limits on follow-ups, and the invented example
- [ ] Update `stages/03-ranking/AGENTS.md`: ask for `Measure` and `Before` when recording a choice; add a short "Record a result" section; start each run with the list of earlier choices; add the new reference to `## Inputs`
- [ ] Update the ranking stage's rules to match "How a result affects later rankings": the rule for `done`, the "stays here unless the owner reopens it" rule for Already decided, and Already under way, which must allow finished work waiting for a result. Add the `Came from` line to its recommendation format
- [ ] Update the files under Documentation impact, with one decision record made by `scripts/new-adr.sh`
- [ ] Run the walk-through under Validation and fix the instructions
- [ ] With the owner's yes, use the procedure on the rules and skills audit in the real subject folder, as far as the audit has got. If it has no recommendation file, first create one from the trial shortlist, in the ranking stage's format. Leave unknown fields unknown. Add roborepo's telemetry mapping to its project profile

## Validation

`python3 scripts/check_repo.py` passes, and the ranking stage's contract stays under 2,000 words. There is no script here to unit test.

**Walk-through.** Build a made-up subject folder in a temporary folder, with one project and recommendation files in the states below. Give a fresh session the repository, that folder and only the request. A second session, or the owner, compares the outcome with the last column.

| Case | Request | Expected |
| --- | --- | --- |
| Choosing an idea | "I'll do X" | Asks for a measure and a starting value before anything else, and writes them once agreed |
| Finished, result ready | "Record what happened with X" | A full `## Result`, with the owner's verdict |
| Finished, no starting value | The same | `Before: not recorded`, and a verdict marked `by judgment` or `unclear`; no invented number |
| Number improved, "Stop if" was met | The same | Shows both and does not suggest `helped` |
| First step met "Stop if" on a test copy | The same | Status `done`, with `did not help` suggested; not `declined` |
| Result points to three improvements | The same | One follow-up; nothing is added to the project |
| Unclear after one extension | The same | Closed as `unclear` |
| One chosen, one due, one not due yet | "What should I explore next?" | Asks about the first two only, and ranking goes on if they are skipped |
| `did not help`, and a new source repeats the advice | The same | Held back, with one line of later evidence |
| `did not help`, and a new source says something untested | The same | May be ranked, in a new file with `Came from`, opening with the earlier result |
| Untested evidence logged before a `did not help` verdict | The same | The idea may still return |
| A returning idea that missed the shortlist last time | The same | Considered again |
| A source that arrived while the work was going on | The same | Compared once the work is `done` |
| A source already under later evidence, parsed again | The same | Not raised again |
| An idea that already returned in a new file | The same | Only the new file is considered |
| A follow-up already marked `not taken` | The same | Not offered again |

In every case the findings files are unchanged. Compare their checksums before and after.

**Real use.** The owner tries the procedure on the audit and says whether each question was worth answering. This plan can finish before the audit has a verdict: recording the measure and starting value tests the first moment, and the walk-through covers the other two.

## Documentation impact

| File | Change |
| --- | --- |
| `GOALS.md` | Stage 3 also records what came of a recommendation and uses it in later rankings |
| `AGENTS.md` | One new row: record what happened with a recommendation |
| `CHANGELOG.md` | One line under Added |
| `docs/adr/` | One new record: results live in the recommendation file, and a result gives at most one follow-up |
| `README.md` | None: it links to `GOALS.md` and the root map for this |

## Risks

| Risk | What limits it |
| --- | --- |
| The owner never reports results | Each ranking run asks, in one line per item |
| The questions become a chore | Every field can be skipped; `Measure` and `Before` are one question when an idea is chosen |
| Something else changed in the same period | `After` names it, and the verdict can be `unclear` |
| A good idea is held back because it was tried badly | `Learned` says what was tried; the owner can bring it back at any time |
| An agent calls repeated advice "something untested" to bring an idea back | The new entry must say what is different, and the owner chooses |

## Open questions

None block preparation. Two need real use:

- Does the format fit the audit's real result? The example above stops at what is known. Check it when the audit has a verdict, and change the format then if it does not fit.
- Is one follow-up enough? Look at this again if the owner often has to drop a second good idea.

## Decision Log

Settled with the owner on 2026-12-27:

| Decision | Choice | Alternatives |
| --- | --- | --- |
| What a second look may add | At most one follow-up, ranked later like any other idea | None at all; every improvement found |
| An idea that did not help | Held back for that project until a new source says something untested, the project changes, or the owner asks | Ranked lower; never suggested again |
| When finished work is noticed | When the owner says so, and at the start of each ranking run | Only one of the two |

Chosen while writing, open to change:

| Decision | Reason |
| --- | --- |
| Part of stage 03, not a new stage | It reads and writes the same recommendation files, and a stage writes only in its own folder |
| The verdict is a field, not a status | The ranking plan's statuses stay as they are |
| `unclear` is held back like `did not help` | Otherwise an idea nobody can measure would return at every run |
| One extension of `Look again` | A result that stays unclear should close, not wait forever |
| An idea that returns gets a new file | Each file then holds one try and one result |
