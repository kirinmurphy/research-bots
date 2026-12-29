# 0009. Shape stages as numbered folders with input, process and output contracts

- Status: Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md), [0014](0014-keep-scripts-that-several-stages-use-in-tools.md), [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md), [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md), [0021](0021-answer-one-question-about-a-chosen-suggestion-from-primary-sources.md), [0022](0022-name-each-stage-s-contract-context-md.md) and [0025](0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md)
- Date: 2026-12-14
- Amends: [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) (where stage folders live and where the storage path is kept)

## Context

[0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) put each stage in a top-level folder (`intake/`) and kept each person's storage path in an ignored file inside it (`intake/storage.local.md`). Walking through it, the owner raised three problems:

- Stage folders sat beside repository upkeep (`docs/`, `scripts/`, `archive/`, CI), so the root mixed the product with its maintenance.
- An ignored file in the repository is not copied into a new clone or worktree, so each checkout lost the setting.
- The owner wants the layout to follow Interpretable Context Methodology (ICM, [Van Clief and McDermott](https://arxiv.org/html/2603.16021v2)): numbered stage folders, each with a contract of inputs, process and outputs, stable reference files kept apart from per-run working files, and a human review point at each stage boundary.

The owner also wants the workflow reusable by other people, so content must stay out of the repository. ICM keeps each stage's output inside the workspace; here that would mix one person's sources with the shared procedures.

## Options considered

- **Storage path in an ignored file in the repository** (0008): simple, but lost in every new worktree or clone.
- **An environment variable**: works across checkouts, but agent apps do not always see variables set in a shell profile.
- **A settings file in the home folder, with an environment variable to override it**: covers one-off runs against another folder, but gives the same setting two places and nothing needs it yet.
- **A settings file in the home folder only (chosen)**: one place, which every checkout reads.
- **Stage outputs inside the repository, as ICM shows**: one folder holds everything, but it mixes content with the workflow and stops others reusing it.
- **Stage outputs in the storage folder, one subfolder per stage (chosen)**: keeps ICM's handoff (a stage reads the previous stage's output) while the repository holds only the workflow.
- **Stage files named `CONTEXT.md`, as ICM does**: faithful to the paper, but agent tools other than Claude look for `AGENTS.md`. Kept `AGENTS.md`, with ICM's contract shape.
- **Splitting the map into identity (`AGENTS.md`) and routing (`CONTEXT.md`)**, as ICM's layers 0 and 1 do: both parts are a few lines; one file is easier to follow. Not done.

## Decision

- Stages live in numbered folders under `stages/` (`stages/01-intake/`). The root keeps the map (`AGENTS.md`, where agent tools load it), `GOALS.md` and `README.md`; `docs/`, `scripts/`, `archive/` and `.github/` maintain the repository and no action reads them.
- Each stage's `AGENTS.md` has `## Inputs`, `## Process` and `## Outputs`. Stable rules and templates the stage follows go in its `references/` folder.
- Content lives in the storage folder, one subfolder per stage named like the stage (`<storage>/01-intake/`). A stage reads the previous stage's subfolder; the owner reviews each output before the next stage uses it.
- Personal settings live in one place, `~/.config/research-bots/settings.yml`. It is YAML rather than Markdown so a script can read it if one is ever added, and rather than JSON because a person edits it by hand and YAML allows comments. `setup/AGENTS.md` reads them and, when missing, asks the owner and writes the file.
- Every record a stage writes names the repository commit it was made with (`Procedure: research-bots@<commit>`), so content made under older rules can be told apart.
- A procedure checks for each tool it needs and asks the owner before installing one.

## Consequences

- Storage folders set up under 0008 keep `sources/` and `INDEX.md` at their top level; they must be moved into `01-intake/` by hand to be found.
- Adding a stage means a new `stages/NN-name/` folder with the three sections, a row in the map, and a matching `<storage>/NN-name/` output folder.
- A stage reading files its Inputs table does not list is a defect in the procedure.

## Links

- `stages/01-intake/CONTEXT.md`: the first stage written as a contract
- `setup/AGENTS.md`: how settings are found and created
- [Interpretable Context Methodology](https://arxiv.org/html/2603.16021v2)
