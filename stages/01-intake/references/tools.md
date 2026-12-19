# Intake tools

The command-line tools intake runs, the version each is pinned to, and how to install it. Install a tool only after the owner says yes; never install one on your own.

| Tool | Used for | Pinned version | Check | Install (after the owner agrees) |
| --- | --- | --- | --- | --- |
| `yt-transcript-cli` | YouTube transcripts | none | `command -v yt-transcript-cli` finds it; `pipx list --short` shows its version | `pipx install yt-transcript-cli` (Python 3.11 or newer; see [its README](https://github.com/kirinmurphy/youtube-transcript-cli)) |
| `trafilatura` | The readable content of a web page, as Markdown | `2.4.0` | `trafilatura --version` prints `Trafilatura 2.4.0` | `pipx install trafilatura==2.4.0` (Python 3.10 or newer) |

`pipx` installs each tool in its own environment, apart from the system Python. If `pipx` itself is missing, tell the owner and stop; on macOS it installs with `brew install pipx`.

## Why trafilatura, and how it is kept safe

Later stages read a web page as its readable content (headings, paragraphs, lists, tables and most code), without the HTML, scripts, styles and menus around it. A tool does this, not the agent, so the same page always gives the same text and quotes stay traceable.

- **Never let it fetch.** `curl` downloads the page; trafilatura only reads that saved file from standard input. Never pass it a URL (`-u`) or a URL list (`-i`).
- **Pinned.** Its PyPI releases carry no provenance linking them to the source code, so a newer version is installed only when the owner decides to update this table.
- **Recorded.** Each source's `source.md` names the version that produced it, so sources made by a bad release can be found.
- **Checked and backed up.** It drops content without warning: on some pages code examples, captions and diagrams are missing from `page.md`. Intake's check compares the two files and reports the text that was lost. It cannot see a lost image, so `page.html` is kept as a backup.
- **Replaceable.** If its output is poor for a kind of page, change this table and the web page step; stored sources keep the version that made them.

To move to a new version: check it for known vulnerabilities (for example at [osv.dev](https://osv.dev)), update the pinned version here, and note the change in `CHANGELOG.md`.
