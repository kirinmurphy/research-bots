# 0012. Add a script that builds a page for reviewing sources

- Status: Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md), [0014](0014-keep-scripts-that-several-stages-use-in-tools.md), [0018](0018-build-one-review-page-for-all-subjects.md) and [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md)
- Date: 2026-12-16

## Context

The owner reviews each stored source before a later stage uses it. Doing that meant opening Markdown and HTML files one at a time, and comparing a web page's extracted text with its original by eye. That comparison matters, because extraction can drop content without warning ([0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md)).

[0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) allows a script only where a procedure cannot meet a need, with the need written down. An agent following a procedure cannot give the owner a page to read: writing one by hand each time would cost a lot, vary, and risk altering the text under review.

`GOALS.md` rules out dashboards and hosted services, and the repository must hold only the workflow, never content.

## Options considered

- **Read the files directly** (before): no code, but hard to compare a page with its text.
- **A local web server**: always current, but something to start, stop and keep safe.
- **A published page**: easy to share, but sends stored content to an outside service.
- **A script that builds one local file (chosen)**: nothing runs in the background, and the result opens in any browser.

## Decision

- `stages/01-intake/viewer/build_viewer.py` builds `<storage>/viewer.html` from the stored sources. It uses only the Python standard library.
- The script and its template live here. The page it builds holds copies of the sources, so it is content and stays in the storage folder. The script refuses a storage folder inside a copy of this repository.
- It reads sources and writes only `viewer.html`, which can be deleted and rebuilt at any time.
- Stored pages are untrusted: they are shown in a frame that runs no scripts, and nothing on the page may load from the network.
- Intake rebuilds the page after each source.

## Consequences

- Intake needs Python 3.9 or newer to build the page. If that fails, the source is still stored.
- The page grows with every source, since each one is copied into it. If it becomes slow to open, split it or leave the originals out.
- The marked gaps are a guess: a line ending in a colon with no list, code or table after it. Missing captions and diagrams are not marked.
- Sharing `viewer.html` shares every source in it.

## Links

- `stages/01-intake/CONTEXT.md`: the build step, and Review sources
