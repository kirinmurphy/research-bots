# The review page

`<storage>/viewer.html` shows everything stored, from each source to its claims, the ideas they fed, the research and the owner's decision, with links both ways. It opens on where things stand and what waits for the owner. It is for the owner to read: no stage takes anything from it, and nothing can be changed on it. A script builds it anew from the stored files each time.

`<storage>` is the folder that holds every subject folder and `01-intake/`; `setup/AGENTS.md` (Read the settings) says how to find it.

## Build it

```bash
python3 -I _tools/viewer/build_viewer.py <storage>
```

| When | How often |
| --- | --- |
| A stage has finished its files and is about to report | Once for each report, however many sources or stages the request covers. A stage that hands over to another one leaves it to that stage. If that one stops before it builds the page, build it before you report |
| A decision, or a correction to something the page shows, has been recorded | Once, after the last file it changes |
| The owner asks to look at what is stored | Once, before you give them the path |

This page is the one file a stage may write outside its own folder.

## Tell the owner

- Give the path of `<storage>/viewer.html`, to open in a browser, and what to open on it: the source, the run, the idea or the answer this work was about.
- Pass on every line that starts with `Could not read` or `Leads nowhere`: the page may be missing what the line names. Change none of those files because of it.
- If the build does not finish, report its message and go on. What was stored stays stored, and an earlier page stays as it was.
- The page holds full copies of every source and facts about the owner's projects. Keep it out of this repository, and tell the owner what it holds if they want to share it.
