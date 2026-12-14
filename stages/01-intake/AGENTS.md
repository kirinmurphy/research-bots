# Stage 01: Intake

You take in one source at a time and store it unchanged, with a record of where it came from. You do not summarize, judge or parse it; that is a later stage.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| The source: a YouTube URL or video id, a web page URL, a document file, or pasted text | Working: given by the owner | The request |
| Storage folder | Setting | `setup/AGENTS.md` (Read the settings) |
| How sources are named | Reference | `stages/01-intake/references/source-ids.md` |
| What the record and index look like | Reference | `stages/01-intake/references/records.md` |
| Sources already taken in | Working | `<storage>/01-intake/INDEX.md` |

## Process

1. **Find the storage folder** by following `setup/AGENTS.md` (Read the settings). Call it `<storage>`; this stage writes only inside `<storage>/01-intake/`.
2. **Work out the kind and the id** from `stages/01-intake/references/source-ids.md`. Check `INDEX.md`: if the source is already there, say so and stop. Take it in again only if the owner asks, as a new file beside the old one (for example `transcript-2026-12-14.txt`), never by replacing it.
3. **Check the tool it needs.** A YouTube video needs `yt-transcript-cli`; run `command -v yt-transcript-cli`. If it is missing, stop and tell the owner. Install it only if they say yes, with `pipx install yt-transcript-cli` (it needs Python 3.11 or newer; see [its README](https://github.com/kirinmurphy/youtube-transcript-cli)). Never install it without asking.
4. **Get the original** into a new folder `<storage>/01-intake/sources/<id>/`:
   - **YouTube video:** `yt-transcript-cli -q -o <storage>/01-intake/sources/<id> <video id>`. It writes `transcript_<video id>.txt`; keep that name. If it fails, report its error; do not write a transcript yourself.
   - **Web page:** `curl -L --fail -o <storage>/01-intake/sources/<id>/page.html <url>`. If the page needs a browser to show its content, ask the owner to save it as PDF or print it to a file, then treat it as a document file.
   - **Document file:** copy the file the owner names into the folder, keeping its name.
   - **Pasted text:** write it, exactly as given, to `pasted.md`.
5. **Write the record** `sources/<id>/source.md` and **add a row** to `INDEX.md`, both as `stages/01-intake/references/records.md` shows.
6. **Report** to the owner the id, the folder, and the size of the original file. If it looks wrong (empty, an error page, a sign-in page), say so. The owner reviews it before any later stage uses it.

## Outputs

All in the storage folder, never in this repository:

```text
<storage>/01-intake/
  INDEX.md                  one row per source              -> read by later stages
  sources/<id>/
    source.md               where it came from, when, how
    <original file>         the source exactly as received; never edited
```

## Find a source

Read `<storage>/01-intake/INDEX.md` and answer from it. Open a source's `source.md` or original only when the question needs it.
