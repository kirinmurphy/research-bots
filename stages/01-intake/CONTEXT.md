# Stage 01: Intake

You take in one source at a time and store its content as a tool produced it, never edited by you, with a record of where it came from. A script checks each copy before it counts as stored. You do not summarize, judge or parse it; that is a later stage.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| The source: a YouTube URL or video id, a web page URL, a document file, or pasted text | Working: given by the owner | The request |
| Storage folder and subject folder | Setting | `setup/AGENTS.md` (Find the subject folder) |
| How sources are named | Reference | `stages/01-intake/references/source-ids.md` |
| What the record, the check's result and the index look like | Reference | `stages/01-intake/references/records.md` |
| Tools, pinned versions, how to install | Reference | `stages/01-intake/references/tools.md` |
| Sources already taken in | Working | `<subject folder>/01-intake/INDEX.md` and `<subject folder>/01-intake/sources/` |
| Copies that are not ready to use, when the folder exists | Working | `<subject folder>/01-intake/failed/` |

## Process

Every new copy is stored in `failed/` and moves to `sources/` only once it passes the check or the owner accepts it. Never delete a stored file or folder without the owner's yes. End every report with the line under "Copies not ready to use", even when you stop at an earlier step.

1. **Find the subject folder** by following `setup/AGENTS.md` (Find the subject folder). Call it `<subject folder>`, and the storage folder that holds it `<storage>`; this stage writes only inside `<subject folder>/01-intake/`, apart from the review page `<storage>/viewer.html`.
2. **Look for the source** in the records (`source.md`) in `sources/` and `failed/`: the same video id, URL or file path. If one matches, follow "When the source is already there". Pasted text never matches, and neither does a folder without a record; carry on with a new copy.
3. **Check the tool it needs.** A YouTube video needs `yt-transcript-cli`; a web page needs `trafilatura` at its pinned version. Run the check in `stages/01-intake/references/tools.md`. If the tool is missing or at another version, stop and tell the owner; install it only if they say yes, with the command in that file.
4. **Get the content** into a new folder `<subject folder>/01-intake/failed/<id>/`, called `<copy>` below. Pick an id from `stages/01-intake/references/source-ids.md` that `sources/`, `failed/`, `INDEX.md` and the records' `Earlier copy` lines do not use. If a tool stops with an error, report it and stop; leave what it wrote where it is.
   - **YouTube video:** `yt-transcript-cli -q -o <copy> -- <video id>`. Keep the `--`: some ids start with a hyphen, and without it the tool takes the id for an option. It writes `transcript_<video id>.txt`; keep that name. If it fails, report its error; do not write a transcript yourself. A `RequestBlocked` or `IpBlocked` error means YouTube refused this internet connection, not the video: suggest the owner switch VPN server, turn the VPN off, or try later. Do not use proxies or account cookies.
   - **Web page:** store both the page's HTML and its readable content:
     1. `curl -L --fail -o <copy>/page.html <url>`.
     2. `trafilatura --markdown --formatting < <copy>/page.html > <copy>/page.md`. Give trafilatura only the saved file, never the URL, so it does not go online.

     `page.md` is the file everyone reads. `page.html` is a backup for content the extraction dropped, such as a code example; open it only when `page.md` seems to be missing something.
   - **Document file:** copy the file the owner names into the folder, keeping its name. Store a file named `source.md` or `check.md`, in any mix of capitals, or one whose name starts with a dot, as `original-<name>`.
   - **Pasted text:** write it, exactly as given, to `pasted.md`.
5. **Write the record** `<copy>/source.md` as `stages/01-intake/references/records.md` shows. When an earlier copy of the source is stored, name it on the `Earlier copy` line.
6. **Run the check** as `## Check` below says.
7. **On a pass, file the copy:** move the folder to `<subject folder>/01-intake/sources/<id>/`, then add its row to `INDEX.md`. On a fail, leave it where it is.
8. **Build the review page and check the index**: run `python3 -I _tools/viewer/build_viewer.py <storage>`, then `python3 -I stages/01-intake/check/check_index.py <subject folder>`.
   - If the page builder fails, report the error; the copy is still stored.
   - Either script prints `Could not read <path>: <reason>` for each file or folder it could not read: give those lines to the owner, even for another subject, since the page may be missing what they name.
   - If the index check exits 1, it prints a line for each difference between `INDEX.md` and `sources/`. For a source whose record could not be read, tell the owner and change none of its rows until they answer, whatever its lines say. For every other source: for a missing row, do what the table under "When the source is already there" says, and correct a row that differs from its record. For a source in `sources/` with two or more rows, keep one, correct it if it differs from the record, and remove the others. For a row with no folder in `sources/`, tell the owner and change nothing until they answer.
   - If the index check exits 2, report its message and carry on; the copy is still stored.
9. **Report** to the owner the id, the folder, the size of the stored file, the check's result with any notes, and the path of `<storage>/viewer.html`, where they can read it. Say so when you finished an earlier copy instead of taking the source in anew, or changed a row of another source. On a fail the owner has not accepted, ask them to choose under "When a copy fails".

