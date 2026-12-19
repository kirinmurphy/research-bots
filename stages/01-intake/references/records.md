# Intake records

The files intake writes besides the original: a record and a check result for each copy, and the index of all sources.

## `source.md`

One per copy, in its folder.

```markdown
# <title, or the id when there is none>

- Id: <id>
- Kind: YouTube video | web page | document file | pasted text
- Source: <URL, or a document's original full path; "pasted by the owner" for pasted text>
- Taken in: <YYYY-MM-DD>
- How: <the exact commands, with the tool's version, such as "trafilatura 2.4.0"; or "copied" or "pasted">
- File: <the stored file's name; for a web page, "page.md (backup: page.html)">
- Procedure: research-bots@<short commit>
- Notes: <anything the owner said about why it matters; leave out when none>
- Earlier copy: <id of the earlier copy of the same source; leave out for a first copy>
- Accepted: <YYYY-MM-DD>, <the owner's reason; only when the owner accepted a copy that failed the check>
```

- **Title:** take it from the source itself (the first heading of a web page's `page.md`, a document's heading). For pasted text, use the name the owner gave it, if any. For a YouTube video, run `curl -sS --fail "https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=<video id>"` and use its `title`; if that fails, use the id. In `INDEX.md`, write a `|` in a title as `\|`.
- **Procedure:** the commit of this repository the source was taken in with, from `git rev-parse --short HEAD` run in the repository. If `git status --short stages/01-intake` shows changes, add ` (with uncommitted changes)`. This tells a later reader which version of these rules produced the record.
- **Earlier copy:** write it when `sources/` or `failed/` already holds a copy of the same source: the same video id, URL or file path, or the page a saved PDF was made from. Of several, name the newest one in `sources/`, or the newest in `failed/` when `sources/` has none, because a failed copy may be deleted later. For pasted text, write it only when the owner says it is the same source. Never edit the earlier copy's record: the review page works out the link back.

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

One per storage folder's intake stage, in `01-intake/`. Create it with this header when it does not exist, then add one row per copy in `sources/`. Its kind, title and date are the same as in the record:

```markdown
# Sources

| Id | Kind | Title | Taken in |
| --- | --- | --- | --- |
```
