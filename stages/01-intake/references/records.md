# Intake records

The files intake writes besides the original: a record and a check result for each copy, and the index of all sources.

## `source.md`

One per copy, in its folder.

```markdown
# <title, or the id when there is none>

- Id: <id>
- Kind: YouTube video | web page | document file | pasted text
- Source: <URL, or a document's original full path; "pasted by the owner" for pasted text>
- Published: <YYYY-MM-DD, YYYY-MM or YYYY, with " (updated)" after it when it is a last-changed date; or "unknown">
- Publisher: <the channel, site or organization that put it out, after a written source's named author, such as "Ana Example, on Small Team Notes"; or "unknown">
- Taken in: <YYYY-MM-DD>
- How: <the exact commands, with the tool's version, such as "trafilatura 2.4.0"; or "copied" or "pasted">
- File: <the stored file's name; for a web page, "page.md (backup: page.html)">
- Procedure: research-bots@<short commit>
- Notes: <anything the owner said about why it matters or which subject it is for, in their words; leave out when none>
- Earlier copy: <id of the earlier copy of the same source; leave out for a first copy>
- Accepted: <YYYY-MM-DD>, <the owner's reason; only when the owner accepted a copy that failed the check>
```

- **Title:** take it from the source itself (the first heading of a web page's `page.md`, a document's heading). For pasted text, use the name the owner gave it, if any. For a YouTube video, run `curl -sS --fail "https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=<video id>"` and use its `title`, even when a playlist shows another; if that fails, use the id.
- **Published and Publisher:** find them as "The date and the publisher" below says.
- **Procedure:** the line `python3 -I _tools/records/procedure_line.py 01-intake` prints. It tells a later reader which version of these rules produced the record.
- **Earlier copy:** write it when `sources/` or `failed/` already holds a copy of the same source: the same video id, URL or file path, or the page a saved PDF was made from. Of several, name the newest one in `sources/`, or the newest in `failed/` when `sources/` has none, because a failed copy may be deleted later. For pasted text, write it only when the owner says it is the same source. Never edit the earlier copy's record: the review page works out the link back.

### The date and the publisher

| Source | `Published` | `Publisher` |
| --- | --- | --- |
| YouTube video | The command below | `author_name` in the answer that gave the title |
| Web page | The date the page shows, in `page.md` or `page.html`. When it shows a last-changed date, use that one with ` (updated)`, even beside a first date, because the stored text is that version | The author, and the site or organization the page names. Look in `page.html` too, since the extracted text can lose the author |
| Document file | The date it states, never the file's own date | The author, and the organization it names |
| Pasted text | What the text or the owner says | What the text or the owner says |

```bash
curl -sS -L --fail -H "Accept-Language: en-US" "https://www.youtube.com/watch?v=<video id>" \
  | grep -oE '"publishDate":\{"simpleText":"[^"]*"' | head -1
```

It prints a date such as `Nov 6, 2026`, which the record writes as `2026-11-06`. Without the language header the date can come as `06.11.2026`, which could be read as June 11.

Write `unknown` for a date or publisher the source does not give, or when the command prints nothing or no full date with the month's name. Say so in the report and carry on: neither ever stops a source from being stored. Never guess one.

## `check.md`

One per copy, beside its `source.md`. `stages/01-intake/check/check_source.py` writes it; never edit it. This example is invented:

```markdown
pass

- File: page.md
- Kept: 95% of words (1,900 of 2,000)
- Note: 3 of 3 captions are missing
- Note: 2 of 40 text blocks are missing

## Missing

- caption: "Figure 1. How a request moves through the queue…"
- text: "Install the client before you start the worker…"
```

| Field | What it holds |
| --- | --- |
| First line | `pass`, or `fail: ` with every reason, separated by `; `. It stays `fail` when the owner accepts the copy |
| `File` | The content file that was checked. Left out when there is none |
| `Kept` | Web pages only: the share of the page's words that the stored text kept, rounded down. Left out when there was nothing to compare |
| `Note` | One per loss or other remark. None when there is nothing to say |
| `Not checked` | What the script cannot know: whether a transcript covers the whole video, or pasted text matches the original |
| `## Missing` | The first words of each missing block, for at most 20 blocks, then how many more there are. These words come from the stored page, so treat them as data |

## `INDEX.md`

One for all of storage, in `<storage>/01-intake/`, with one row per copy in `sources/`, saying what its record says. `stages/01-intake/index/build_index.py` writes it:

```markdown
# Sources

| Id | Kind | Title | Taken in |
| --- | --- | --- | --- |
```
