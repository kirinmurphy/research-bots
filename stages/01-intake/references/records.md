# Intake records

The two files intake writes besides the original: a record for each source, and the index of all sources.

## `source.md`

One per source, in `sources/<id>/`.

```markdown
# <title, or the id when there is none>

- Id: <id>
- Kind: YouTube video | web page | document file | pasted text
- Source: <URL or original file path; "pasted by the owner" for pasted text>
- Taken in: <YYYY-MM-DD>
- How: <the exact commands, with the tool's version, such as "trafilatura 2.4.0"; or "copied" or "pasted">
- File: <the stored file's name>
- Procedure: research-bots@<short commit>
- Notes: <anything the owner said about why it matters; leave out when none>
```

- **Title:** take it from the source itself (the first heading of a web page's `page.md`, a document's heading). For a YouTube video, leave the title as the id unless the owner gives one.
- **Procedure:** the commit of this repository the source was taken in with, from `git rev-parse --short HEAD` run in the repository. If `git status --short stages/01-intake` shows changes, add ` (with uncommitted changes)`. This tells a later reader which version of these rules produced the record.

## `INDEX.md`

One per storage folder's intake stage, in `01-intake/`. Create it with this header when it does not exist, then add one row per source:

```markdown
# Sources

| Id | Kind | Title | Taken in |
| --- | --- | --- | --- |
```
