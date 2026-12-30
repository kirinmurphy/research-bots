# Changing this repository

- The product is the Markdown in `AGENTS.md`, `GOALS.md`, `setup/` and `stages/`, with the scripts in `stages/` and `_tools/` that its procedures run. `AGENTS.md` at the root is the map; `docs/`, `scripts/` and `.github/` maintain the repository and no action reads them.
- Keep the root map short. It holds rules for every action and a table from action to folder. Detail belongs in the stage's folder.
- Each stage is a numbered folder, `stages/NN-name/`. Its contract, `CONTEXT.md`, has four sections, in this order: `## Inputs` (a table of what it reads, marked working, setting or reference), `## Process` (numbered steps), `## Outputs` (what it writes, under `<storage>/<subject>/NN-name/`, which the contract writes as `<subject folder>/NN-name/`; intake writes under `<storage>/01-intake/`, because every subject shares its sources ([0028](adr/0028-store-each-source-once-for-every-subject.md))) and `## Check` (how the output is checked, by a script or by the owner, and what pass and fail mean). Sections for unusual cases can sit between or after them. Stable rules and templates the stage follows go in its `references/` folder; a stage reads only its own references, the previous stage's output and whatever else its Inputs name. Put rare cases, and any part that is read on its own, in their own reference, and say in the Inputs table when each one is read.
- A rule that two or more stages follow lives in `stages/_shared/`, and moves there when a second stage needs it ([0025](adr/0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md)). Before changing one, read each stage that names the file.
- `CONTEXT.md` is the name for a stage's contract, as in ICM; `AGENTS.md` is for the root map and `setup/` ([0022](adr/0022-name-each-stage-s-contract-context-md.md)).
- Keep rules that fit only one research subject out of `stages/`: they belong in the owner's subject file, which `setup/AGENTS.md` (Find the subject folder) describes ([0017](adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md)).
- When adding a stage, add its row to the map's Actions table and update the stage list in `GOALS.md`. The README links to both and repeats neither. When a change brings in a term a newcomer needs, add it to the README's list of words.
- `docs/workflow.html` is a hand-drawn overview of the stages for someone deciding whether to use the project. When a stage is built or the user's experience changes, update it in the same pull request.
- When planning or making a change that adds a stage or top-level folder, or moves files across folder boundaries, use the ICM architect skill if your agent has it. Where it disagrees with an ADR, the ADR wins. [Where this repository differs from ICM](icm.md) lists every difference that is on purpose; add to it when a change makes another.
- Personal settings live outside the repository, in `~/.config/research-bots/settings.yml`, read as `setup/AGENTS.md` describes. Add a new setting there and to `setup/settings.example.yml`, never as an ignored file in the repository.
- Add a script to a stage only when the stage shows a need a procedure cannot meet, and record that need in an ADR ([0008](adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)). Scripts that maintain the repository need no stage's need ([0015](adr/0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md)).
- A script that one stage uses lives in that stage's folder; one that several stages use lives in `_tools/<name>/`, and moves there when a second stage needs it; `scripts/` is for maintaining the repository ([0014](adr/0014-keep-scripts-that-several-stages-use-in-tools.md)). Tests sit beside the script in each case. Run every test with `python3 scripts/run_tests.py`, or one folder's by naming it, such as `python3 scripts/run_tests.py _tools/viewer`; CI runs the same command. The viewer's tests do not cover the page's own JavaScript, so open the built page after changing `template.html`.
- Check the Python with [Ruff](https://docs.astral.sh/ruff/), set up in `ruff.toml`: `uvx ruff@0.17.8 check`, or `pipx run ruff==0.17.8 check`. Either runs that version without installing it. CI runs the same version, so change it in `.github/workflows/test.yml` and here together. Its formatter is not used. An exemption (`# noqa: <rule>`) says why on the same line.
- Stored sources and findings are research content. Never commit them here; they belong in the storage folder.

## Keep the changelog and decision records current

Update both in the same pull request as the change they describe.

- **`CHANGELOG.md`**: add a line under `## [Unreleased]` for every change a user or developer would notice: a new stage, procedure or setting, changed behavior, a removal, a fix. Use the Keep a Changelog groups (Added, Changed, Deprecated, Removed, Fixed, Security), one line per entry, written for the reader, linking the PR or ADR. Skip edits with no visible effect and typo fixes.
- **`docs/adr/`**: write an ADR when a change is hard to reverse or shapes work that depends on it: a storage choice, a moved folder boundary, a changed file convention, or one approach picked over real alternatives. `docs/adr/README.md` has the full test. Start one with `scripts/new-adr.sh "Decision title"`, which also adds its row to the index.
- Never rewrite an accepted ADR's decision; write a new one that supersedes it, and raise it with the owner rather than silently diverging. A record for an approach no longer in use moves to `docs/adr/archive/` and keeps its number.
- When a plan's decision log gains an entry that meets the ADR test, write the ADR in the same change.

## Check before opening a pull request

```bash
git fetch origin
python3 scripts/check_repo.py
```

CI runs the same command in the required `test` jobs, so a pull request that fails it cannot merge. It checks:

- stage folders (all but `stages/_shared/`): named `NN-name`, each with a `CONTEXT.md` holding the four sections in order, and a row in the root map;
- links in every Markdown file; and, in the root map, `setup/AGENTS.md` and every file in `stages/`, that the repository paths in backticks, the scripts in commands and the section names given with a file exist;
- decision records: numbers, index rows, statuses, the links between records, and template text left in;
- this change, compared with `origin/main`: a change to `stages/`, `setup/`, `_tools/` or the root map needs a new line under `## [Unreleased]` in `CHANGELOG.md` (rewording an entry, moving one up from a release, or adding only a heading, comment, code block, empty bullet or quote, or `---` rule does not count), and adding, deleting or renaming a file in `stages/`, `setup/`, `_tools/` or `scripts/` needs a new ADR.

Only committed work counts for the last group. When a change rule does not apply, say why in any commit message of the pull request, on a line of its own; the check prints each reason it accepts:

```text
Changelog: none needed, because <reason>
ADR: none needed, because <reason>
```

If the work is already committed, an empty commit can carry the line: `git commit --allow-empty -m "Changelog: none needed, because <reason>"`.

A root map over 60 lines or a stage contract over 2,000 words only warns. A branch that is behind main can pass locally and fail in CI, which checks the branch merged with main; merge main in to see the same result.

The script cannot judge whether a change deserves an ADR, whether a fact is written in two places, or whether a newcomer can find their way. After adding or reshaping a stage, read through the repository with the "walk test" questions in the [published ICM skill](https://github.com/RinDig/icm-architect/blob/main/SKILL.md) in mind, treating the differences in [icm.md](icm.md) as intended. It needs no installation and is not a required step.
