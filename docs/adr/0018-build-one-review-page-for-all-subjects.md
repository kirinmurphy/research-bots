# 0018. Build one review page for all subjects

- Status: Accepted; amended by [0028](0028-store-each-source-once-for-every-subject.md) and [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md)
- Date: 2026-12-23
- Amends: [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) (where the page is built and what it holds) and [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) (each subject has its own page; every script takes the subject folder; the page at the top of storage is not rebuilt)

## Context

[0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) gave each research subject its own folder, and with it its own `viewer.html`. The owner wants one page that starts with the list of subjects and opens any of them, rather than one page to find and open per subject.

Ids are unique only within a subject, so one page can hold two copies with the same id.

## Options considered

- **A page per subject** (before): each stays small and can be shared alone, but nothing shows what subjects there are.
- **A small page linking to one page per subject**: also small and separately shareable, but keeps the pages the owner wants gone.
- **One page that embeds every subject (chosen)**: one file to open, which still works offline and without a server. It grows with every subject.

How the script recognises a subject:

- **By `subject.md` alone**: hides stored sources when that file is missing.
- **By `01-intake/` alone**: hides a new subject until something is stored in it.
- **By either (chosen)**.

## Decision

- `_tools/viewer/build_viewer.py` takes the storage folder and writes `<storage>/viewer.html`. No subject folder gets a page of its own. `stages/01-intake/check/check_index.py` still takes the subject folder.
- Each folder directly inside storage that holds `subject.md` or `01-intake/` is a subject, named after its folder. Others are ignored, except one that cannot be looked into: it is listed as not read, because leaving it out could hide a subject. A folder that itself holds `subject.md` is refused as the storage folder, so a subject folder given by mistake does not get a page.
- The page opens on the list of subjects, even when there is only one.
- Each subject's copies, counts and unread files are kept together in the page's data, and copies are linked only within their subject.
- A folder that cannot be read is named on the page, never counted as empty, and does not stop the build.
- A new page can be read only by the account that built it, because it copies every subject, including any whose folder is private. A rebuild keeps the page's read, write and execute permissions, so the owner can open it to others that way. Access lists (ACLs) are not handled: a list set on the page is lost on a rebuild, and one the storage folder passes on applies to the page, new or rebuilt, and can let other accounts in.

## Consequences

- The page is the one file a stage writes outside its subject folder.
- Every build reads every subject. It gets slower as storage grows, and a run for one subject can report an unread file in another.
- The page holds every source in every subject: about 400 KB for the first two sources. If it becomes slow to open, split it or leave the originals out, as [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) suggests.
- Sharing the page shares every subject. One subject can no longer be sent alone.
- A page built earlier in a subject folder is not updated or removed, and keeps full copies of sources even after they are deleted. The owner should delete it once the new page is built.

## Links

- `setup/AGENTS.md` (Find the subject folder): the exception to where stages write
- `stages/01-intake/CONTEXT.md`: the build step, and Review sources