## Several sources at once

When the owner names several sources, take in only those; for a playlist or channel, ask which videos. Do steps 1 and 3 once, steps 2 and 4 to 7 for each source in turn, then step 8 once. One that fails or needs an answer waits while the rest go on, but when YouTube refuses the connection, leave the other videos too. Report once: a table with each source's result, then every question. If the owner also asked for parsing, parse those now in `INDEX.md` before reporting, and end with this stage's closing line, then parsing's.

When the owner also asked what to explore, for one source or several, first follow "With intake or parsing in the same request" in `stages/03-ranking/CONTEXT.md`, which asks every question before anything is taken in. Then take in, parse and rank, and report once, as it says.

## When the source is already there

Deal with every match in `failed/` first, then those in `sources/`. When the owner asked to take the source in again, a failed copy or one with an index row does not stop you: finish any other match as the table says, then carry on with a new copy.

| What you find | What to do |
| --- | --- |
| In `sources/` with an index row | Say so and stop |
| In `sources/` without an index row | If it has a `check.md`, add the row, then do steps 8 and 9. If not, it was never checked: move its folder to `failed/` and carry on from step 6 |
| In `failed/` with a record but no `check.md` | If its content is there, carry on from step 6. Otherwise offer to try again or delete it |
| In `failed/` with a pass, or with an `Accepted` line in its record | Carry on from step 7, filing it |
| In `failed/` with a fail and no `Accepted` line | Offer the choices under "When a copy fails" |

Taking a source in again makes a separate copy, with its own id, folder, record, result and row. Its record names an earlier copy; leave that copy as it is. Never put two copies in one folder.

## When a copy fails

Give the owner the reasons and the path of the review page, and ask them to choose:

| Choice | What to do |
| --- | --- |
| Accept it | Add the `Accepted` line to its `source.md`, then do steps 7 to 9, filing it. Leave `check.md` as it is. A copy with no `check.md` cannot be accepted |
| Try again | Take the source in again as a separate copy. If the page needs a browser to show its content, ask the owner to save it as PDF and take that in as a document file. Keep the failed copy; once the new one passes, offer to delete it |
| Delete it, now or in a later request | Name the folder and ask once more. On a yes, delete it and build the review page again. If the build fails, tell the owner that the old page still holds the deleted text and is safe to delete |
| Nothing yet | Leave it in `failed/` |

## Copies not ready to use

Once everything else is done, list the folders in `<subject folder>/01-intake/failed/` yourself and end the report with one line naming each of them:

```text
2 stored copies are not ready to use: web-2026-12-18-example (failed), yt-INVENTEDvid (unfinished)
```

A copy is `failed` when its `check.md` starts with `fail` and its record has no `Accepted` line; any other folder there is `unfinished`. With no folder there, leave the line out. Do not start work on a copy just because the line names it: finish it, as "When the source is already there" says, when the owner asks for that source or names that copy. For a folder without a record, offer to try again or delete it, and only when the owner names it.

## Outputs

All in the storage folder, never in this repository:

```text
<storage>/viewer.html     every subject's copies on one page, for the owner; rebuilt each time, safe to delete
<subject folder>/01-intake/
  INDEX.md                  one row per copy that passed or was accepted   -> read by later stages
  sources/<id>/             a copy that passed or was accepted
    source.md               where it came from, when, how
    check.md                what the check found
    <content file>          the source as the tool produced it; never edited
    page.html               web pages only: the page as downloaded, a backup
  failed/<id>/              the same files, for a copy that is not ready to use
```

## Check

Run this on each copy while it is in `failed/`, and never on one already in `sources/`:

```bash
python3 -I stages/01-intake/check/check_source.py <subject folder>/01-intake/failed/<id>
```

It checks whether intake finished properly, not whether the text matches the original word for word. It writes `check.md` beside the content, shaped as `stages/01-intake/references/records.md` shows.

| Result | Exit code | What it means |
| --- | --- | --- |
| `pass` | 0 | Ready to use. Notes list small losses, such as missing captions; give them to the owner |
| `fail: <reasons>` | 1 | Not ready: the owner decides, under "When a copy fails" |
| No result | 2 | The check could not run. Correct what the message names, usually the record, and run it again |

## Review sources

When the owner wants to look at what is stored, run step 8, give them the path of `<storage>/viewer.html` to open in a browser, and end with the line under "Copies not ready to use". The page opens on the list of subjects; choosing one shows its copies. It shows each copy's check result, with what the stored text lost, links copies of the same source to each other, and includes the copies in `failed/`. It contains full copies of every source in every subject: keep it out of this repository, and tell the owner so if they want to share it.

## Find a source

Read `<subject folder>/01-intake/INDEX.md` and answer from it. Open a source's `source.md` or stored file only when the question needs it. If the source is not in the index, look for its record in `<subject folder>/01-intake/failed/` and say what state it is in. When other copies of the source exist, in either folder, say so and give their ids: the `Earlier copy` lines in the records link them. End with the line under "Copies not ready to use".
