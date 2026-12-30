# Unusual cases in intake

What to do when a source is already stored, or its copy does not pass the check. The steps named here are those of Process in `stages/01-intake/CONTEXT.md`.

## When the source is already there

Deal with every match in `failed/` first, then those in `sources/`. When the owner asked to take the source in again, a failed copy or one with an index row does not stop you: finish any other match as the table says, then carry on with a new copy.

| What you find | What to do |
| --- | --- |
| In `sources/` with an index row | Take in nothing, and leave its record as it is. If the request also asks to parse, or what to explore, go on to that with this copy. Otherwise say that it is stored and stop; if the owner named a subject, offer to parse it for that subject |
| In `sources/` without an index row | With a pass, or an `Accepted` line in its record, do steps 8 and 9. With no `check.md`, it was never checked: move its folder to `failed/` and carry on from step 6. With a fail and no `Accepted` line, move it to `failed/` and do as the last row of this table says |
| In `failed/` with a record but no `check.md` | If its content is there, carry on from step 6. Otherwise offer to try again or delete it |
| In `failed/` with a pass, or with an `Accepted` line in its record | Carry on from step 7, filing it |
| In `failed/` with a fail and no `Accepted` line | Offer the choices under "When a copy fails", below |

Taking a source in again makes a separate copy, with its own id, folder, record, result and row. Its record names an earlier copy; leave that copy as it is. Never put two copies in one folder.

## When a copy fails

Give the owner the reasons and the path of the review page, and ask them to choose:

| Choice | What to do |
| --- | --- |
| Accept it | Add the `Accepted` line to its `source.md`, then do steps 7 to 9, filing it. Leave `check.md` as it is. A copy with no `check.md` cannot be accepted |
| Try again | Take the source in again as a separate copy. If the page needs a browser to show its content, ask the owner to save it as PDF and take that in as a document file. Keep the failed copy; once the new one passes, offer to delete it |
| Delete it, now or in a later request | Name the folder and ask once more. On a yes, delete it and build the review page again. If the build fails, tell the owner that the old page still holds the deleted text and is safe to delete |
| Nothing yet | Leave it in `failed/` |
