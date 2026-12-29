# 0011. Keep a web page's HTML beside its extracted content

- Status: Accepted
- Date: 2026-12-16
- Amends: [0010](0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md) (whether the downloaded HTML is kept)

## Context

[0010](0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md) stored only the text trafilatura extracts and deleted the HTML. The first real intake, of an arXiv paper, showed a cost it had underestimated. The text said "A typical stage contract looks like this:" and the code example that followed was gone, along with every figure and table caption and all the diagrams. Trafilatura's `--recall` and `--precision` options dropped the code example too. The two pages tested for 0010 had kept their code, so that test did not predict this.

Later stages are read by AI. Missing diagrams rarely matter to it, but missing code does, and nothing in the extracted text shows that something is gone. The page may also change or disappear, so fetching it again is not a reliable way back.

## Options considered

- **Extracted content only** (0010): clean, but loses content without warning or a way back.
- **A converter that keeps all the text**: untested; expected to keep menus and footers, and another tool to vet.
- **HTML only**: nothing is lost, but each read is several times larger (about 265 KB against 72 KB for that paper).
- **Both, reading the extracted content (chosen)**: one extra file that is rarely opened.

## Decision

- Intake stores `page.html`, as downloaded, beside `page.md`.
- `page.md` is the file every stage reads. `page.html` is opened only when `page.md` seems to be missing something.
- The rest of 0010 stands: `curl` fetches, and trafilatura is pinned and reads only the saved file.

## Consequences

- A page can be extracted again later, with a newer version or another tool, without fetching it.
- Content missing from `page.md` is still easy to overlook. The backup makes it recoverable; it does not detect it.
- Images and other files a page links to are not saved.

## Links

- `stages/01-intake/CONTEXT.md`: the web page step
- `stages/01-intake/references/tools.md`
