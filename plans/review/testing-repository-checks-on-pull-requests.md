---
id: ruqf4113
next_action: Approve pull request 9 at its reviewed commit in /plan-review, then merge it and run /plan-close
blocked_by: []
depends_on: [m4t8zq2v]
related: [p7w3kd9x, 49b211vz]
reviewed_commit: cd46227bf253b7362e3931f302b2975bbd1235e5
worktree: jovial-turing-e0f9be
case_study: skip
---

# Every pull request is checked for stage structure, a changelog line and sound decision records

## Summary

The repository's own rules say how a stage folder is shaped, when the changelog gets a line, and how decision records are kept. Today those rules hold only when an agent remembers them. This plan adds one small script that checks them, run by the same command on a contributor's computer and in the CI jobs main already requires.

Whether a change deserves a decision record stays a human judgment. The script only makes sure the question is asked when files are added, moved or deleted.

## Terms

| Term | Meaning here |
| --- | --- |
| ICM | [Interpretable Context Methodology](https://arxiv.org/html/2603.16021v2): numbered stage folders, each with a written contract. This repository follows it, with the differences recorded in ADR 0009 |
| Stage contract | The `AGENTS.md` in a stage's folder, saying what the stage reads, does and writes, and how its output is checked |
| Root map | `AGENTS.md` at the top of the repository, which sends an agent to the right folder |
| ADR | Architecture Decision Record: one numbered file in `docs/adr/` per significant decision |
| Index | The table in `docs/adr/README.md` that lists every ADR |
| Exemption line | A line in a commit message that says why a rule does not apply to this pull request |

## Context

### Current state

This describes main at `cd46227`, after the intake check plan (pull request 5) and the Ruff and script fixes (pull request 6) merged.

| Rule | Written in | Enforced by |
| --- | --- | --- |
| Stage folders are `stages/NN-name/` with the four contract sections, the last being `## Check` | `docs/development.md`, ADR 0009 as amended by 0013 | Nothing |
| Each stage has a row in the root map, and the map stays short | `docs/development.md` | Nothing |
| A noticeable change gets a line in `CHANGELOG.md` | `docs/development.md` | Nothing |
| ADR numbering, statuses, index rows, and links between records | `docs/adr/README.md` | `scripts/new-adr.sh` picks the number; the author adds the index row by hand |

`.github/workflows/test.yml` has two jobs. `test`, run as `test (3.9)` and `test (3.13)`, runs three test folders: `archive/v1/tests`, `stages/01-intake/check` and `stages/01-intake/viewer`. `ruff` runs Ruff 0.17.8 with the rules in `ruff.toml`, which add Ruff's security rules (`S`) to its defaults. Main's ruleset requires the two `test` checks, not `ruff`. It does not require a branch to be up to date before merging, so a pull request can merge on a check that ran before the latest change to main.

### What a trial of the rules showed

A throwaway script, a word count and a read of the files tried the proposed rules on commit `c652a50`:

| Question | Result |
| --- | --- |
| Do all seven ADRs agree with their index rows on title, status and date? | Yes |
| Do all supersedes and amends links point back? | Yes |
| Are ADR numbers unique and unbroken from 0006, with valid statuses and no template text left? | Yes |
| Does the one stage have a valid folder name, a row in the root map, and its three current sections? | Yes |
| Do links and repository paths resolve in the live Markdown files? | Yes, apart from placeholders such as `stages/NN-name/` |
| Would any of the four merged pull requests have failed the changelog rule or the ADR question? | No |
| What happens when two branches both add ADR 0013 and its index row? | The index has a merge conflict |

On 2026-12-20 the link and path rules were tried again on main at `cd46227` and on the parsing branch at `9a53184`, and the ADR links were read by hand: nothing to fix. Both stages now have the four sections. ADRs run from 0006 to 0013 on main, and the parsing branch adds 0014.

So the rules can start strict with nothing to clean up. The one exception is the length warning for a stage contract, whose limit is raised under Structure rules, because intake's contract grew past the first one.

## Goals

- A pull request that breaks a checkable rule cannot merge, and the message says which file to fix and how.
- Skipping the changelog rule or the ADR question takes one line with a reason, which stays in the Git history.
- The same command runs before and after pushing. It gives the same answer when the branch is committed and up to date with main.
- Starting an ADR also adds its index row.

## Non-goals

- Judging whether a stage's instructions are good, or whether a decision deserved an ADR.
- Checking stored sources or findings, which live outside this repository.
- Checking `archive/v1/`, which is frozen.
- Flagging the differences from ICM that ADR 0009 records: contracts named `AGENTS.md`, and content stored outside the repository.
- Installing the published ICM skill or reusing its scripts.

## Dependencies

- **The intake check plan (`m4t8zq2v`) has landed** (pull request 5). `stages/01-intake/AGENTS.md` on main has `## Check` after `## Outputs`, and `docs/development.md` names the four sections.
- **The parsing plan (`p7w3kd9x`) is affected, not required.** It is being built in pull request 7. Its `stages/02-parsing/AGENTS.md` has all four sections and a row in the root map. Checked on 2026-12-21 against main with this branch merged, its branch (at 9a53184) fails twice: its record must be renumbered from 0014 (taken on main) to 0016, and it changes `stages/02-parsing/` and `AGENTS.md` without a `CHANGELOG.md` line or exemption line. Both are real gaps on that branch, not false alarms.
- **The review page plan (`49b211vz`, "Every stage can build the review page without depending on intake's folder") is affected, not required.** It moves the page builder to a new top-level folder, `_tools/viewer/`, for scripts that several stages use. The rules about the change below watch `_tools/` too, and the path rule reads the list of top-level folders from Git, so it covers `_tools/` without a change. Either order works.

All three plans add a row at the end of the ADR index and edit the script bullets in `docs/development.md`, so whichever lands later merges main in and renumbers its record, as described under Two open pull requests with the same number.

## Proposed design

### One script

```text
scripts/
  check_repo.py          the checks; reads only, standard library only, Python 3.9 or newer
  test_check_repo.py     tests for the checks and for new-adr.sh
  new-adr.sh             existing; now also adds the index row
```

```bash
git fetch origin
python3 scripts/check_repo.py
```

```mermaid
flowchart TD
    A[Run check_repo.py] -->|reads files| B[Structure rules]
    A -->|reads files| C[ADR rules]
    A -->|compares with origin/main| D[Rules about this change]
    B -->|report| E{Any failure?}
    C -->|report| E
    D -->|report| E
    E -->|yes| F[List every failure with its fix; exit 1]
    E -->|no| G[Print warnings and accepted exemptions; exit 0]
```

The structure and ADR rules read the files as they are now. The rules about the change compare committed work only: everything since the branch left `origin/main`. If `origin/main` cannot be found, the script fails and says to fetch it, because passing would hide the skipped rules.

On a pull request, GitHub checks out the branch already merged with main. A branch that is behind main can therefore pass locally and fail in CI, for example when main has since moved a file the branch links to. Updating the branch shows the same failure locally.

On main itself there is no difference to compare, so only the first two groups have anything to check.

### Structure rules

| Rule | Level |
| --- | --- |
| Every folder in `stages/` is named `NN-name`, and no two share a number | Fails |
| Every stage folder has an `AGENTS.md` with the headings `## Inputs`, `## Process`, `## Outputs` and `## Check` | Fails |
| Every stage has at least one row in the root map's table naming `stages/NN-name/` | Fails |
| Relative links resolve in every Markdown file outside the top-level `archive/`. Files in `docs/adr/archive/` are checked | Fails |
| Repository paths in backticks resolve in the root map, `setup/AGENTS.md` and each stage's `AGENTS.md` | Fails |
| The root map is over 60 lines (43 today) | Warns |
| A stage's `AGENTS.md` is over 2,000 words (1,748 in intake today, 811 in parsing) | Warns |

What counts as a link or path:

- A repository path is a whole code span that starts with one of the repository's folders, such as `stages/` or `docs/`, and has no spaces or `<placeholders>`. Commands and `<storage>/...` paths are therefore ignored.
- Links inside code blocks and code spans are examples and are ignored, as are web addresses. For a link to a heading, only the file is checked.
- Files come from Git's list of tracked and new files, so ignored folders and other worktrees are never read. A file deleted but not yet committed is skipped.

In CI, a warning is printed in GitHub's `::warning::` format, so it appears on the pull request.

### ADR rules

All of these fail:

| Rule | Detail |
| --- | --- |
| Numbers are unique and have no gaps | Counting starts at 0006, because 0001–0005 live in an earlier repository, as the index explains. Archived records count |
| Files and index rows match one to one | The row links to the file that exists, and rows are in number order |
| Title, status and date agree between file and row | Linked records are compared by number, because the paths differ from `docs/adr/archive/`. An escaped vertical bar in a row matches a plain one in the title |
| The heading's number matches the file name | |
| The status is valid | `Proposed`, `Accepted`, `Deprecated` or `Superseded by [NNNN](...)`, optionally followed by `; amended by` and one or more links separated by commas |
| Links between records go both ways | `Supersedes` pairs with `Superseded by`, and `Amends` with `amended by`. Records before 0006 are skipped |
| No template text is left | A line of `docs/adr/template.md` that still appears unchanged, read from the template itself so the two cannot drift. Blank lines, headings and `- Status: Proposed` are allowed |

### Rules about the change

| When a pull request | It needs | Or this line in any of its commit messages |
| --- | --- | --- |
| Changes anything in `stages/`, `setup/`, `_tools/`, or the root map | A new line of text under `## [Unreleased]` in `CHANGELOG.md`; rewording an entry, moving one up from a release, or adding only a heading, comment, code block, empty marker or `---` rule does not count. A new entry still counts when an older one moves down into a release | `Changelog: none needed, because <reason>` |
| Adds, deletes or renames a file in `stages/`, `setup/`, `_tools/` or `scripts/` | A new file `docs/adr/NNNN-*.md` | `ADR: none needed, because <reason>` |

- `_tools/` does not exist yet; the review page plan adds it. Watching a folder that is missing costs nothing.
- `GOALS.md` is left out on purpose: its stage list changes together with a stage, which already triggers the rule.
- Anyone who can commit to the pull request can write the line. The script prints each reason it accepted, and the owner sees it before merging.
- A line with no reason is refused.
- If the work is already committed, an empty commit can carry the line: `git commit --allow-empty -m "Changelog: none needed, because <reason>"`.

Where the ADR question falls short:

| Case | Effect |
| --- | --- |
| Adding a small reference file or a test file | Nags: the author writes one line |
| A decision made by editing existing files, such as changing a pinned tool | Missed: nothing asks |

Asking on every procedure edit would miss less, but most pull requests would need the line, and it would become a habit rather than a thought.

### Starting an ADR

`scripts/new-adr.sh` also adds the row to the end of the index table, with the status `Proposed` and today's date. It escapes a `|` in the title. If it cannot find the table, it stops before creating anything. The author still changes the status in both places, and the check catches a mismatch.

### Two open pull requests with the same number

Each must add its index row at the same place in the same table, so once one merges, GitHub reports a conflict on the other and blocks it. Whoever resolves the conflict renumbers the later record. If they keep both rows, the next run fails on the duplicate number. This needs no change to main's ruleset.

### In CI

The existing `test` job gains two steps, and its checkout fetches full history so the script can compare with main:

```yaml
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      # ...existing Python setup and test steps...
      - run: python3 -m unittest discover -s scripts
      - name: Check stage structure, changelog and decision records
        run: python3 scripts/check_repo.py
```

The job names stay the same, so failures block merging with no ruleset change. Both jobs run the checks, so a warning can appear twice.

The existing `ruff` job also reads the new files. Calling `git` from Python trips Ruff's security rules S603 and S607, so each call carries a `# noqa` that says why on the same line, as `docs/development.md` asks: the arguments are fixed, and `git` is found on `PATH` like any developer tool. The tests already have S603 exempted in `ruff.toml`.

## Implementation plan

- [x] Confirm the Current state still matches main, and note whether the parsing plan (pull request 7) or the review page plan has landed. Run the script on main merged with each open branch once it exists
- [x] Write `scripts/check_repo.py` and `scripts/test_check_repo.py`, test first for each rule
- [x] Make `scripts/new-adr.sh` add the index row, with tests
- [x] Run Ruff on the new files with the version CI uses, `uvx ruff@0.17.8 check`, and give each `noqa` its reason
- [x] Record the decision with `scripts/new-adr.sh`: conventions are enforced by a script in this repository, and exemptions are lines in commit messages. Say that ADR 0008's limit on scripts covers the workflow's stages, not upkeep
- [x] Update `docs/development.md` and `docs/adr/README.md` as listed under Documentation impact
- [x] Commit the `.github/workflows/test.yml` change on its own, and ask the owner to push the branch, because the GitHub bot token cannot push workflow changes
- [x] After the owner's push, add the changelog line and push it as the bot. Main's ruleset wants approval from someone other than the last person to push, so the owner's push should not be the last one
- [x] Read the CI output and confirm the checks compared this branch with main

## Validation

### Automated

`python3 -m unittest discover -s scripts` passes on Python 3.9 and 3.13, and `uvx ruff@0.17.8 check` passes. The tests build small repositories in temporary folders and run the script as a command, checking its exit code and message:

- a valid repository passes;
- each failing rule in the tables above, with one broken example each;
- each warning, which still exits 0;
- placeholders, commands, web links, code examples and top-level `archive/` files, none of which are flagged;
- a record with two amendments, and one whose title contains `|`, both accepted;
- a procedure change with a changelog line, with an exemption line, with an exemption line that gives no reason, and with neither;
- a file added, deleted and renamed, each with and without a new ADR; moving an old record to `docs/adr/archive/` does not count as a new one;
- a change under `_tools/` triggers both rules, and `_tools/` is not judged as a stage folder;
- no difference from main, main missing, and a branch merged with a main that has moved ahead, where only the branch's own changes count;
- `new-adr.sh` adds a row that passes the index rules, handles `|` and `/` in a title, and creates nothing when the index table is missing.

### Acceptance criteria

- For a committed branch that contains the current main, the command gives the same result locally and in CI.
- The implementation pull request passes its own checks, in both required jobs, and the `ruff` job passes.
- Run on main merged with the parsing branch, and with the review page branch once it exists, the script passes, apart from the ADR number clash between open branches that the index conflict already catches.
- Each failure message names the file and what to change.
- The script never writes a file or goes online.

## Not tested

- [x] In the pull request's CI run, the new step compares the branch with main — Verified by agent 2026-12-21 at 75625dd: `gh run view --repo kirinmurphy/research-bots 50829571644 --log` → in `test (3.9)` and `test (3.13)` checkout fetched `main -> origin/main`, `discover -s scripts` ran 63 tests, and the check step printed `All repository checks passed.`; all three jobs passed (run 50829483419 at 75ff34b passed the same way)

## Post-merge checks

- [x] The `Tests` run that the merge starts on main passes, including the new check step. Run `gh run list --repo kirinmurphy/research-bots --branch main --limit 1`. Expected: `completed` and `success`. Needs the merge: it checks the run on main itself, where there is no difference to compare. — Verified by agent 2026-12-21 at 81855cc9627e2d1814d85ef3a0f68075cd34a546: `gh run list --repo kirinmurphy/research-bots --branch main --limit 1` → run 50960538965 (`Tests`) at 81855cc, `completed` and `success`

## Documentation impact

| Document | Update |
| --- | --- |
| `docs/development.md` | Replace the reminder before opening a pull request with the check command, the two exemption lines, and what only warns. Give the test command, `python3 -m unittest discover -s scripts`, beside the other test commands. Remove the instruction to add the index row by hand. Limit the rule that a script needs a stage's need, and an ADR, to scripts for stages; the review page plan rewrites the neighbouring bullet on where a script goes, so merge with whichever landed. Add the occasional read-through described below |
| `docs/adr/README.md` | Say the script adds the row. Add `amended by` to the statuses, and say that `Supersedes` and `Amends` lines need a link back. Say how to renumber after a conflict |
| `docs/adr/` | One new record and its row |
| `CHANGELOG.md` | One line: pull requests are checked for stage structure, a changelog line and sound decision records |

`README.md`, `GOALS.md` and the root map do not change: no action for the agent changes.

### An occasional read-through

A script cannot see whether a fact is written in two places, whether a map has started to hold detail, or whether a newcomer can find their way. The "walk test" in the [published ICM skill](https://github.com/RinDig/icm-architect/blob/main/SKILL.md) is a good list of such questions. `docs/development.md` gains one line: after adding or reshaping a stage, read through the repository with those questions in mind, and treat the differences in ADR 0009 as intended. It needs no installation and is not a required step.

## Risks

| Risk | Response |
| --- | --- |
| Exemption lines become automatic | Reasons are printed and kept in history. If most pull requests carry one, narrow the rule |
| A pull request weakens the script that checks it | The owner reviews every pull request, and a change to `scripts/check_repo.py` is visible there |
| A path rule flags harmless text | The rule covers only whole code spans in the map, setup and stage contracts; the trial found no false alarms there |
| A squash merge rewrites commit messages | The check has already run by then; keep the line in the squash message to keep the reason in history |
| The script grows into a framework | Each rule is a plain function in one file. A new rule needs a real mistake it would have caught |

## Open questions

None.

## Decision Log

Settled with the owner on 2026-12-18:

| Decision | Chosen | Not chosen |
| --- | --- | --- |
| Plan prefix | The built-in `testing`, because the store's own prefixes are all workflow stages | A new `upkeep` prefix |
| Strict or advice | Facts fail; length limits warn | Root map length also fails; everything warns |
| Skipping a rule | A line with a reason in a commit message, written by any contributor | A line in the pull request description; a label only the owner adds |
| ADR question | Asked when files are added, deleted or renamed | Asked on every procedure edit; a pull request template, which agents that write their own description skip |
| CI job | The existing required jobs | A separate job, which needs a ruleset change |
| Local run | The same command, documented | A Git hook; CI only |

Chosen while writing:

| Decision | Reason |
| --- | --- |
| Write the link check here rather than reuse `scripts/links.py` from the ICM skill | That script has not been vetted, and the rule here is small and specific to this layout |
| No third-party changelog or ADR tools | The rules are specific to this repository, and the owner is wary of unvetted tools |
| No rule that branches must be up to date before merging | The index conflict already catches two records with one number |

Chosen while promoting, on 2026-12-20:

| Decision | Reason |
| --- | --- |
| Warn on a stage contract over 2,000 words, not 1,500 | Intake's contract grew to 1,748 words when its Check section and the cases for failed copies were added. At 1,500 the warning would show on every run from the first, and a warning that always shows is ignored |
| Watch `_tools/` in both rules about the change | The review page plan makes it the home of scripts several stages run, which are part of the product |

Chosen while implementing, on 2026-12-20:

| Decision | Alternatives | Reason |
| --- | --- | --- |
| Check that a contract's four sections come in order, not only that they exist | Presence only | `docs/development.md` already requires the order, both stages keep it, and the message says how to fix it |
| Accept `and` before the last of several amendment links, as well as commas | Commas only, and ask the review page branch to change | The review page branch (pull request 8) writes `[0013](...) and [0014](...)`, as plain English and 0013's own Amends line do. Editing another plan's branch is out of scope, and accepting both forms loses nothing |
| ADR 0014 amends 0008 | A plain link to 0008 | It narrows 0008's limit on scripts to the workflow's stages, which is an amendment, so the back-link rule applies |
| Two changelog lines, Added and Changed | One line | The new check and the `new-adr.sh` change are different kinds of change under Keep a Changelog |
| Link targets resolve against Git's file list, so a link to an ignored file fails | Resolve against the disk | The result then matches CI, which has no ignored files |
| This branch's record is ADR 0015 | Keep 0014 and renumber main's | Main's 0014 merged first; the index conflict did its job, and the later record takes the next number |
| The owner pushed the workflow commits, then the bot pushed the changelog line last (75625dd) | — | User decision, relayed 2026-12-21: the owner pushed `dcdbc97..75ff34b` |
| Ruff run with `pipx run ruff==0.17.8 check` | `uvx ruff@0.17.8 check` | uv is not installed here; `docs/development.md` names both |

Chosen in review, on 2026-12-21:

| Decision | Alternatives | Reason |
| --- | --- | --- |
| The changelog rule needs a new line of text under `## [Unreleased]` | Any change to `CHANGELOG.md`, as first written; any added line anywhere in the file | User decision, 2026-12-21, on a review comment: "Added Unreleased line". It matches `docs/development.md`, which asks for a line under Unreleased |
| New entries are counted against main's Unreleased entries whose text left the changelog, with comments and code removed | Require more Unreleased lines than main; read the diff for added lines | A diff or a line count lets a reworded entry pass, or fails a new entry when an older one moves into a release. Removing one entry and adding another nets zero, and the exemption line covers it |
| `new-adr.sh` reads code blocks exactly as `check_repo.py` does | Any fence line toggles a block | Otherwise it can write the row into an example index table that the check ignores |
| A backtick path counts as a repository path when its first folder exists on `origin/main` too | Only folders in the current files | A change that removes the last file in a top-level folder would otherwise stop checking paths into it |

## Completion

Closed on 2026-12-21. Pull request 9 merged into main as 81855cc, whose tree is identical to the approved commit ac28e32. Every pull request now runs `python3 scripts/check_repo.py` in the required `test` jobs: it checks stage structure, links and paths, the ADR index, a changelog line under Unreleased, and the ADR question when files are added, deleted or renamed, with exemption lines for the last two. `scripts/new-adr.sh` adds the index row, and ADR 0015 records the decision. The `Tests` run on main after the merge passed with the new check step.

## Review

### Findings

- [x] Workflow change missing from the branch — committed on its own (7ddd739); the owner pushes it
- [x] Review page branch's `amended by [a] and [b]` statuses rejected — accepted `and` (dcdbc97)
- [x] A footnote definition was read as a broken link — skipped `[^...]:` definitions, with a test (b75b0ff)
- [x] A link to the repository root (`../` from `docs/`) was reported as going nowhere — the root counts as a folder, with a test (65f3e8a)
- [x] A row with an unescaped `|` in its title was dropped silently, giving a misleading "no row" message — named, with a test (65f3e8a)
- [x] Only the first accepted exemption reason was printed, though the docs say each is — all are printed, with a test (19681f4)
- [x] `new-adr.sh` left the index with the temporary file's permissions — writes it back in place, with a test (19681f4)
- [x] The plan still recorded the owner's push as a blocker after it happened — Not tested entry cleared, open question closed, tasks and next_action updated (plan record)
- [x] Review pass 2 (blocking, fix): the changelog rule accepted a reworded Unreleased entry, and every entry is under Unreleased here — compares the section with main's, with tests (189db1d)
- [x] Review pass 4 (actionable, fix): deleting a comment from an old entry counted as a new entry, and `new-adr.sh` closed a code block on any fence line — compares text with comments removed; fences read as the check does, with tests (b486f98)
- [x] Review pass 5 (actionable, fix): the check opened a code block after a tab, `new-adr.sh` did not — spaces only, as in CommonMark, with a test (21add64)
- [x] Review pass 6 (actionable, fix): a closing fence accepted any Unicode space, `new-adr.sh` failed on CRLF, and stacked empty markers counted as entries — spaces or tabs only, `\r` tolerated, markers stripped repeatedly, with tests (ac28e32)

### Verification

Review, 2026-12-21 (the first Validation Loop entries follow):

- Base synchronized: main at 8fceef3, nothing new to merge (sync-base `up-to-date` at 0316364)
- Review Validator pass 1 at 0316364 (fresh-context subagent): no blocking or actionable findings; one note, left as a note
- Fixes from pull request review comments: 065a643 (five parsing gaps) and 03f0f21 (changelog rule, the user's decision); each has a test that failed before the fix
- CI at 065a643 and at 03f0f21: `test (3.9)`, `test (3.13)` and `ruff` passed
- Review Validator pass 2 at 03f0f21: one blocking finding, fixed in 189db1d (below); two notes, left as notes
- `python3 -m unittest discover -s scripts` → 69 tests OK, `python3 scripts/check_repo.py` → passed, `pipx run ruff==0.17.8 check` → passed, at 189db1d
- Review Validator pass 3 at 189db1d: clean, three notes; the docs note was fixed in ba41db6 (wording only)
- CI at ba41db6: `test (3.9)`, `test (3.13)` and `ruff` passed
- CodeRabbit's second review, at ba41db6: three comments fixed in 753536e (comments and code are not entries; a new entry counts when an older one moves into a release; `new-adr.sh` skips fenced examples); `## \[Unreleased\]` with escaped brackets skipped, since this repository never writes it and the rule fails rather than passing
- Review Validator passes 4 at 753536e, 5 at b486f98 and 6 at 21add64: findings fixed, as listed under Findings
- Review Validator pass 7 at ac28e32 (fresh-context subagent): clean
- `python3 -m unittest discover -s scripts` → 77 tests OK, `python3 scripts/check_repo.py` → passed, `pipx run ruff==0.17.8 check` → passed, at ac28e32
- CI at ac28e32 (the reviewed commit): `test (3.9)`, `test (3.13)` and `ruff` passed
- Base re-synchronized before the Result: main still at 8fceef3 (sync-base `up-to-date`)
- Approval: the user replied "Approve ac28e32" in the /plan-review session on 2026-12-21, after the review packet for that commit; merge readiness passed

Validation Loop:


- Pass 1 (fresh-context subagent) at 99725e5: two findings, both fixed
- Main merged with the parsing branch (pull request 7, at 9a53184): fails only on the expected 0014 clash with this branch, and on a missing changelog line on that branch itself (it changes `stages/02-parsing/` and `AGENTS.md` without `CHANGELOG.md`)
- Main merged with the review page branch (pull request 8, at 0997cc9): passes at dcdbc97
- Pass 2 at 7ddd739: one finding, fixed. Pass 3 at b75b0ff: one finding and one note, both fixed. Pass 4 at 65f3e8a: one finding and two notes, fixed (fresh-context subagents)
- Pull requests 8 and 10 merged into main (9255b2d) and took ADR 0014, so this branch's record became 0015 when main was merged in (75ff34b). The conflicts in the index, `docs/development.md` and the workflow were resolved by keeping both sides; after the merge `python3 scripts/check_repo.py` passes, and the `scripts`, `_tools/viewer` and `stages/01-intake/check` tests pass
- Pass 5 at 75ff34b/75625dd: no code findings; one plan-record finding and one note, both fixed
- Validation: clean on pass 6 at 75625dd (fresh-context subagent)
- CI at 75625dd (run 50829571644): `test (3.9)`, `test (3.13)` and `ruff` pass
- Main (9255b2d) with this branch, merged with the parsing branch (9a53184): fails on that branch's ADR number (0014, now 0016) and its missing changelog line, as described under Dependencies

Closure, 2026-12-21:

- Main fast-forwarded from 8fceef3 to 81855cc9627e2d1814d85ef3a0f68075cd34a546 (`roborepo delivery update-main`)
- Absorbing commit: 81855cc9627e2d1814d85ef3a0f68075cd34a546
- `git diff ac28e32 81855cc` is empty: the merged tree is the approved commit's tree
- CI at 81855cc (run 50960538965, `Tests`): passed; this stands in for the completion gate
- Approval: `roborepo plans approval` → `fresh`, branch tip ac28e32 equals the approved commit, no authored commits after it
- Docs of record checked on main at 81855cc: `docs/development.md` gives the check command, both exemption lines, the `scripts` test command and the read-through; `docs/adr/README.md` says the script adds the row, describes `amended by` and back-links, and lists 0015; `CHANGELOG.md` has the Added and Changed lines under Unreleased
- Plan validator: no findings
- Not verified: nothing outstanding

### Result

- Status: complete
- Reviewed implementation commit: ac28e3203532a7fcea209d412f8bbfc93e36d74c
- Base commit: 8fceef39d51d45c757efaf4f88155ff69ca47350

### Approval
- Decision: approved
- Reviewed implementation commit: ac28e3203532a7fcea209d412f8bbfc93e36d74c
- Confirmed by: human
