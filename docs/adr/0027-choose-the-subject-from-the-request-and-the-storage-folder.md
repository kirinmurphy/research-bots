# 0027. Choose the subject from the request and the storage folder

- Status: Accepted; amended by [0028](0028-store-each-source-once-for-every-subject.md)
- Date: 2026-12-29
- Amends: [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) (where the current subject is named)

## Context

[0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) gave each subject its own folder but wrote the only one, `programming`, into `setup/AGENTS.md` until choosing was built. The owner now wants a second subject, and adding one should be a use of the workflow, not a change to this repository. The scripts already take a subject folder or read every subject.

## Options considered

- **A list of subjects, or a current one, in `settings.yml`**: a second record of what the folders already show, and a current subject left over from another day could file a source in the wrong place.
- **The request names it, and the folders in storage are the list (chosen)**: nothing to keep in step. With several subjects, a request that names none costs a question.

## Decision

- A subject exists when its folder in storage holds `subject.md` or `01-intake/`, the rule the review page already uses ([0018](0018-build-one-review-page-for-all-subjects.md)).
- `setup/AGENTS.md` (Find the subject folder) chooses it from the request, the conversation, or being the only one, and otherwise asks. A name not on the list is never taken as a new subject without asking.
- Adding a subject writes only to the storage folder.
- The prompts for fresh readers name the subject, because those readers start without the conversation.

## Consequences

- Someone with one subject notices no change.
- A source two subjects want is still taken in and parsed once for each, as 0017 says.
- No stage may name a particular subject, or assume there is only one.

## Links

- `setup/AGENTS.md`: Find the subject folder, and Add a subject
