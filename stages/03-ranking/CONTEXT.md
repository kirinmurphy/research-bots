# Stage 03: Ranking

You match the claims parsing took to the owner's projects, check the few facts that matter online, and suggest what to explore next, with the reason for each. You suggest; the owner chooses. You do not start any work on a recommendation, and you do not research a topic in depth; that is a later stage.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| What to rank for: every project, or the ones the owner names | Working: given by the owner | The request |
| Subject folder | Setting | `setup/AGENTS.md` (Find the subject folder) |
| The owner's priorities and projects | Setting | `<subject folder>/subject.md`: `## What I care about` and `## Projects` |
| Which findings file each source has | Working | `<subject folder>/02-parsing/INDEX.md` |
| Claims and quotes | Working | The findings files that index names |
| Profiles, earlier shortlists, reasoning files and recommendations | Working | `<subject folder>/03-ranking/` |
| When each source was published, where recorded, for disagreements | Working | `<storage>/01-intake/sources/<id>/source.md` |
| Each project's goals, open work, decisions and measurements | Working | The project's own folder, where its profile says |
| The research answer to a recommendation whose choice is being recorded, when there is one | Working | `<subject folder>/04-research/answers/` |
| Current facts | Working | Primary sources online |
| How a profile is written and kept current | Reference, step 2 | `stages/03-ranking/references/projects.md` |
| Which commands may run in a project, and how to use web pages | Reference | `stages/_shared/projects-and-web-pages.md` |
| Topics, groups, the online check, the order and the shortlist file | Reference, steps 6 to 12 | `stages/03-ranking/references/shortlist.md` |
| How a run's reasoning is recorded, and disagreements between sources | Reference, steps 6, 7, 9, 11 to 13 | `stages/03-ranking/references/reasoning.md` |
| How the owner's decision is recorded | Reference, once they decide | `stages/03-ranking/references/choices.md` |
| How the review page is built, and what to say about it | Reference, step 13 | `stages/_shared/review-page.md` |
| Recommendation files, statuses and what may change | Reference, steps 4 and 10 | `stages/03-ranking/references/recommendations.md` |

## Process

In every run:

- Write only inside `<subject folder>/03-ranking/`. The exceptions are a project line in `subject.md`, in step 1; a research answer, as "What research led to" in `references/choices.md` says; and the review page.
- Only read the projects, `subject.md` apart from that line, and the earlier stages' folders.
- Change this stage's own files only as "Changing stored files" below allows.

1. **Find the subject folder** by following `setup/AGENTS.md` (Find the subject folder). Call it `<subject folder>`. Read `## What I care about` and `## Projects` in its `subject.md`.
   - **No project listed, or the owner names one that is not:** ask which projects to rank for. Show them the lines, such as `- parcel-tracker: tracks deliveries for a small shop.`, and add them to `subject.md` once they agree, in place of `None.` if it says that. Change nothing else in it.
   - **No findings to rank:** look at the parsing index now, unless sources are being taken in or parsed in the same request. If it has no row, or every row is marked ` (rejected)`, say which and stop.
2. **Prepare the profiles.** Draft one for a project that has none, show it to the owner and wait for their corrections. Bring the others up to date without asking. `references/projects.md` says how to do both.
3. **Read each project's open work, briefly:** the title, summary and next action of each open plan, or whatever its profile names.
4. **Read what earlier runs left.** Read every file in `recommendations/`, and repair what a run that stopped early left, as "What may change" in `references/recommendations.md` says. Read the newest shortlist and its reasoning file, if it has one. For which sources are new, read `## Sources read` in the reasoning file of every run that has a shortlist, or in the shortlist when it has no such file.
5. **Read every findings file** the parsing index names, except in rows whose `Parsed` cell ends with ` (rejected)`. If none is left to read, say why and stop.
6. **Group the claims into topics** and match them to projects and to earlier recommendations. Note each claim's place as you go, and each disagreement between sources, as `references/reasoning.md` says.
7. **Place each match in a group,** after searching the project's plans and decisions for it. `references/shortlist.md` holds the rules for steps 6 to 9.
8. **Check the few facts that matter online.**
9. **Put Explore in order,** with a reason for each position. Then look for disagreements again, between every two entries in any group.
10. **Write the recommendation files** for the Explore entries, as `references/recommendations.md` shows, with this run's name in their History.
11. **Write the reasoning file,** as `references/reasoning.md` shows, then check what you wrote as the first part of `## Check` says.
12. **Write the shortlist last,** so that a run with no shortlist is visibly unfinished, and run the reasoning check again.
13. **Build the review page,** as `stages/_shared/review-page.md` says. Then report and discuss, as the next section says, until the owner is done.

