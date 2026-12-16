# 0010. Store web pages as extracted content with a pinned offline tool

- Status: Accepted; amended by [0011](0011-keep-a-web-page-s-html-beside-its-extracted-content.md)
- Date: 2026-12-14

## Context

Intake saved a web page as the raw HTML `curl` downloaded. The owner wants to store only a page's content, without HTML, scripts, styles and menus. Two constraints shape the choice:

- **Traceable quotes.** Later stages quote stored sources, so the stored text must not be rewritten by an agent, and the same page should always give the same text.
- **Safety over quality.** The owner weighs a third-party tool's security and community support above extraction quality; a tool that extracts poorly can be replaced later.

## Options considered

- **Keep raw HTML** (before): nothing lost, but stores the cruft the owner does not want.
- **Have the agent clean the page**: no new tool, but an agent can change wording, and its output varies run to run.
- **Strip tags with an HTML-to-text converter** (pandoc, lynx, w3m): keeps menus, footers and cookie notices as text.
- **Mozilla Readability** (Firefox Reader View): widely used, but a JavaScript library that needs Node and a wrapper, and it scored lower in the one independent benchmark found (word-bag F1 0.736 against 0.841, [WCXB preprint](https://arxiv.org/html/2605.21097v1)).
- **Trafilatura 2.4.0, fed a page `curl` saved (chosen)**: Apache-2.0, actively released, about 18.7 million PyPI downloads a month, no known vulnerabilities in OSV for it or its two companion packages, CodeQL scanning on its repository. Its gaps: releases carry no PyPI provenance, there is no `SECURITY.md`, and one maintainer makes most commits.
- **Store both the HTML and the extracted content**: lets a page be extracted again, but keeps the cruft.

## Decision

- A web page is stored as `page.md`, the Markdown trafilatura extracts. The downloaded HTML is kept only in a temporary folder and deleted.
- `curl` fetches the page. Trafilatura reads only that saved file from standard input and is never given a URL, so it does not go online.
- Trafilatura is pinned to 2.4.0 and installed with pipx, in its own environment, only after the owner agrees. `stages/01-intake/references/tools.md` holds the pin and how to move it.
- Each `source.md` records the tool version that produced the content.
- The goal "store it unchanged" becomes "store it as a pinned tool produced it, never edited by an agent". YouTube transcripts already worked this way.

Checked before adopting, on two pages (a Python documentation page and a Martin Fowler article): extraction ran with networking blocked, gave byte-identical output on a second run, kept code blocks, and left no script, style or menu text.

## Consequences

- Content trafilatura drops cannot be recovered from storage; the page must be fetched again, and it may have changed.
- Pages that build their content in the browser give an empty or tiny `page.md`; intake then asks the owner for a PDF, as before.
- Updating trafilatura is a deliberate change to `tools.md`, with a vulnerability check, not an automatic upgrade.
- Replacing trafilatura later changes only the web page step and `tools.md`; existing sources keep the version that made them.

## Links

- `stages/01-intake/references/tools.md`
- [Trafilatura](https://github.com/adbar/trafilatura)
- [WCXB benchmark preprint](https://arxiv.org/html/2605.21097v1)
