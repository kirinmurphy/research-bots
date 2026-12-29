# 0024. Have scripts keep the indexes and read the records

- Status: Accepted
- Date: 2026-12-29
- Amends: [0014](0014-keep-scripts-that-several-stages-use-in-tools.md) (a script that only compared intake's index)

## Context

The agent wrote each row of intake's and parsing's `INDEX.md` by hand. A script then compared intake's index with the records, and the procedure told the agent how to repair each kind of difference. Parsing's index had no check. Every value in both comes from a file that is already stored, except which findings file a row names and whether the owner rejected it. [ICM](https://github.com/RinDig/icm-architect/blob/main/references/core.md) has scripts write indexes, because hand-kept ones drift.

Three scripts also read `source.md`, each with its own copy of the code and slightly different rules for a field.

## Options considered

- **Add a check for parsing's index too**: finds mistakes, but the agent still makes them and needs instructions to repair them.
- **Rebuild both indexes from the files (partly chosen)**: right for intake. For parsing it would have to guess which of several findings files counts, and would lose the ` (rejected)` mark.
- **Rebuild intake's; update one row at a time in parsing's (chosen)**: the two facts only the owner decides are options of the command.

## Decision

- `stages/01-intake/index/build_index.py` replaces `check_index.py`. It writes intake's index from the records. It keeps a row whose folder is gone or whose record it cannot read, and names it for the owner, because that row may be all that is left of the source. It adds no row for a source that was never checked, or whose fail the owner has not accepted. Before, a failed copy found in `sources/` got a row.
- `stages/02-parsing/index/update_index.py` writes one source's row from its findings file. It refuses to point a row at another file without `--replace`; `--reject` and `--accept` set and clear the mark, and none of the three can be combined.
- `_tools/records/records.py` is the one place that reads records and index tables. Scripts run with `python3 -I`, which hides their own folder, so each adds that folder to its path by name.
- `_tools/records/procedure_line.py` prints the `Procedure` line of source records, findings and their check files, shortlists, recommendations and research answers, in place of the same two Git commands written out in four references.

## Consequences

- The format of both indexes is unchanged. On the 10 stored sources the scripts produced the same files as before, byte for byte.
- A change to how a record is read reaches the source check, both index scripts and the review page at once.
- The quote check still reads findings files itself: it must refuse what it does not recognize, where `records.py` skips it.

## Links

- [0014](0014-keep-scripts-that-several-stages-use-in-tools.md), [0013](0013-check-each-source-with-a-script-before-it-counts-as-stored.md), [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md)
