# 0017. Keep each research subject in its own folder in storage

- Status: Accepted; amended by [0018](0018-build-one-review-page-for-all-subjects.md), [0027](0027-choose-the-subject-from-the-request-and-the-storage-folder.md) and [0028](0028-store-each-source-once-for-every-subject.md)
- Date: 2026-12-22
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (where stage folders sit in the storage folder)

## Context

The owner wants to research several domains in time, starting with programming. [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) put each stage's output directly in the storage folder, which leaves room for one domain only. Two parsing rules also named that domain: take "claims that would change how someone builds software", and stop when a source has none. The owner's priorities were written in no file, though ranking will need them.

"Topic" already means one thing to research within a domain, so the domain is called a **subject**.

## Options considered

Where a subject's content goes:

- **One store, with a `Subject:` line in each record and index row**: a source two subjects want is stored once, but intake's index, both scripts that read it and the review page would all have to learn subjects, and findings would still need the subject in their path.
- **A folder per subject (chosen)**: ICM's Umbrella form, several pipelines that share only their procedures. Everything inside the folder keeps its shape, so the scripts behave as before.

What parsing takes:

- **Claims that touch the owner's priorities**: shorter findings, but it mixes parsing with ranking and loses claims when the priorities change.
- **Every claim within what the subject covers, except the kinds it says to skip (chosen)**: ranking weighs priorities later.

Where the current subject is named:

- **A `subject` key in `settings.yml`**: starts managing subjects before choosing between them is designed.
- **Written in `setup/AGENTS.md` (chosen)**: one place to change when choosing is built.

What happens to content stored before this:

- **A setup step that looks for the old layout on every run**: more procedure for a one-time case.
- **Move it once, by hand (chosen)**.

## Decision

- A subject's content lives in `<storage>/<subject>/`, the subject folder. It holds the stage folders (`01-intake/`, `02-parsing/`), `viewer.html` and `subject.md`. The name is lowercase and hyphenated.
- `subject.md` is the one home for what a subject covers, what the owner cares about and what to skip. It is the owner's content, so it stays in storage; the repository ships only `setup/subject.example.md`. Parsing reads what it covers and what to skip; ranking will read the priorities.
- Every stage starts from the subject folder that `setup/AGENTS.md` finds, and the scripts take that folder as their argument. The only subject for now is `programming`.
- Rules that fit only one subject stay out of the stages.

## Consequences

- Storage paths written in [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md), [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md) and [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) as `<storage>/…` now start from the subject folder.
- Anyone with content stored earlier must move `01-intake/` and `02-parsing/` into `<storage>/programming/` by hand. Until they do, a run finds nothing there and starts afresh beside the old content, without an error. The old `<storage>/viewer.html` is not rebuilt any more, so it keeps full copies of sources even after they are deleted; the owner should delete it once the new page is built.
- A source two subjects want is taken in twice, and each subject has its own review page.
- `subject.md` has no history of its own. Editing it changes what parsing takes, and a findings file does not record which version it was parsed with.

## Links

- `setup/AGENTS.md` (Find the subject folder): how a run finds the folder and creates the subject file
- `setup/subject.example.md`: the subject file's template
- `stages/02-parsing/references/findings.md` (What to take): how parsing uses it
