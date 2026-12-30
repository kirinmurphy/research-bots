# Intake tools

The command-line tools intake runs, the version each is pinned to, and how to install it. Install a tool only after the owner says yes; never install one on your own.

| Tool | Used for | Pinned version | Check | Install (after the owner agrees) |
| --- | --- | --- | --- | --- |
| `yt-transcript-cli` | YouTube transcripts | none | `command -v yt-transcript-cli` finds it; for its version, see "Read the transcript tool's version" below | `pipx install yt-transcript-cli` (Python 3.11 or newer; see [its README](https://github.com/kirinmurphy/youtube-transcript-cli)) |
| `trafilatura` | The readable content of a web page, as Markdown | `2.4.0` | `trafilatura --version` prints `Trafilatura 2.4.0` | `pipx install trafilatura==2.4.0` (Python 3.10 or newer) |
| `yt-dlp` | Listing a playlist or channel, and nothing else | none | `yt-dlp --version` | `pipx install yt-dlp` (Python 3.10 or newer) |

`pipx` installs each tool in its own environment, apart from the system Python. If `pipx` itself is missing, tell the owner and stop; on macOS it installs with `brew install pipx`.

## Read the transcript tool's version

The tool has no version option, and `pipx list` fails where it cannot write its log. Ask the Python it is installed with:

```bash
"$(dirname "$(readlink -f "$(command -v yt-transcript-cli)")")/python" -c 'import importlib.metadata as m; print("yt-transcript-cli", m.version("yt-transcript-cli") + ", youtube-transcript-api", m.version("youtube-transcript-api"))'
```

## When a tool fails in a sandbox

`yt-transcript-cli` stops with `Could not find a suitable TLS CA certificate bundle` when an agent's sandbox hides `.pem` files, because the tool's own certificates are in one. Give it the system's certificates, then run the same command again:

```bash
REQUESTS_CA_BUNDLE=/etc/ssl/cert.pem yt-transcript-cli -q -o <copy> -- <video id>
```

That path is for macOS; most Linux systems have `/etc/ssl/certs/ca-certificates.crt`. Certificates are still checked. Never turn that check off. Write the command you ran, with this setting, on the record's `How` line.

## List a playlist or channel

`yt-dlp` lists the videos without downloading any:

```bash
yt-dlp --flat-playlist --print "%(playlist_index)s %(id)s %(title)s" "<playlist or channel URL>"
```

1. Leave out every video whose id a record in `sources/` or `failed/` already names, unless the owner asks for those videos too, or to take them in again. Step 2 of Process then says what to do with each. When the request also asks to parse, or what to explore, a stored video it covers is not taken in again but still goes on to that step: another subject may be the only one that has parsed it.
2. Take the ones the request picks out, such as "the five newest not yet captured". When it does not say which, show the list and ask.
3. The list is in the playlist's own order, which need not be by date. When the owner asked for the newest, say in the report which order you used.
4. Say in the report how many videos were left out and why: already stored, unavailable, or not asked for. Name the stored ones that went on to be parsed.

## Why trafilatura, and how it is kept safe

Later stages read a web page as its readable content (headings, paragraphs, lists, tables and most code), without the HTML, scripts, styles and menus around it. A tool does this, not the agent, so the same page always gives the same text and quotes stay traceable.

- **Never let it fetch.** `curl` downloads the page; trafilatura only reads that saved file from standard input. Never pass it a URL (`-u`) or a URL list (`-i`).
- **Pinned.** Its PyPI releases carry no provenance linking them to the source code, so a newer version is installed only when the owner decides to update this table.
- **Recorded.** Each source's `source.md` names the version that produced it, so sources made by a bad release can be found.
- **Checked and backed up.** It drops content without warning: on some pages code examples, captions and diagrams are missing from `page.md`. Intake's check compares the two files and reports the text that was lost. It cannot see a lost image, so `page.html` is kept as a backup.
- **Replaceable.** If its output is poor for a kind of page, change this table and the web page step; stored sources keep the version that made them.

To move to a new version: check it for known vulnerabilities (for example at [osv.dev](https://osv.dev)), update the pinned version here, and note the change in `CHANGELOG.md`.
