---
id: pwa0pwyz
next_action: Both post-merge checks are settled; run /plan-close to move this plan to completed and clean up its worktree
blocked_by: []
depends_on: [e4yfezdp]
related: [49b211vz]
reviewed_commit: d7339f6e1e732ade2293198c9e51a7b4d7ab2c6c
worktree: wizardly-jemison-97e5c6
case_study: skip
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

This plan depends on the subjects plan, which creates subject folders. **Do not start it, not even its worktree, until that pull request merges:** a worktree starts from `main`, which has none of the code this plan changes. The completed plan "Every stage can build the review page without depending on intake's folder" (`49b211vz`) put the builder where it is now. The subjects plan listed "A review page across subjects" as a non-goal, so the work is separate.

This plan replaces two things the subjects plan delivers, and changes nothing else in it:

| The subjects plan delivers | This plan changes it to |
| --- | --- |
| Each subject folder has its own `viewer.html` | One page at `<storage>/viewer.html` |
| The old `<storage>/viewer.html` is never rebuilt, and its owner should delete it (`CHANGELOG.md`, ADR 0017) | That path is the review page again, rebuilt on every intake run |

### Current state

Read from `feat/research-subjects` at `d7339f6`, the head of the open pull request. `main` has no subject folders yet.

- **The builder reads one subject.** `build_viewer.py <subject folder>` reads `01-intake/sources/`, `01-intake/failed/` and `01-intake/INDEX.md`, and writes `<subject folder>/viewer.html`. It stops when there is no `01-intake/`, or when the folder is inside a copy of this repository.
- **One unreadable file does not stop a build.** The page and the output name it. An unreadable `sources/` or `failed/` folder is different: `load_copies` lists it without a guard, so it stops the build with a traceback and no page.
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
- Showing findings. A later plan can add a Findings tab to the ones the page builds for each source; keeping each subject's data together leaves room for it, since findings use the same ids as sources.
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
| Count of filed copies | `2 sources`, or `Sources not read` when its copies could not be read |
| Failed copies, only when there are some, in the warning color | `1 copy not ready` |
| Anything not read, in the subject's own folders or inside one of its copies, in the warning color | `Not fully read` |

Opening a subject shows today's layout, with an "All subjects" button and the subject's name above its sources. Unread folders and `INDEX.md` are listed there, where `PROBLEMS` appears today; a file unread inside a copy is named on that copy, also as today. With no copies to show, the page says "No sources stored yet", or "This subject's sources could not be read" when that is the reason.

Four details of the template need care:

- The empty message sets only the title today. It must also clear the details, copy links, tabs and content left by the subject opened before.
- `body` is a fixed two-column grid and `main` sets `display:flex`, which overrides the `hidden` attribute. The two views need their own containers and a `[hidden]{display:none!important}` rule. The narrow-screen rule for `body` moves to the subject view with the grid.
- `show` marks the open source in the list by its position in `SOURCES`. It must use the open subject's `copies`, as the copy links do.
- Switching views moves keyboard focus to the new view's heading, which needs `tabindex="-1"` to accept it.

### How the builder finds subjects

`build_viewer.py <storage>` looks at each folder directly inside `<storage>`, in name order, skipping names that start with a dot and anything that is not a folder, such as `viewer.html` itself. Check that first: looking for `subject.md` inside a file raises an error that must not be taken for an unreadable folder.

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

Reading a subject must tell three cases apart, for the subject folder, `01-intake/`, `sources/` and `failed/`:

| Case | Result |
| --- | --- |
| The folder is missing | Empty, and not a problem. A subject often has no `failed/` |
| Access is denied, when looking the folder up or when listing it | Added to that subject's `problems`, and the build goes on. The count for `sources/` or `failed/` is `null`, not 0 |
| It can be listed | Read as today. If no copy loaded and at least one entry could not be looked up, the count is `null` here too |

Both the lookup and the listing need the guard, because an unreadable folder can often be looked up and then fails to list. For the lookup use `stat()`, not `is_dir()`: when access is denied, Python 3.9 raises an error from `is_dir()` and newer versions return False, which would drop the subject silently. When the subject folder or its `01-intake/` is unreadable, name that folder once rather than each thing inside it.

The builder prints one line per subject, then the page's path, then the unread files as today:

