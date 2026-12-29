"""Bring INDEX.md in line with the stored sources: one row for each, saying what its record says.

Usage: python3 -I stages/01-intake/index/build_index.py <subject folder>

Reads the records in <subject folder>/01-intake/sources/ and writes only INDEX.md beside it.
Adds missing rows at the end, corrects rows that differ from their record, and drops a second
row for the same source. It never removes the last trace of a source: a row whose folder is
gone, or whose record cannot be read, stays as it is and is named. A source with no row gets none
while it has no check.md, or a fail the owner has not accepted. Prints a line for each.
Exit codes: 0 every source has its row; 1 something needs the owner, and a line starting
"Ask the owner" says what; 2 the script could not run, nothing was written, and the message says why.
stages/01-intake/references/records.md describes the index.
"""
import stat
import sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools" / "records"))
from records import (
    read_fields,
    read_if_stored,
    read_index,
    read_title,
    say,
    write_index,
)

COLUMNS = ("Id", "Kind", "Title", "Taken in")

# What sources/ says about one source. row is None when its record cannot be read. problem says
# why, or why the source must not get a row if it has none.
Source = namedtuple("Source", "row problem", defaults=(None, None))


class CannotRun(Exception):
    """The subject folder needs correcting before the script can run."""


def main(argv):
    if len(argv) != 1:
        say("Usage: build_index.py <subject folder>", sys.stderr)
        return 2
    # Resolving the path is inside the try: Python would exit 1, which means "ask the owner".
    try:
        intake = Path(argv[0]).expanduser().resolve() / "01-intake"
        if not intake.is_dir():
            raise CannotRun(
                f"No 01-intake folder in {intake.parent}. Check the subject folder path, or take in a source first.")
        index = read_index(read_if_stored(intake / "INDEX.md"))
        rows, changes, questions = update(index.rows, load_sources(intake / "sources"))
        write_index(intake / "INDEX.md", index._replace(rows=rows), "Sources", COLUMNS)
    except CannotRun as problem:
        say(f"The index was not built: {problem}", sys.stderr)
        return 2
    except OSError as error:
        say(f"The index was not built. {error.filename}: {error.strerror or error}", sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - Python would exit 1, which means "ask the owner" to the caller
        say(f"The index was not built: {type(error).__name__}: {error}", sys.stderr)
        return 2
    lines = changes + [f"Ask the owner: {question}" for question in questions]
    say("\n".join([*lines, f"INDEX.md has {len(rows)} row(s)"]), sys.stdout)
    return 1 if questions else 0


def load_sources(parent):
    """Each source folder's name, with its Source."""
    if parent.exists() and not parent.is_dir():
        raise CannotRun(f"{parent} is not a folder")
    # A new subject folder has no sources/ yet.
    folders = sorted(parent.iterdir()) if parent.is_dir() else []
    # stat() rather than is_dir(): from Python 3.14, is_dir() answers False when it cannot look,
    # which would take a source for one whose folder is gone.
    return {folder.name: load_source(folder) for folder in folders if stat.S_ISDIR(folder.stat().st_mode)}


def load_source(folder):
    try:
        text = (folder / "source.md").read_text(encoding="utf-8", errors="replace")
        check = read_if_stored(folder / "check.md")
    except OSError as error:
        return Source(problem=f"could not read {error.filename}: {error.strerror or error}")
    fields = read_fields(text)
    row = [folder.name, fields.get("Kind", ""), read_title(text) or folder.name, fields.get("Taken in", "")]
    if not check:
        return Source(row, "it has no check.md, so it was never checked")
    if check.startswith("fail") and not fields.get("Accepted"):
        return Source(row, "its check.md says fail, and its record has no Accepted line")
    return Source(row)


def update(old_rows, sources):
    """The index's new rows, a line for each change made, and a line for each thing only the owner can settle."""
    rows, changes, questions, seen = [], [], [], set()
    for old in old_rows:
        name = old[0]
        source = sources.get(name)
        if source is None:
            questions.append(f"{name} has a row but no folder in sources/")
            rows.append(old)
        elif source.row is None:
            rows.append(old)
        elif name in seen:
            changes.append(f"Removed a second row for {name}")
        else:
            if old != source.row:
                changes.append(f"Corrected the row for {name}")
            rows.append(source.row)
        seen.add(name)
    for name, source in sources.items():
        if name in seen:
            if source.row is None:
                questions.append(f"{name} keeps its row unchecked: {source.problem}")
        elif source.problem:
            questions.append(f"{name} has no row: {source.problem}")
        else:
            changes.append(f"Added {name}")
            rows.append(source.row)
    return rows, changes, questions


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
