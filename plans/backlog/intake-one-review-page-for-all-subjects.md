---
id: pwa0pwyz
next_action: Wait for pull request 13 (Associate sources and findings with a subject) to merge, then run /plan-promote on this plan
blocked_by: []
depends_on: [e4yfezdp]
related: [49b211vz]
reviewed_commit: b1bcddc0466f7e7e697a47f3c9883a15a6bd579b
worktree:
---

# One review page for all subjects

## Summary

The owner reads stored sources on a review page, `viewer.html`. Each research subject is about to have its own copy of that page in its own folder. This plan replaces those with one page at the top of the storage folder. It opens on a list of subjects with each one's source count; choosing a subject shows its sources as the page does today, with a button back to the list.

The owner asked for "a viewer.html that starts off with the list of subjects and allows drilling into any subject at the top level".

## Terms

| Term | Meaning here |
| --- | --- |
| Storage folder, `<storage>` | The owner's content folder outside this repository; `setup/AGENTS.md` says how to find it |
| Subject | One research domain, such as `programming` |
| Subject folder, `<subject folder>` | `<storage>/<subject>/`: one subject's `subject.md`, stored sources and findings |
| Copy | One stored folder for a source. Taking a source in again makes another copy with its own id |
| Filed copy, failed copy | A copy in `01-intake/sources/`, ready to use; a copy in `01-intake/failed/`, not ready |
| Review page | `viewer.html`, one offline page that holds a full copy of every stored source |
| Page builder | `_tools/viewer/build_viewer.py`, which fills `_tools/viewer/template.html` and writes the review page |
| ADR | Architecture Decision Record: one numbered file in `docs/adr/` per significant decision |
| Subjects plan | "Associate sources and findings with a subject" (`e4yfezdp`), in review as pull request kirinmurphy/research-bots#13 |

## Context

This plan depends on the subjects plan, which creates subject folders. Build it only after that pull request merges. The subjects plan listed "A review page across subjects" as a non-goal, so the work is separate.

### Current state

Read from `feat/research-subjects` at `b1bcddc`. `main` has no subject folders yet.

- **The builder reads one subject.** `build_viewer.py <subject folder>` reads `01-intake/sources/`, `01-intake/failed/` and `01-intake/INDEX.md`, and writes `<subject folder>/viewer.html`. It stops when there is no `01-intake/`, or when the folder is inside a copy of this repository.
- **One unreadable file does not stop a build.** The page and the output name it. An unreadable `sources/` or `failed/` folder is different: `load_copies` lists it without a guard, so it stops the build.
- **The page holds one flat list.** The template has two data slots, `SOURCES` and `PROBLEMS`. A link between copies of a source looks its id up in the whole of `SOURCES`.
- **Ids are unique only within a subject.** Intake checks a new id against that subject's own folders and index.
- **Only intake builds the page.** Step 8 of `stages/01-intake/AGENTS.md` runs the builder, then the index check, with the same argument. Step 1 limits the stage to writing in `<subject folder>/01-intake/`, apart from the review page. Parsing does not mention the page.
- **The Python is tested; the page's JavaScript is not.** `docs/development.md` says to open the built page after changing the template.

The owner's storage folder, read on 2026-12-22, is a Dropbox folder, not a Git repository:

| File or folder | State |
| --- | --- |
| `<storage>/viewer.html` | 400,076 bytes, built 2026-12-18, before subjects. Out of date |
| `<storage>/programming/viewer.html` | 400,611 bytes, built 2026-12-22. Current |
| `<storage>/programming/` | The only subject: 2 filed copies, no `failed/` folder |

## Goals

- One `<storage>/viewer.html` covers every subject, and no subject folder gets its own page.
- The page opens on the list of subjects, even when there is only one.
- Inside a subject, the page behaves as it does today.
- A subject that cannot be read is named on the page, and the others still show.
- Links between copies never cross from one subject to another.
- Neither of the owner's two existing pages is replaced or deleted without their yes.

## Non-goals

- Choosing, adding or renaming subjects. Until that is built the list shows one item.
- Showing findings. A later plan can add a Findings tab; see "Room for findings".
- Searching or comparing sources across subjects.
- Loading subjects on demand, or making the page smaller.
- Remembering the open subject across a reload, or making the browser's Back button return to the list.
- Finding and removing old per-subject pages automatically. Only this owner has them.

## Proposed design

### What the owner sees

```mermaid
flowchart LR
    L["Subject list: name, source count, copies not ready"] -->|choose a subject| S["Subject: its sources, first one open"]
    S -->|All subjects button| L
    S -->|choose a source or a linked copy| S
```

The list fills the window. Each row shows:

| Part of the row | Example |
| --- | --- |
| Name, which is the folder's name | `programming` |
| Count of filed copies | `2 sources` |
| Failed copies, only when there are some, in the warning color | `1 copy not ready` |
| Files or folders not read, only when there are some, in the warning color | `Not fully read` |

