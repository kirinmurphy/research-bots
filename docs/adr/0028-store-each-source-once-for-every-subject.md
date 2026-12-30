# 0028. Store each source once for every subject

- Status: Accepted; amended by [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md)
- Date: 2026-12-29
- Amends: [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) (where sources are stored, and that a source two subjects want is taken in twice), [0018](0018-build-one-review-page-for-all-subjects.md) (the page opens on a list of subjects) and [0027](0027-choose-the-subject-from-the-request-and-the-storage-folder.md) (how a subject is recognised, and what in a request decides it)

## Context

[0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) gave each subject its own stored sources. The owner is about to add a second subject, business development, that wants many of the sources `programming` already has. Each would be taken in, checked and accepted twice, and the two copies could differ.

Intake uses the subject only as a location: it reads no part of `subject.md`. Parsing depends on it, because it takes the claims within what the subject covers.

As a trial, fresh readers parsed three stored sources again, without seeing their findings. With a business scope they took 20 claims, of which 3 were clearly in the 55 programming findings. With no scope they took 152 and still missed 9 of the 20. One agent judged the matches, from one run of each kind, so this shows a direction, not a rate.

## Options considered

- **A copy for each subject** (before): nothing to change, but every shared source is taken in, checked and accepted again.
- **One store, with a `Subject:` line in each record and index row**: turned down in 0017, because intake, its scripts and the review page would all have to learn subjects.
- **One store in which nothing names a subject (chosen)**: that objection does not apply. Intake and its scripts work as before, given the storage folder instead of a subject folder.

Whether findings are shared too:

- **Parse once with no scope, and label each claim with its subjects**: in the trial this gave almost three times as many claims to review and still missed business claims.
- **Each subject parses for itself (chosen)**.

What the review page shows:

- **The list of subjects, each with the sources it has parsed**: the page would have to read the parsing indexes, and parsing would have to rebuild it.
- **One list of every source (chosen)**: which subjects use a source is not on the page for now.

What happens to sources stored before this:

- **Move them by hand, with no check**, as 0017 did: a run would find no sources and start a second store beside the first.
- **Stop and give the move (chosen)**: one listing of the storage folder. No agent does the move by itself, because that would need rules for merging two stores.

## Decision

- Sources are stored in `<storage>/01-intake/`, in the same shape as before. An id is unique across all of storage. Findings, recommendations and answers stay in the subject folder.
- A subject uses a source when its `02-parsing/INDEX.md` has a row for it. Nothing else records that, so nothing can drift. When the owner names a subject for a source they only take in, their words go on the record's `Notes` line.
- Taking in, finding or showing sources needs no subject. A request to parse chooses one, and the source's id does not decide it.
- A subject is a folder directly inside storage that holds `subject.md` or `02-parsing/`.
- "All the new ones" are the sources that no subject has parsed. Otherwise every source stored so far would be new to each subject added later. A new source whose `Notes` line names another subject waits until the owner names it.
- The check's result, and the owner's acceptance of a copy, hold for every subject. Rejecting findings or parsing again changes one subject only.
- The review page is one list of every stored copy, and its script reads nothing in the subject folders.
- When a folder inside storage holds its own `01-intake/`, every action stops, and the page's script refuses and keeps the earlier page.

## Consequences

- Anyone with stored sources must move them once, as `CHANGELOG.md` says.
- Deleting a copy can leave several subjects with quotes that cannot be checked, so intake names those subjects before the owner's final yes.
- The page cannot show one subject's sources. Each subject's parsing index does.
- The move is easy to undo only until a second subject has parsed a source.

## Links

- `setup/AGENTS.md`: Read the settings (the old layout), and Find the subject folder
- `stages/01-intake/CONTEXT.md`, and "All the new ones" in `stages/02-parsing/references/cases.md`