```text
programming: 2 source(s) and 0 copy(ies) in failed/
cooking: sources not read and 1 copy(ies) in failed/
gardening: 3 source(s) and failed/ not read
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

### The owner's existing pages

The subjects plan's changelog line already tells the owner to delete the out-of-date page, so look first: a page that is gone needs no question. Each page still there is settled by its own question, with the file's size and date shown:

| Page | When to ask | On a yes to deleting it | On a no |
| --- | --- | --- | --- |
| `<storage>/viewer.html`, out of date | Before the pull request merges, because the first build afterwards replaces it | Delete it. `<storage>/programming/viewer.html` still shows every source | Offer to rename it, so the new page does not replace it. The pull request does not merge until the owner has chosen: delete, rename or let it be replaced |
| `<storage>/programming/viewer.html`, current until the merge | After the merge, once the owner has opened the new page | Delete it | Leave it, and tell them it will not be updated and still holds full copies of sources, including any deleted later |

The new page is first built in the owner's storage after the merge. Until then the procedures on `main` build the per-subject page.

## Implementation plan

- [x] Reread the files under "Current state" on `main` for changes since `d7339f6`, and correct this plan where they differ
- [x] Update `_tools/viewer/test_build_viewer.py` for the storage-folder argument and `SUBJECTS`, and add the new tests under Validation; see them fail
- [x] Change `_tools/viewer/build_viewer.py`: find subjects, `load_subject`, per-subject problems, the refusal, the output lines and the docstring
- [x] Change `_tools/viewer/template.html`: subject list, "All subjects" button, and source list and copy links limited to the open subject
- [x] Update `stages/01-intake/AGENTS.md`, `setup/AGENTS.md` and `README.md` as "Documentation impact" says
- [x] Write the decision record and the `CHANGELOG.md` entries
- [x] Run the tests, Ruff, the repository check and the browser check
- [x] Ask the owner about the out-of-date `<storage>/viewer.html`, as "The owner's existing pages" says, and act on the answer. This comes last, so waiting for it holds up nothing else; the plan does not go to review without it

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
| Other folders, dot folders and loose files | Ignored, and not reported as unreadable |
| An unreadable subject folder, `01-intake/`, `sources/` or `failed/` | Named once in that subject and in the output, with its count not shown as 0; the other subject is complete |
| `sources/` can be listed but not entered | Each copy named, and the count not shown as 0 |
| No `failed/` folder | No problem reported |
| An unreadable file inside one copy | Named on that copy; the subject's `problems` stays empty |
| A subject folder given as the argument | Refused, message names the storage folder, nothing written |

The existing tests keep the behavior they cover, with their sources placed in a subject. Those that read `SOURCES` or `PROBLEMS`, or compare the exact output lines, change to the new forms.

### Browser check

The unit tests cannot see the page's JavaScript. Build a page in a temporary storage folder, never the owner's, with three subjects: one with a repeated id, a linked copy and a failed copy; one that repeats that id; and one that is empty. Open it in a browser and check:

1. It opens on the list, with the right names and counts and no source shown.
2. Choosing a subject shows only its sources, with every tab working.
3. A copy link opens the copy in the same subject, not the one with the same id elsewhere.
4. "All subjects" returns to the list, and another subject opens cleanly after it.
5. The empty subject, opened after a full one, says "No sources stored yet", shows nothing from the earlier subject, and can be left.
6. The list and a subject both work with the keyboard alone, at 375 pixels wide and in dark mode.
7. The console shows no errors.

Repeat with a subject whose `sources/` is unreadable and another with one unreadable file in a copy. The list marks both, and the first does not claim to have 0 sources. `roborepo browser probe` reported no Playwright on 2026-12-22 and installing it needs the owner's yes; a session's built-in browser, with the temporary folder served on localhost, also works.

### Acceptance

- Every goal above holds in the tests or the browser check.
- `git grep "subject folder>/viewer.html"` finds nothing outside `docs/adr/` and `CHANGELOG.md`.
- `README.md` no longer sends the reader to the `programming/` folder for the page.

## Post-merge checks

- [x] The owner's page shows every subject. The out-of-date page was settled before the merge. Run `python3 -I _tools/viewer/build_viewer.py <storage>` from the updated `main`. Expected: the output reports 2 filed copies in `programming`, or the current number if more were taken in, and the page opens on the list. Needs the merge: until then the procedures on `main` build a page in the subject folder. — Verified by agent 2026-12-24 at 3c6543c: `python3 -I _tools/viewer/build_viewer.py <storage>` → `programming: 2 source(s) and 0 copy(ies) in failed/`, nothing unread. — Confirmed by the user 2026-12-24: the page opened on the subject list, showing `programming` with 2 sources
- [x] `<storage>/programming/viewer.html` is deleted or deliberately kept. Ask after the owner has opened the new page. Expected: their answer is recorded and followed. Needs the merge: the page it duplicates is first built after landing. — Confirmed by the user 2026-12-24: delete it, asked with its size and date after they opened the new page. — Verified by agent 2026-12-24 at 3c6543c: deleted, then listed both folders → the old page is gone; `subject.md`, `01-intake/`, `02-parsing/` and the new page remain

## Documentation impact

| File | Update |
| --- | --- |
| `stages/01-intake/AGENTS.md` | Inputs: add the storage folder. Steps 1, 8 and 9, Outputs and Review sources: the page's new path. Step 8: the builder's argument. Review sources: the page opens on the list, and sharing it shares every subject. Keep the file under 2,000 words, where the repository check starts to warn; it has 1,871 |
| `setup/AGENTS.md` | Find the subject folder: the page sits at the top of `<storage>`, the one file a stage writes outside its subject folder. The `.gitignore` step needs no change: its patterns match at any depth |
| `README.md` | Get started, step 3: open `viewer.html` in the storage folder and choose the subject |
| `CHANGELOG.md` | New line under Changed. Correct the unreleased line on subject folders, which says the page is per subject and the old one is no longer rebuilt. New line under Fixed: an unreadable `sources/` or `failed/` no longer stops the build. Say that a page left in a subject folder is not updated and still holds full copies |
| `docs/adr/` | New record, "Build one review page for all subjects", started with `scripts/new-adr.sh`. It amends 0017 (each subject has its own page; every script takes the subject folder; the page at the top of storage is not rebuilt) and 0012 (where the page is built and what it holds). Add the link back to both records' statuses and their index rows |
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

None. The two questions about old pages under "The owner's existing pages" are asked when each step is reached.

## Decision Log

- 2026-12-22, promotion: **ready while pull request 13 is still open.** The owner asked to promote now. That pull request's remaining review is about which claims parsing picks, which this plan does not touch, so no decision here waits on it. Building does wait, as Context says.
- 2026-12-22, owner: **one page with a subject list replaces the per-subject pages.** The page embeds every subject. The alternative was a small page linking to one page per subject: smaller files and subjects that can be shared separately, but it keeps the pages the owner wants gone.
- 2026-12-22: a subject is recognised by `subject.md` or `01-intake/`. Requiring `subject.md` alone would hide stored sources when it is missing; requiring `01-intake/` alone would hide a new subject.
- 2026-12-22: the list shows first even with one subject, as the owner described. Opening a lone subject directly would save a click but change behavior when a second is added.
- 2026-12-22: moving between views uses buttons only. Keeping the open subject in the page's address would survive reloads and support the Back button, but the owner did not ask for it and it can be added without changing the data.
- 2026-12-22: the owner is asked about the out-of-date page before the merge. Asking just before the first build would need everyone to avoid running intake in between, since intake builds the page itself.
- 2026-12-22: the builder does not warn about old per-subject pages. They exist in one person's storage, so asking once settles it.
- 2026-12-23, execution: the files under "Current state" were reread at `dd35f09`. Since `d7339f6` only one line each of `CHANGELOG.md` and `stages/02-parsing/references/findings.md` changed, so the plan needed no correction.
- 2026-12-23, execution: the builder tests a folder by looking up `.` inside it, for the subject folder and `01-intake/`. That fails exactly when the folder cannot be entered, so the folder is named once. A plain `stat()` succeeds on a locked folder, and listing it would refuse a folder that can be entered but not listed.
- 2026-12-23, execution: with nothing to show, the page says "This subject's sources could not be read" when either `sources/` or `failed/` was unread, not only `sources/`. "No sources stored yet" would be a guess when `failed/` is unread.
- 2026-12-23, execution: a link to an earlier copy that is not on the page says "not found, but not everything was read" when the subject has unread folders, instead of "no longer stored". A build used to stop in that case; now that it goes on, the old wording could be false.
- 2026-12-23, owner: **delete the out-of-date `<storage>/viewer.html`.** Asked with its size and date shown. It was still that same file when deleted on 2026-12-24, and `<storage>/programming/viewer.html` was left untouched.
- 2026-12-24, execution: a folder that holds `subject.md` is refused as the storage folder before looking for subjects. Without this, a subject folder with a locked `01-intake/` got a page of its own. An `01-intake/` at the top of storage is not refused, because content from before subjects may still sit there.
- 2026-12-24, execution: two points from the automated review were left as they are. A subject folder that is a link to somewhere else is followed, since only the owner puts links in their storage folder. Two builds that overlap can leave the older one's page in place; that could already happen within one subject, and the next build corrects it.
- 2026-12-24, owner: **a new review page can be read only by the owner's account.** The page copies every subject, so the usual file permissions could show other accounts a subject whose folder is private. A rebuild still keeps the permissions the page already has. The alternative was to leave new pages with the usual permissions.

## Verification

- Absorbing commit: 3c6543c52f2f7c056e2f3f1855548e03e66e14fb
- Outcome: one `viewer.html` at the top of the storage folder now covers every subject and opens on the subject list. The owner's two earlier pages are both deleted, each with their yes.
- Approved commit: 5113c140b956d6d75272220f656f4c274e72669f. The approval was fresh at closing, and the merged files are identical to it.
- Tests: CI passed on the absorbing commit. `python3 -m unittest discover -s _tools/viewer` → 29 passed; `python3 scripts/check_repo.py` → passed. Both ran locally on 2026-12-24.
- Docs of record: `README.md`, `CHANGELOG.md`, `setup/AGENTS.md`, `stages/01-intake/AGENTS.md` and ADR 0018 were read against the landed code and agree with it. No file still names `<subject folder>/viewer.html`.
- Not repeated at closing: the scripted browser checks, last run in review; the template has not changed since.

## Review

### Findings
- [x] A stray `subject.md` at the top of storage stopped the build with a message telling the owner to give the folder they had already given: fixed in review (6c154af)
- [x] ADR 0018 did not record that a folder holding `subject.md` is refused, or that access lists are not kept: fixed in review (6c154af, 5113c14)
- [x] The review's first fix commit dropped the only test that caught a rebuild opening a private page to other accounts: fixed in review (5113c14)

### Verification
- Validation: clean on pass 1 at 735d12b (fresh-context subagent), with two optional notes. One, the wording for an earlier copy in an unread folder, was then checked in the browser and is right. The other, a subject folder with a locked `01-intake/` not being refused, was fixed afterwards in 97b346b with a test; that commit was not revalidated.
- The change to a new page's permissions, 5650c6c, also came after the validation and was not revalidated. Its test failed before the change and passes after it.
- Page builder tests: 30 passed on Python 3.9.6 and 3.15. Ruff 0.17.8 and `scripts/check_repo.py` passed.
- Browser check, in the built-in browser with pages from temporary storage folders: items 1 to 5 passed as 16 scripted assertions. Item 6 was run with the keyboard alone at 375 by 812 pixels in dark mode, with no sideways overflow. Light mode was seen in screenshots. No console messages. With an unreadable `sources/` the list says "Sources not read" and "Not fully read"; with an unreadable file in a copy it says "1 source" and "Not fully read".
- Review, 2026-12-24: fresh-context validation of the whole branch was clean at 5650c6c, which covers 97b346b and 5650c6c. A second pass at 6c154af found the lost test coverage, and a third was clean at 5113c14.
- CI passed at 5113c14: tests on Python 3.9 and 3.13, and Ruff. Page builder tests (29) and `scripts/check_repo.py` also passed there locally.
- Browser check repeated in review at 5650c6c with five sample subjects: list, counts, tabs, copy links between subjects that share an id, an empty subject after a full one, an unreadable `sources/`, focus and script escaping were all as expected, with no console messages. The template has not changed since.
- Approval: the owner answered "Approve 5113c14" in the /plan-review chat, after being shown the review of that commit.

### Result
- Status: complete
- Reviewed implementation commit: 5113c140b956d6d75272220f656f4c274e72669f
- Base commit: dd35f0988a065c52f05a59f351bfdd80925fba13

### Approval
- Decision: approved
- Reviewed implementation commit: 5113c140b956d6d75272220f656f4c274e72669f
- Confirmed by: human