Opening a subject shows today's layout, with an "All subjects" button and the subject's name above its sources. The subject's unread files are listed there, where `PROBLEMS` appears today. A subject with nothing stored shows today's "No sources stored yet".

### How the builder finds subjects

`build_viewer.py <storage>` looks at each folder directly inside `<storage>`, in name order, skipping names that start with a dot:

| What the folder holds | Result |
| --- | --- |
| `subject.md`, `01-intake/` or both | A subject |
| Neither | Ignored |
| It cannot be looked into | Listed as a subject that could not be read, with the path and reason |

Either marker is enough. Setup writes `subject.md` before anything is stored, so a new subject appears with 0 sources; and a subject whose `subject.md` is missing keeps its sources on the page. The builder does not read `subject.md`.

The build stops, writing nothing, when:

- `<storage>` cannot be listed or is inside a copy of this repository;
- no subject is found. The message says to give the storage folder, not a subject folder, because the old argument ends up here.

### What the page receives

One data slot, `SUBJECTS`, replaces `SOURCES` and `PROBLEMS`:

```json
[
  {
    "name": "programming",
    "filed": 2,
    "failed": 0,
    "copies": ["…each copy, shaped as an entry in SOURCES is today…"],
    "problems": [{"path": "…/programming/01-intake/INDEX.md", "reason": "Permission denied"}]
  }
]
```

A new `load_subject` holds what `main` does for one folder today: load the copies, link them, sort them newest first and check that `INDEX.md` can be read. `link_copies` therefore only ever sees one subject. In the template, a copy link looks its id up in the open subject's `copies`.

An unreadable `01-intake/`, `sources/` or `failed/` goes into that subject's `problems` instead of stopping the build. The check for each must use `stat()`, not `is_dir()`: Python 3.9 raises an error from `is_dir()` when access is denied, and newer versions return False, which would drop the subject silently.

The builder prints one line per subject, then the page's path, then the unread files as today:

```text
programming: 2 source(s) and 0 copy(ies) in failed/
Built <storage>/viewer.html
Could not read <path>: <reason>
```

Writing whole or not at all, keeping the earlier page's permissions, escaping stored text and blocking network access all stay as they are.

### Procedures and the write rule

| Script, run by intake step 8 | Argument today | Argument after |
| --- | --- | --- |
| `_tools/viewer/build_viewer.py` | `<subject folder>` | `<storage>` |
| `stages/01-intake/check/check_index.py` | `<subject folder>` | `<subject folder>` |

The page is the one file a stage writes outside its subject folder. `setup/AGENTS.md` states that exception where it defines the subject folder, and intake's step 1 names `<storage>/viewer.html` as its exception.

Intake's report may now name an unread file from another subject. That is intended: the page is incomplete whichever subject it belongs to.

### Room for findings

Findings live at `<subject folder>/02-parsing/findings/<id>/`, keyed by the same id as the source. A later plan can have `load_subject` attach them to each copy, and add a tab to the ones the page builds per source. This plan adds no field or placeholder for them.

### The owner's existing pages

The first real build writes to the path of the out-of-date page, so it replaces that file. The builder cannot tell an old page from its own earlier output, so the question belongs to the person running the first build:

1. Show the owner both files with their sizes and dates.
2. Ask whether to build now, which replaces `<storage>/viewer.html`. Build only on a yes.
3. Once the owner has opened the new page, ask whether to delete `<storage>/programming/viewer.html`. Delete it only on a yes. If they keep it, tell them it will not be updated and still holds full copies of sources, including any deleted later.

This waits for the merge, because until then the procedures on `main` build the per-subject page. No intake or parsing runs from `main` between the merge and step 2, since an intake run would build the page without asking.

## Implementation plan

- [ ] Confirm pull request 13 has merged, and reread the files under "Current state" on `main` for changes since `b1bcddc`
- [ ] Update `_tools/viewer/test_build_viewer.py` for the storage-folder argument and `SUBJECTS`, and add the new tests under Validation; see them fail
- [ ] Change `_tools/viewer/build_viewer.py`: find subjects, `load_subject`, per-subject problems, the refusal, the output lines and the docstring
- [ ] Change `_tools/viewer/template.html`: subject list, "All subjects" button, and source list and copy links limited to the open subject. Move keyboard focus to the new view's heading when switching
- [ ] Update `stages/01-intake/AGENTS.md`, `setup/AGENTS.md` and `README.md` as "Documentation impact" says
- [ ] Write the decision record and the `CHANGELOG.md` entries
- [ ] Run the tests, Ruff, the repository check and the browser check

## Validation

### Automated

```bash
python3 -m unittest discover -s _tools/viewer
uvx ruff@0.17.8 check
python3 scripts/check_repo.py
```

New tests, each run through the script as the existing ones are:

