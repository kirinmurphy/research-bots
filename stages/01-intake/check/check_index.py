"""Compare INDEX.md with the stored sources: does every source have one row that matches its record?

Usage: python3 -I stages/01-intake/check/check_index.py <subject folder>

Reads <subject folder>/01-intake/INDEX.md and each record in sources/, writes nothing, and never
goes online. Prints one line for each difference, such as "INDEX.md: web-1 has no row".
Exit codes: 0 the index matches; 1 a difference, or a record that could not be read, whose
row could not be compared; 2 the check could not run, and the message says why.
"""
import os
import re
import stat
import sys
from collections import Counter
from pathlib import Path


class CannotCheck(Exception):
    """The subject folder needs correcting before the check can run."""


def main(argv):
    if len(argv) != 1:
        say("Usage: check_index.py <subject folder>", sys.stderr)
        return 2
    # Resolving the path is inside the try: Python would exit 1, which means "differences found".
    try:
        intake = Path(argv[0]).expanduser().resolve() / "01-intake"
        if not intake.is_dir():
            raise CannotCheck(
                f"No 01-intake folder in {intake.parent}. Check the subject folder path, or take in a source first.")
        rows = load_index(intake / "INDEX.md")
        sources, unreadable = load_records(intake / "sources")
        differences = compare_index(rows, sources)
    except CannotCheck as problem:
        say(f"The check did not run: {problem}", sys.stderr)
        return 2
    except OSError as error:
        say(f"The check did not run. Could not read {error.filename}: {error.strerror or error}", sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - Python would exit 1, which means "differences found" to the caller
        say(f"The check did not run: {type(error).__name__}: {error}", sys.stderr)
        return 2
    lines = [f"Could not read {path}: {reason}" for path, reason in unreadable]
    lines += [f"INDEX.md: {difference}" for difference in differences]
    say("\n".join(lines) or "INDEX.md matches sources/", sys.stdout)
    return 1 if lines else 0


def load_records(parent):
    """What each source's record says, and (path, reason) for each record that could not be read."""
    sources, unreadable = [], []
    if parent.exists() and not parent.is_dir():
        raise CannotCheck(f"{parent} is not a folder")
    # A new subject folder has no sources/ yet.
    folders = sorted(parent.iterdir()) if parent.is_dir() else []
    # stat() rather than is_dir(): from Python 3.14, is_dir() answers False when it cannot look,
    # which would skip a source folder and could report a match without having seen it.
    for folder in [folder for folder in folders if stat.S_ISDIR(folder.stat().st_mode)]:
        try:
            # A folder with no record cannot be compared, so it is unreadable, not empty.
            text = (folder / "source.md").read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            unreadable.append((folder / "source.md", error.strerror or str(error)))
            sources.append({"id": folder.name, "recordRead": False})
            continue
        title = re.search(r"^# (.+)$", text, re.MULTILINE)
        sources.append({
            "id": folder.name,
            "recordRead": True,
            "title": title.group(1).strip() if title else folder.name,
            "fields": dict(re.findall(r"^- (\w[\w ]*): (.*)$", text, re.MULTILINE)),
        })
    return sources, unreadable


def compare_index(rows, sources):
    """Describe each difference between the index's rows and the stored sources."""
    by_id = {source["id"]: source for source in sources}
    indexed = Counter(row[0] for row in rows)
    differences = [f"{name} has no row" for name in by_id if name not in indexed]
    differences += [f"{name} has {count} rows" for name, count in indexed.items() if count > 1]
    for name, kind, title, taken_in in rows:
        source = by_id.get(name)
        if not source:
            differences.append(f"{name} has a row but no folder in sources/")
            continue
        if not source["recordRead"]:
            continue
        recorded = source["fields"]
        for column, shown, expected in (
            ("kind", kind, recorded.get("Kind", "")),
            ("title", title, source["title"]),
            ("date", taken_in, recorded.get("Taken in", "")),
        ):
            if shown != expected.strip():
                differences.append(f'{name} has the {column} "{shown}", but its record says "{expected.strip()}"')
    return differences


def load_index(index):
    """The index's rows as (id, kind, title, taken in). A title writes "|" as "\\|"."""
    rows = []
    for line in read_if_stored(index).splitlines():
        if not line.startswith("|") or re.fullmatch(r"[|\s:-]+", line):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)[1:5]]
        if cells[0] != "Id":
            rows.append(cells + [""] * (4 - len(cells)))
    return rows


def read_if_stored(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def say(text, stream):
    """Print without ever changing the exit code, which tells the caller the result."""
    if stream is None:  # It was closed before the script started.
        return
    try:
        # A title the terminal cannot show must not stop the check.
        stream.reconfigure(errors="backslashreplace")
        print(text, file=stream, flush=True)
    except OSError:
        # Python writes what is left as it exits, and would fail again with its own exit code.
        os.dup2(os.open(os.devnull, os.O_WRONLY), stream.fileno())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