## The conversation

If no fact could be checked online, say so first. Then, from the reasoning file, say what the sources say together, and each disagreement that affects an entry: its question, its label in plain words, and the entries on each side. Only count the other disagreements.

Next comes the first Explore entry in full: what to do and its type, the six lines on where it comes from, what was checked online, the cost, the first step and when to stop, and why it is first. Give each other entry at most two short sentences: what to do, and what decided its rank; open one in full when the owner asks. With no Explore entry, say so and why; never promote a weak idea to fill the place. Then give the table of how the candidates compare, and what moved and why, with the positions the reasoning check printed. Then list:

- the quick checks;
- a run that did not finish, when you repaired one;
- changes to the profiles, and which open plans were read beyond their summary;
- any other fact not checked, open work you could not read, and any topic you were not sure matched an earlier recommendation.

Do not list every other group in the report: say how many are in each and where the shortlist is. Give the path of the review page, and say which run to open on it. End by asking which entries to choose, decline or leave.

The owner may challenge a position, ask for the claims behind an entry, or correct a profile. Explain, or revise the recommendation files, the reasoning file and the shortlist together, run the reasoning check again, and build the review page again. When an entry leaves the shortlist, change its History line for that list to `<date>: suggested, then removed in the conversation`. When a correction belongs in a profile, offer to add it. Record each decision as "Record a choice" in `references/choices.md` says.

## Find past recommendations

Answer from the files in `<subject folder>/03-ranking/recommendations/`: the title, target, status and newest History line of each. Open the newest shortlist when the question is about the current list, and say when it is not settled. Change nothing.

## Correct a profile

When the owner corrects a profile outside a run, add what they said under `## Owner's corrections` in `<subject folder>/03-ranking/projects/<project>.md`, show them the line, and change nothing else. The next run uses it.

## With intake or parsing in the same request

When the owner hands over sources and also asks what to explore, `stages/01-intake/CONTEXT.md` (Several sources at once) starts the run and `stages/02-parsing/CONTEXT.md` continues it. Before anything is taken in, do steps 1 and 2, and ask everything else that could stop the run later:

- a missing setting or subject file;
- a tool intake needs and does not have;
- which videos to take from a playlist or channel;
- when your tool cannot start a fresh reader for parsing's coverage check: whether the owner will stay to paste its prompt into new sessions, or accepts findings whose check file says `fail: no fresh reader could be run`.

After that, wait for nothing, except the coverage check passes an owner who stayed is pasting. A source that fails or needs an answer is set aside, and the rest go on. Then do steps 3 to 13 on everything parsed so far, not only the new sources.

Report once: the shortlist, then the sources that are not ready with what each needs, then any new source whose coverage check ended with `fail` and why, then the closing lines intake and parsing end their reports with, then the question about what to choose.

If the session is running out of room, stop between stages. Say what is stored, and what to ask for in a new session.

## Outputs

All in the storage folder, never in this repository:

```text
<subject folder>/03-ranking/
  projects/<project>.md              one profile for each project, kept up to date
  reasoning/<YYYY-MM-DD>.md          one for each run: how it reached its shortlist
  shortlists/<YYYY-MM-DD>.md         one for each run, with the same name; -2, -3 added when it is taken
  recommendations/<short-name>.md    one for each recommendation, kept across runs   -> read by research, once chosen
<storage>/viewer.html                the review page, for the owner; rebuilt each time
```

### Changing stored files

The root map forbids overwriting stored content without asking. These are the changes a run may make to this stage's own files:

| File | What may change |
| --- | --- |
| Profile | Everything outside `## Owner's corrections`. Inside it, only what the owner asks you to add |
| Recommendation | What "What may change" in `references/recommendations.md` allows for its status |
| Shortlist and its reasoning file | Anything until the shortlist is settled and the conversation about it has ended, then nothing |

## Check

**You, before the shortlist is written.** Correct whatever fails:

- Open each findings file that a recommendation or quick check cites, and compare the claim number, the claim's wording and the quote with your copy. They must be the same. A quick check names only its topic, so see that the topic's claims say what the line relies on.
- Every Explore entry has a recommendation file with every part filled in.
- No group is over its limit.
- The reasoning check in `references/reasoning.md` exits with 0. It runs again after the shortlist is written, and a shortlist that has not passed is not finished.

**The owner, in the conversation.** They choose, decline or leave each Explore entry, which settles the shortlist.

| Result | What it means |
| --- | --- |
| Chosen | Research may use that recommendation file, when the owner asks for research on it. The rest of its shortlist need not be settled |
| Declined | Later runs list it under Already decided |
| Left | It stays `suggested`, and must earn its place again in the next run |
