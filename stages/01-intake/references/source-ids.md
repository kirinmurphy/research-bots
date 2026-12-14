# Source ids

Every source gets one id. It names the source's folder and its row in the index.

| Kind | Id | Example |
| --- | --- | --- |
| YouTube video | `yt-<video id>` | `yt-KLRIjQHptxo` |
| Web page | `web-<YYYY-MM-DD>-<short-slug>` | `web-2026-12-14-claude-code-headless` |
| Document file (PDF, Markdown, text, HTML) | `doc-<YYYY-MM-DD>-<short-slug>` | `doc-2026-12-14-mcp-spec` |
| Pasted text | `paste-<YYYY-MM-DD>-<short-slug>` | `paste-2026-12-14-release-notes` |

The date is the day the source is taken in. The slug is a few lowercase words joined by hyphens.
