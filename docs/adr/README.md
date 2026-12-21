# Architecture Decision Records

An Architecture Decision Record (ADR) is a short note that captures one significant decision: the situation that forced it, what was chosen, and what follows from that choice. ADRs are numbered, never deleted, and read in order they tell how the architecture got to where it is.

## When to write one

Write an ADR when a decision is hard to reverse or shapes code that other work depends on. Typical triggers:

- Choosing or replacing a framework, runtime, provider, storage engine, or major dependency
- Drawing or moving a boundary between modules (what may import what)
- Changing configuration contracts, such as environment variable names or file conventions
- Picking one approach over real alternatives where a later reader would ask "why not X?"

Skip it for choices that are easy to undo or have no real alternative: a helper's name, a test fixture's layout, a dependency patch bump.

Plans keep their own decision logs for working choices made while the plan is open. When a plan entry meets the test above, it also gets an ADR, so the reason survives after the plan is closed.

## How to write one

```bash
scripts/new-adr.sh "Store sources in a synced folder"
```

The script copies [the template](template.md) to the next free number and prints the path. Fill in each section, set the status, and add a row to the index below in the same change.

- Keep it to one page. Link to plans, PRs, or docs for detail.
- Write the context as it was at the time, including the options that were rejected and why.
- Never rewrite an accepted ADR's decision. To change course, write a new ADR and set the old one's status to `Superseded by [NNNN](NNNN-title.md)`.
- Small corrections (typos, broken links) are fine at any time.

## Statuses

| Status | Meaning |
| --- | --- |
| Proposed | Under discussion; not yet acted on |
| Accepted | In effect |
| Deprecated | No longer applies, and nothing replaced it |
| Superseded by NNNN | Replaced by a later ADR |

## Index

Records 0001–0005 predate this repository and stay in [codethings-research](https://github.com/kirinmurphy/codethings-research/tree/main/docs/adr), with the project's earlier history. Records that describe an approach no longer in use move to [archive/](archive/) and keep their numbers; new records continue the numbering.

| # | Decision | Status | Date |
| --- | --- | --- | --- |
| [0006](archive/0006-run-agents-as-markdown-folders-through-existing-agent-clis.md) | Run agents as Markdown folders through existing agent CLIs | Superseded by [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | 2026-12-10 |
| [0007](archive/0007-separate-the-engine-from-the-research-workspace.md) | Separate the engine from the research workspace | Superseded by [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | 2026-12-11 |
| [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | Restart as plain folders built one stage at a time | Accepted; amended by [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) | 2026-12-14 |
| [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) | Shape stages as numbered folders with input, process and output contracts | Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md) and [0014](0014-keep-scripts-that-several-stages-use-in-tools.md) | 2026-12-14 |
| [0010](0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md) | Store web pages as extracted content with a pinned offline tool | Accepted; amended by [0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md) | 2026-12-14 |
| [0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md) | Keep a web page's HTML beside its extracted content | Accepted | 2026-12-16 |
| [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) | Add a script that builds a page for reviewing sources | Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md) and [0014](0014-keep-scripts-that-several-stages-use-in-tools.md) | 2026-12-16 |
| [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md) | Check each source with a script before it counts as stored | Accepted | 2026-12-18 |
| [0014](0014-keep-scripts-that-several-stages-use-in-tools.md) | Keep scripts that several stages use in _tools | Accepted | 2026-12-20 |
| [0015](0015-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) | Parse each source into one findings file whose quotes are their own pointers | Accepted | 2026-12-21 |