| Case | Expected |
| --- | --- |
| Two subjects | Both on the page in name order, each with its own copies and counts; one `viewer.html`, at the top |
| The same id in both subjects, with a later copy in one | The link appears only in that subject |
| `subject.md` and no `01-intake/` | Listed with 0 sources |
| `01-intake/` and no `subject.md` | Listed with its sources |
| Other folders, dot folders and loose files | Ignored |
| An unreadable subject folder, `01-intake/`, `sources/` or `failed/` | Named in that subject and in the output; the other subject is complete |
| A subject folder given as the argument | Refused, message names the storage folder, nothing written |

The existing tests keep their assertions, with their sources placed in a subject.

### Browser check

The unit tests cannot see the page's JavaScript. Build a page in a temporary storage folder, never the owner's, with three subjects: one with a repeated id, a linked copy and a failed copy; one that repeats that id; and one that is empty. Open it in a browser and check:

1. It opens on the list, with the right names and counts and no source shown.
2. Choosing a subject shows only its sources, with every tab working.
3. A copy link opens the copy in the same subject, not the one with the same id elsewhere.
4. "All subjects" returns to the list, and another subject opens cleanly after it.
5. The empty subject says "No sources stored yet" and can be left.
6. The list and a subject both work with the keyboard alone, at 375 pixels wide and in dark mode.
7. The console shows no errors.

Repeat with an unreadable subject and see it named on the list. `roborepo browser probe` reported no Playwright on 2026-12-22 and installing it needs the owner's yes; a session's built-in browser, with the temporary folder served on localhost, also works.

### Acceptance

- Every goal above holds in the tests or the browser check.
- `git grep "subject folder>/viewer.html"` finds nothing outside `docs/adr/` and `CHANGELOG.md`.

## Post-merge checks

- [ ] The owner's page shows every subject. Ask as "The owner's existing pages" says, then run `python3 -I _tools/viewer/build_viewer.py <storage>` from the updated `main`. Expected: the output reports 2 filed copies in `programming`, or the current number if more were taken in, and the page opens on the list. Needs the merge: until then the procedures on `main` build a page in the subject folder.
- [ ] `<storage>/programming/viewer.html` is deleted or deliberately kept. Ask after the owner has opened the new page. Expected: their answer is recorded and followed. Needs the merge: the page it duplicates is first built after landing.

## Documentation impact

| File | Update |
| --- | --- |
| `stages/01-intake/AGENTS.md` | Inputs: add the storage folder. Steps 1, 8 and 9, Outputs and Review sources: the page's new path. Step 8: the builder's argument. Review sources: the page opens on the list, and sharing it shares every subject |
| `setup/AGENTS.md` | Find the subject folder: the page sits at the top of `<storage>`, the one file a stage writes outside its subject folder. The `.gitignore` step needs no change: its patterns match at any depth |
| `README.md` | Get started, step 3: open `viewer.html` in the storage folder and choose the subject |
| `CHANGELOG.md` | New line under Changed. Correct the unreleased line on subject folders, which says the page is per subject and the old one is no longer rebuilt. Say that a page left in a subject folder is not updated and still holds full copies |
| `docs/adr/` | New record, "Build one review page for all subjects", started with `scripts/new-adr.sh`. It amends 0017 (each subject has its own page; every script takes the subject folder) and 0012 (where the page is built and what it holds). Add the link back to both records' statuses and their index rows |
| `docs/development.md` | No change: its test command and its advice to open the built page still hold |
| `GOALS.md`, root `AGENTS.md`, `stages/02-parsing/` | No change: none names the page's path or the builder's argument |

## Risks

| Cost or risk | Effect | Response |
| --- | --- | --- |
| The page grows with every subject | It embeds full copies: about 400 KB for 2 sources. At that average, 100 sources would be about 20 MB; this is an estimate, since sizes vary widely | Accept, and record in the ADR. If it opens slowly, split it or leave out original pages, as ADR 0012 already suggests |
| Sharing the page shares every subject | A page for one subject can no longer be sent alone | State it in intake's Review sources and the ADR |
| Every intake run rereads every subject | Builds slow down as storage grows, and an unread file in one subject is reported while working in another | Accept |
| An unrelated folder in `<storage>` that cannot be looked into is listed as a subject | A misleading row | Accept: hiding it could hide a real subject |

## Open questions

None. The replacement and deletion questions under "The owner's existing pages" are asked when that step is reached.

## Decision Log

- 2026-12-22, owner: **one page with a subject list replaces the per-subject pages.** The page embeds every subject. The alternative was a small page linking to one page per subject: smaller files and subjects that can be shared separately, but it keeps the pages the owner wants gone.
- 2026-12-22: a subject is recognised by `subject.md` or `01-intake/`. Requiring `subject.md` alone would hide stored sources when it is missing; requiring `01-intake/` alone would hide a new subject.
- 2026-12-22: the list shows first even with one subject, as the owner described. Opening a lone subject directly would save a click but change behavior when a second is added.
- 2026-12-22: moving between views uses buttons only. Keeping the open subject in the page's address would survive reloads and support the Back button, but the owner did not ask for it and it can be added without changing the data.
- 2026-12-22: the builder does not warn about old per-subject pages. They exist in one person's storage, so one question after the merge settles it.
