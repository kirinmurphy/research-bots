# Project profiles

A profile is a short file about one project the owner wants to apply findings to: where its work is kept, its goals, its measurements and its past decisions. Ranking matches claims to it, so a wrong profile makes every shortlist wrong in the same way.

## The file

`<subject folder>/03-ranking/projects/<project>.md`, one for each project under `## Projects` in `subject.md`. `<project>` is the name there, in lower case with hyphens. This example is invented:

```markdown
# Project: Parcel tracker

- Repository: ~/code/parcel-tracker
- Updated: 2026-12-28
- Open work is in: plans/ on the branch origin/plans
- Decisions are in: the same plans, closed ones included, and docs/adr/

## Goals

- Works without a paid service (docs/goals.md)

## Measurements

- Requests per day: 4,100 on 2026-12-28, from `make usage-report`

## Already decided

- No hosted queue: too costly for the load. Archived plan p7w2, 2026-11-02

## Owner's corrections

- The courier contract ends in March; ignore ideas that depend on it.
```

| Part | Rule |
| --- | --- |
| `Repository` | The project's folder on this computer |
| `Updated` | The date of the last run that brought the profile up to date |
| `Open work is in` | Where to find what the project is working on now, with the branch when it is not the one checked out. Name what the project does use, such as an issue list, or write `none`. Do not copy the work itself in: it changes daily, and each run reads it fresh |
| `Decisions are in` | Where past decisions are recorded, closed plans included, or `none` |
| `## Goals` | What the project is for and what it rules out, one line each, with the file it comes from |
| `## Measurements` | Numbers the project tracks, each with its value, its date and the exact read-only command that prints it. Say what the number counts, as the command defines it, so that nobody takes it for more. Add how much it covers when the command says, such as `over 30 days`. A count of cases above a median says nothing, since half always are. Write `None.` when there are none |
| `## Already decided` | What the owner has turned down or settled, no wider than the decision says, one line each, with the reason, the place and the date. A plan dropped for another reason, such as low priority, is not a "no": leave it out |
| `## Owner's corrections` | The owner writes here, or tells you what to add. Never change it otherwise. It wins over the rest of the file, except that a line reopening an idea does not override a later decision. Write `None.` when there are none |

## Draft a new profile

1. Find the project's folder. If you do not know where it is, ask the owner.
2. Fetch there, as "Commands you may run in a project" says, then read its README and its goals. Look for a plans folder or a branch that holds plans, decision records, and a command that reports usage or cost. Ask the owner about whatever you cannot find.
3. Read the reasons its closed plans were dropped, and put the ones that turned an idea down under `## Already decided`. A search is enough; do not read every closed plan.
4. Under `## Measurements`, list each command with `not run yet` in place of a value. Do not run one the owner has not seen.
5. Show the owner the whole draft, say that every run will repeat those commands, and wait for their corrections.
6. Once they agree, run the commands, fill in the values and write the file. This happens once for each project.

## Bring a profile up to date

Do this at the start of every run, without asking the owner:

1. Fetch in the project, as "Commands you may run in a project" says, so that plans on a branch are current. If it fails, carry on with what is there and say in the report how old it is, or whether `git ls-remote` shows that it is current.
2. Check that `Open work is in` and `Decisions are in` still name where the project keeps them, and correct a place that moved. If you cannot find the new place, say so in the report. Then read the goals again and correct `## Goals` where they changed.
3. Run each command under `## Measurements` again and write the new value with today's date. If one fails, keep the old value with its date and say so in the report. If it now covers clearly more or less than before, say that the two values cannot be compared, and do not call the change an improvement.
4. Set `Updated` to today.

Later in the run, when the search for past decisions finds one that is not listed, add it under `## Already decided`.

The report lists every change to a profile except new dates, and new values of the same measurement in one line.

## Commands you may run in a project

Never change a project. Run only:

- `git fetch --no-tags --refmap= <remote> '+refs/heads/*:refs/remotes/<remote>/*'`, which updates only Git's copy of the remote. Do not run a plain `git fetch`: a project's own settings can make it overwrite a local branch;
- Git commands that only read or search, such as `git log`, `git show`, `git grep` and `git ls-tree`, and commands that only read or search files;
- a tool's own version command, such as `git --version`, when a fact depends on it;
- the commands listed under `## Measurements`, once the owner has agreed to them.

Fetching does not move the project's own branches. Read plans and decisions kept on a branch from Git's copy of the remote, such as `origin/plans`, with `git show` or `git grep`. When the local branch has commits that copy lacks, read those too and say so in the report. Read the local branch when the remote has no such branch; that copy can outlast a branch the remote dropped, and `git ls-remote --heads <remote> <branch>` shows whether it is still there. When the plans are on the branch that is checked out, read the files in the folder, and also what Git's copy of the remote has that the folder lacks.

When none of these can read a project's open work, such as an issue list kept online, say in the report that it was not read.

To add a new measurement command, propose it in the report and wait for the owner's yes.
