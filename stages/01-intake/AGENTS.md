# Stage 01: Intake

You take in one source at a time and store its content as a tool produced it, never edited by you, with a record of where it came from. You do not summarize, judge or parse it; that is a later stage.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| The source: a YouTube URL or video id, a web page URL, a document file, or pasted text | Working: given by the owner | The request |
| Storage folder | Setting | `setup/AGENTS.md` (Read the settings) |
| How sources are named | Reference | `stages/01-intake/references/source-ids.md` |
| What the record and index look like | Reference | `stages/01-intake/references/records.md` |
| Tools, pinned versions, how to install | Reference | `stages/01-intake/references/tools.md` |
| Sources already taken in | Working | `<storage>/01-intake/INDEX.md` |

## Process

1. **Find the storage folder** by following `setup/AGENTS.md` (Read the settings). Call it `<storage>`; this stage writes only inside `<storage>/01-intake/`, apart from the review page `<storage>/viewer.html`.
2. **Work out the kind and the id** from `stages/01-intake/references/source-ids.md`. Check `INDEX.md`: if the source is already there, say so and stop. Take it in again only if the owner asks, in the same folder and never by replacing a file: put the date in each new file's name (`page-2026-12-14.html` with `page-2026-12-14.md`), and add `-2` if that name is taken too. When a tool picks the name itself, have it write to a temporary folder and copy the file in under the dated name. Add the new names to the `File` line of `source.md`.
3. **Check the tool it needs.** A YouTube video needs `yt-transcript-cli`; a web page needs `trafilatura` at its pinned version. Run the check in `stages/01-intake/references/tools.md`. If the tool is missing or at another version, stop and tell the owner; install it only if they say yes, with the command in that file.
4. **Get the content** into a new folder `<storage>/01-intake/sources/<id>/`:
   - **YouTube video:** `yt-transcript-cli -q -o <storage>/01-intake/sources/<id> <video id>`. It writes `transcript_<video id>.txt`; keep that name. If it fails, report its error; do not write a transcript yourself. A `RequestBlocked` or `IpBlocked` error means YouTube refused this internet connection, not the video: suggest the owner switch VPN server, turn the VPN off, or try later. Do not use proxies or account cookies.
   - **Web page:** store both the page's HTML and its readable content:
     1. `curl -L --fail -o <storage>/01-intake/sources/<id>/page.html <url>`.
     2. `trafilatura --markdown --formatting < <storage>/01-intake/sources/<id>/page.html > <storage>/01-intake/sources/<id>/page.md`. Give trafilatura only the saved file, never the URL, so it does not go online.

     `page.md` is the file everyone reads. `page.html` is a backup for content the extraction dropped, such as a code example; open it only when `page.md` seems to be missing something.

     If `page.md` is empty or holds only a few lines, the page probably needs a browser to show its content: delete the two files you just made, ask the owner to save the page as PDF or print it to a file, and treat that as a document file.
   - **Document file:** copy the file the owner names into the folder, keeping its name.
   - **Pasted text:** write it, exactly as given, to `pasted.md`.
5. **Write the record** `sources/<id>/source.md` and **add a row** to `INDEX.md`, both as `stages/01-intake/references/records.md` shows.
6. **Build the review page** with `python3 -I stages/01-intake/viewer/build_viewer.py <storage>`. If it fails, report the error; the source is still stored.
7. **Report** to the owner the id, the folder, the size of the stored file, and the path of `<storage>/viewer.html`, where they can read it. If it looks wrong (empty, an error page, a sign-in page, or text that introduces an example or list that is not there), say so. The owner reviews it before any later stage uses it.

## Outputs

All in the storage folder, never in this repository:

```text
<storage>/viewer.html         every source on one page, for the owner; rebuilt each time, safe to delete
<storage>/01-intake/
  INDEX.md                  one row per source              -> read by later stages
  sources/<id>/
    source.md               where it came from, when, how
    <content file>          the source as the tool produced it; never edited
    page.html               web pages only: the page as downloaded, a backup
```

## Review sources

When the owner wants to look at what is stored, run step 6 and give them the path of `<storage>/viewer.html` to open in a browser. It marks places where the stored text may have lost something. The page contains full copies of every source: keep it out of this repository, and tell the owner so if they want to share it.

## Find a source

Read `<storage>/01-intake/INDEX.md` and answer from it. Open a source's `source.md` or stored file only when the question needs it.
