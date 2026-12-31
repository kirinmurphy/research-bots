# 0031. Show every stage on the review page and work out its links when it is built

- Status: Accepted
- Date: 2026-12-30
- Amends: [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) (what the page holds, and who rebuilds it), [0018](0018-build-one-review-page-for-all-subjects.md) (how it is organised, and what it opens on) and [0028](0028-store-each-source-once-for-every-subject.md) (its script reads nothing in the subject folders)

## Context

The review page showed only stored sources. To see what a source led to, the owner had to open findings, shortlists, recommendations and answers one file at a time and match claim numbers by hand. They asked for one place that shows where the research stands and lets them follow an idea back to the words it came from.

The stages already store links in a fixed shape, but each in one direction: a recommendation names its claims, and a claim does not say who used it.

`GOALS.md` leaves out hosted services and dashboards.

## Options considered

Where a link back comes from:

- **Each stage writes it into the earlier stage's files**: the two directions can drift apart, and stages would edit each other's output.
- **The page's own JavaScript finds it**: no test covers that code.
- **The script works it out from the stored files each time (chosen)**: in Python, where it is tested.

What the page opens on:

- **The list of sources**, as 0028 chose: it answers what was taken in.
- **An overview (chosen)**: where each subject stands, with what waits for the owner first.

Which findings a claim number belongs to:

- **The newest findings file**: wrong as soon as a source is parsed again, because numbering starts over.
- **The file the run or recommendation names (chosen)**.

## Decision

- The page shows every source, claim, ranking run, recommendation and research answer. Each has its own address, and two panels: what it comes from and what it led to.
- `_tools/viewer/later_stages.py` reads only the files the stages' contracts name, and works out every link. A link that leads nowhere is shown as plain text and printed by the build. A file that cannot be read is named, and the rest is built.
- What waits for the owner is worked out from the files, and stored nowhere.
- Every stage builds the page once before it reports, and again after a decision is recorded, as `stages/_shared/review-page.md` says. A failed build undoes nothing.
- The page stays read-only, and no stage reads it.

This is not a dashboard of the kind `GOALS.md` leaves out. It is one local file, made from the owner's own files when a stage ends. Nothing runs, nothing is hosted, and nothing is kept only there.

## Consequences

- The page now holds facts about the owner's projects as well as full copies of the sources, so sharing it shares both.
- With 16 sources and two subjects it is about 1.4 MB, up from 0.8. As 0018 says, split it if it becomes slow to open.
- A change to a stage's file format can break the page's links. The build prints each broken one.
- A run or claim from before runs recorded their reasoning says that it was not recorded, never that it was unused.

## Links

- `stages/_shared/review-page.md`: when each stage builds the page, and what to tell the owner
- [0030](0030-record-how-each-ranking-run-reached-its-list-and-check-it-with-a-script.md): the reasoning files it shows
