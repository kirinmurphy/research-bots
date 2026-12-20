# 0014. Check the repository's own conventions with a script on every pull request

- Status: Accepted
- Date: 2026-12-20
- Amends: [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) (the limit on scripts covers the workflow's stages, not upkeep of the repository)

## Context

`docs/development.md` and `docs/adr/README.md` say how a stage folder is shaped, when the changelog gets a line, and how decision records are numbered, indexed and linked. Nothing enforced those rules: they held only while an agent remembered them. A trial on main found every rule already kept, so checks could start strict with nothing to clean up.

ADR 0008 allows a script only when a stage shows a need a procedure cannot meet. That rule keeps the workflow plain Markdown; it was not written about scripts that maintain the repository, which no action reads.

## Options considered

- **A script in this repository, run by the required CI jobs and by the same command locally (chosen)**: one small standard-library file, no new tool to vet, and failures block merging with no ruleset change.
- **Third-party changelog, ADR or link tools**: rules here are specific to this layout, and each tool would need vetting.
- **The published ICM skill's scripts**: not vetted, and they check ICM's layout rather than the differences ADR 0009 records.
- **A Git hook, or CI only**: a hook is skipped by anyone who has not installed it; CI only means finding out after pushing.
- **Skipping a rule by a pull request label or description line**: a label needs the owner; agents that write their own description skip a template. A commit message line stays in history.

## Decision

- `scripts/check_repo.py` checks stage structure, links and paths, and decision records, and fails a pull request that changes the product without a changelog line, or adds, deletes or renames a file in `stages/`, `setup/`, `_tools/` or `scripts/` without a new record.
- Either change rule is skipped by a commit message line with a reason: `Changelog: none needed, because <reason>` or `ADR: none needed, because <reason>`. The script prints every reason it accepts.
- Length limits on the root map and stage contracts only warn.
- `scripts/new-adr.sh` adds the record's index row, so two open pull requests with the same number conflict in the index.
- ADR 0008's limit on scripts applies to the workflow's stages. Scripts in `scripts/` maintain the repository and need no stage's need, though adding one still asks the ADR question.

## Consequences

- A pull request that breaks a checkable rule cannot merge, and the message names the file to fix.
- Whether a change deserved a record stays a human judgment; the script only asks when files are added, moved or deleted. A decision made by editing existing files is not asked about.
- Exemption lines could become a habit. If most pull requests carry one, narrow the rule.
- The rules about the change compare with `origin/main`, so a local run needs `git fetch origin` first, and a branch behind main can pass locally and fail in CI until it is updated.

## Links

- `docs/development.md`, which describes the check and the exemption lines
- [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md), [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md)
