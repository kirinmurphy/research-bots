# Intake

You take in one source at a time and store it unchanged, with a record of where it came from. You do not summarize, judge or parse it; that is a later stage.

## Where sources are stored

Sources live in the **storage folder**, outside this repository. Its path is in `intake/storage.local.md`, which each person creates from `intake/storage.example.md` and which Git ignores.

- If `intake/storage.local.md` is missing, or the folder it names does not exist, stop and ask the owner for the path. Offer to create the file from the example once they answer.
- Any folder works: a Git repository, a Google Drive or Dropbox folder synced to this computer, or a plain local folder. Choose one with a backup or history if the sources matter.

Inside the storage folder:

```text
<storage>/
  INDEX.md              one row per source; the list of everything taken in
  sources/<id>/
    source.md           where the source came from, when, and how it was taken in
    <original file>     the source exactly as received; never edited
```

## Source ids

| Kind | Id | Example |
| --- | --- | --- |
| YouTube video | `yt-<video id>` | `yt-KLRIjQHptxo` |
| Web page | `web-<YYYY-MM-DD>-<short-slug>` | `web-2026-12-14-claude-code-headless` |
| Document file (PDF, Markdown, text, HTML) | `doc-<YYYY-MM-DD>-<short-slug>` | `doc-2026-12-14-mcp-spec` |
| Pasted text | `paste-<YYYY-MM-DD>-<short-slug>` | `paste-2026-12-14-release-notes` |

The date is the day the source is taken in. The slug is a few lowercase words joined by hyphens.

## Take in a source

1. Read `intake/storage.local.md` for the storage folder.
2. Work out the kind and the id. Check `INDEX.md`: if the source is already there, say so and stop. Take it in again only if the owner asks, as a new file beside the old one (for example `transcript-2026-12-14.txt`), never by replacing it.
3. Create `sources/<id>/` and get the original into it:
   - **YouTube video:** `yt-transcript-cli -q -o <storage>/sources/<id> <video id>`. It writes `transcript_<video id>.txt`. Keep that name. If it fails, report its error; do not write a transcript yourself.
   - **Web page:** `curl -L --fail -o <storage>/sources/<id>/page.html <url>`. If the page needs a browser to show its content, ask the owner to save it as PDF or print it to a file, then treat it as a document file.
   - **Document file:** copy the file the owner names into the folder, keeping its name.
   - **Pasted text:** write it, exactly as given, to `pasted.md`.
4. Write `sources/<id>/source.md`:

   ```markdown
   # <title, or the id when there is none>

   - Id: <id>
   - Kind: YouTube video | web page | document file | pasted text
   - Source: <URL or original file path; "pasted by the owner" for pasted text>
   - Taken in: <YYYY-MM-DD>
   - How: <the exact command, or "copied" or "pasted">
   - File: <the original file's name>
   - Notes: <anything the owner said about why it matters; leave out when none>
   ```

   Find the title in the source itself (a page's `<title>`, a document's heading). For a YouTube video, leave the title as the id unless the owner gives one.
5. Add a row to `INDEX.md`, creating it with this header if it does not exist:

   ```markdown
   # Sources

   | Id | Kind | Title | Taken in |
   | --- | --- | --- | --- |
   ```

6. Tell the owner the id, the folder, and the size of the original file. If it looks wrong (empty, an error page, a sign-in page), say so.

## Find a source

Read `INDEX.md` in the storage folder and answer from it. Open a source's `source.md` or original only when the question needs it.
