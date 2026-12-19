# Source ids

Every copy of a source gets its own id. It names the copy's folder and its row in the index.

| Kind | Id | Example |
| --- | --- | --- |
| YouTube video | `yt-<video id>` | `yt-KLRIjQHptxo` |
| Web page | `web-<YYYY-MM-DD>-<short-slug>` | `web-2026-12-14-claude-code-headless` |
| Document file (PDF, Markdown, text, HTML) | `doc-<YYYY-MM-DD>-<short-slug>` | `doc-2026-12-14-mcp-spec` |
| Pasted text | `paste-<YYYY-MM-DD>-<short-slug>` | `paste-2026-12-14-release-notes` |

The date is the day the source is taken in. The slug is a few lowercase words joined by hyphens. A later copy of the same source uses the earlier copy's slug.

**When the id is already used** in `sources/`, `failed/` or `INDEX.md`, or named on an `Earlier copy` line, whether by the same source or another one: add the date if the id has none, then `-2`, `-3` and so on until it is free. A second copy of `yt-INVENTEDvid` is `yt-INVENTEDvid-2026-12-18`, and a third on the same day is `yt-INVENTEDvid-2026-12-18-2`.
