"""Add or update the row for one findings file in parsing's INDEX.md, from what the file says.

Usage: python3 -I stages/02-parsing/index/update_index.py <findings file> [--replace | --reject | --accept]

Writes only <subject folder>/02-parsing/INDEX.md, which it finds from the findings file's own
path. The row names one file per source. When it names another file, nothing changes unless
--replace says to point it here. --reject adds the mark that makes ranking skip the file, and
--accept removes it; otherwise a mark stays only while the row keeps naming the same file.
Exit codes: 0 the row is right; 1 it was left alone, and the message says why; 2 the script
could not run, and the message says what to correct.
stages/02-parsing/references/findings.md describes the findings file and the index.
"""
import argparse
import re
import sys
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

COLUMNS = ("Source", "Title", "Findings", "Claims", "Parsed")
TITLE_START = "Findings: "
REJECTED = " (rejected)"
CLAIM_HEADING = re.compile(r"^### \d+\. \S", re.MULTILINE)


class CannotRun(Exception):
    """The findings file or its place needs correcting before the script can run."""


class LeftAlone(Exception):
    """The row must not change without a decision from the caller."""


def main(argv):
    parser = argparse.ArgumentParser(prog="update_index.py", description="Update one findings file's row in INDEX.md.")
    parser.add_argument("findings_file")
    # One at a time: with --replace, a mark meant for an older file would take the newer one out of use.
    change = parser.add_mutually_exclusive_group()
    change.add_argument("--replace", action="store_true", help="point a row that names another file at this one")
    change.add_argument("--reject", action="store_true", help="mark the findings rejected, so that ranking skips them")
    change.add_argument("--accept", action="store_true", help="remove the rejected mark")
    options = parser.parse_args(argv)
    try:
        path = Path(options.findings_file).expanduser().resolve()
        row = read_row(path)
        index_path = path.parents[2] / "INDEX.md"
        index = read_index(read_if_stored(index_path))
        rows = place(index.rows, row, options)
        write_index(index_path, index._replace(rows=rows), "Findings", COLUMNS)
    except LeftAlone as reason:
        say(f"The index was not changed: {reason}", sys.stdout)
        return 1
    except CannotRun as problem:
        say(f"The index was not updated: {problem}", sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - Python would exit 1, which means "left alone" to the caller
        say(f"The index was not updated: {type(error).__name__}: {error}", sys.stderr)
        return 2
    say(f"INDEX.md: {' | '.join(row)}", sys.stdout)
    return 0


def read_row(path):
    """The row the findings file calls for, without a mark."""
    source = path.parent.name
    if path.parents[1].name != "findings" or path.parents[2].name != "02-parsing" or not path.name.startswith("findings"):
        raise CannotRun(f"{path} is not a findings file at 02-parsing/findings/<source id>/findings*.md")
    # As the quote check reads it: a byte order mark or spaces at the end of a line change nothing.
    text = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8-sig").splitlines())
    header, _, body = text.partition("\n## ")
    fields = read_fields(header)
    title = read_title(header)
    parsed = re.match(r"\d{4}-\d{2}-\d{2}", fields.get("Parsed", ""))
    claims = len(CLAIM_HEADING.findall(("\n## " + body).partition("\n## Claims\n")[2].partition("\n## ")[0]))
    if fields.get("Source") != source:
        raise CannotRun(f'its Source line says "{fields.get("Source", "")}", but it is in the folder {source}')
    if not title.startswith(TITLE_START) or not parsed or not claims:
        raise CannotRun(f'{path} needs a "# {TITLE_START}<title>" heading, a date on its Parsed line, and a claim')
    return [source, title[len(TITLE_START):], f"findings/{source}/{path.name}", str(claims), parsed.group()]


def place(rows, row, options):
    """The index's rows with this one added or updated. Adds the mark to row when it carries one."""
    matches = [number for number, old in enumerate(rows) if old[0] == row[0]]
    if len(matches) > 1:
        raise LeftAlone(f"{row[0]} has {len(matches)} rows. Ask the owner which to keep")
    if not matches:
        if options.reject:
            raise LeftAlone(f"{row[0]} has no row to mark")
        return [*rows, row]
    old = rows[matches[0]]
    same_file = old[2] == row[2]
    if not same_file and not options.replace:
        raise LeftAlone(f"the row for {row[0]} names {old[2]}. Pass --replace only to point it at {row[2]}")
    if options.reject or (same_file and old[4].endswith(REJECTED) and not options.accept):
        row[4] += REJECTED
    return [*rows[:matches[0]], row, *rows[matches[0] + 1:]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
