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

The script copies [the template](template.md) to the next free number, adds its row to the end of the index below with the status Proposed, and prints the path. Fill in each section, and set the status in both the record and its row. `python3 scripts/check_repo.py` fails when the two disagree.

- Keep it to one page. Link to plans, PRs, or docs for detail.
- Write the context as it was at the time, including the options that were rejected and why.
- Never rewrite an accepted ADR's decision. To change course, write a new ADR with a `- Supersedes: [NNNN](...)` line, and set the old one's status to `Superseded by [NNNN](NNNN-title.md)`.
- To change part of a decision, write a new ADR with an `- Amends: [NNNN](...)` line, and add `; amended by [NNNN](...)` to the old one's status, separating several links with commas or a last "and". Each `Supersedes` and `Amends` line needs that link back.
- Small corrections (typos, broken links) are fine at any time.

## Statuses

| Status | Meaning |
| --- | --- |
| Proposed | Under discussion; not yet acted on |
| Accepted | In effect |
| Deprecated | No longer applies, and nothing replaced it |
| Superseded by NNNN | Replaced by a later ADR |

Any status can be followed by `; amended by` and links to the records that amend it.

### When two pull requests take the same number

Each adds its row at the end of the index, so once one merges, the other has a conflict there. Whoever resolves it gives the later record the next free number: rename its file, change its heading and its row, and fix links to it. Keeping both rows with one number fails the check.

## Index

Records 0001–0005 predate this repository and stay in [codethings-research](https://github.com/kirinmurphy/codethings-research/tree/main/docs/adr), with the project's earlier history. Records that describe an approach no longer in use move to [archive/](archive/) and keep their numbers; new records continue the numbering.

| # | Decision | Status | Date |
| --- | --- | --- | --- |
| [0006](archive/0006-run-agents-as-markdown-folders-through-existing-agent-clis.md) | Run agents as Markdown folders through existing agent CLIs | Superseded by [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | 2026-12-10 |
| [0007](archive/0007-separate-the-engine-from-the-research-workspace.md) | Separate the engine from the research workspace | Superseded by [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | 2026-12-11 |
| [0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) | Restart as plain folders built one stage at a time | Accepted; amended by [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md), [0015](0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md) and [0023](0023-remove-the-archived-first-version-from-the-repository.md) | 2026-12-14 |
| [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) | Shape stages as numbered folders with input, process and output contracts | Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md), [0014](0014-keep-scripts-that-several-stages-use-in-tools.md), [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md), [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md), [0021](0021-answer-one-question-about-a-chosen-suggestion-from-primary-sources.md), [0022](0022-name-each-stage-s-contract-context-md.md) and [0025](0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md) | 2026-12-14 |
| [0010](0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md) | Store web pages as extracted content with a pinned offline tool | Accepted; amended by [0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md) | 2026-12-14 |
| [0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md) | Keep a web page's HTML beside its extracted content | Accepted | 2026-12-16 |
| [0012](0012-add-a-script-that-builds-a-page-for-reviewing-sources.md) | Add a script that builds a page for reviewing sources | Accepted; amended by [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md), [0014](0014-keep-scripts-that-several-stages-use-in-tools.md), [0018](0018-build-one-review-page-for-all-subjects.md) and [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md) | 2026-12-16 |
| [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md) | Check each source with a script before it counts as stored | Accepted | 2026-12-18 |
| [0014](0014-keep-scripts-that-several-stages-use-in-tools.md) | Keep scripts that several stages use in _tools | Accepted; amended by [0024](0024-have-scripts-keep-the-indexes-and-read-the-records.md) | 2026-12-20 |
| [0015](0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md) | Check the repository's own conventions with a script on every pull request | Accepted | 2026-12-20 |
| [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) | Parse each source into one findings file whose quotes are their own pointers | Accepted; amended by [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) and [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) | 2026-12-21 |
| [0017](0017-keep-each-research-subject-in-its-own-folder-in-storage.md) | Keep each research subject in its own folder in storage | Accepted; amended by [0018](0018-build-one-review-page-for-all-subjects.md), [0027](0027-choose-the-subject-from-the-request-and-the-storage-folder.md) and [0028](0028-store-each-source-once-for-every-subject.md) | 2026-12-22 |
| [0018](0018-build-one-review-page-for-all-subjects.md) | Build one review page for all subjects | Accepted; amended by [0028](0028-store-each-source-once-for-every-subject.md) and [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md) | 2026-12-23 |
| [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md) | Have a fresh reader look for missed claims before the owner's review | Accepted; amended by [0026](0026-keep-the-coverage-check-s-file-with-a-script-and-fail-it-only-for-a-late-claim.md) | 2026-12-25 |
| [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) | Suggest what to explore from every checked claim and let the owner choose | Accepted; amended by [0030](0030-record-how-each-ranking-run-reached-its-list-and-check-it-with-a-script.md) | 2026-12-28 |
| [0021](0021-answer-one-question-about-a-chosen-suggestion-from-primary-sources.md) | Answer one question about a chosen suggestion from primary sources | Accepted; amended by [0025](0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md) | 2026-12-28 |
| [0022](0022-name-each-stage-s-contract-context-md.md) | Name each stage's contract CONTEXT.md | Accepted | 2026-12-29 |
| [0023](0023-remove-the-archived-first-version-from-the-repository.md) | Remove the archived first version from the repository | Accepted | 2026-12-29 |
| [0024](0024-have-scripts-keep-the-indexes-and-read-the-records.md) | Have scripts keep the indexes and read the records | Accepted | 2026-12-29 |
| [0025](0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md) | Keep rules that several stages follow in a shared folder | Accepted | 2026-12-29 |
| [0026](0026-keep-the-coverage-check-s-file-with-a-script-and-fail-it-only-for-a-late-claim.md) | Keep the coverage check's file with a script and fail it only for a late claim | Accepted | 2026-12-29 |
| [0027](0027-choose-the-subject-from-the-request-and-the-storage-folder.md) | Choose the subject from the request and the storage folder | Accepted; amended by [0028](0028-store-each-source-once-for-every-subject.md) | 2026-12-29 |
| [0028](0028-store-each-source-once-for-every-subject.md) | Store each source once for every subject | Accepted; amended by [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md) | 2026-12-29 |
| [0029](0029-keep-the-fresh-reader-s-model-as-it-is-until-a-trusted-judge-can-compare-a-cheaper-one.md) | Keep the fresh reader's model as it is until a trusted judge can compare a cheaper one | Accepted | 2026-12-30 |
| [0030](0030-record-how-each-ranking-run-reached-its-list-and-check-it-with-a-script.md) | Record how each ranking run reached its list and check it with a script | Accepted | 2026-12-30 |
| [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md) | Show every stage on the review page and work out its links when it is built | Accepted | 2026-12-30 |
