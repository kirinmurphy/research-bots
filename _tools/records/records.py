"""Read and write the Markdown that intake and parsing store: records, index tables, whole files.

A module for other scripts, not a command. Python's -I leaves a script's own folder off the
import path, so each script that uses this adds this folder first:

    sys.path.insert(0, str(Path(__file__).resolve().parents[N] / "_tools" / "records"))

Every shape read here is described in the references of the stage that writes it.
"""
import os
import re
from collections import namedtuple

FIELD = re.compile(r"^- (\w[\w ]*):(.*)$", re.MULTILINE)
TITLE = re.compile(r"^# (.+)$", re.MULTILINE)
UNESCAPED_BAR = re.compile(r"(?<!\\)\|")
RULE = re.compile(r"[|\s:-]+")

# An index file: the lines above its table, the rows as lists of cells, and the lines below.
Index = namedtuple("Index", "before rows after")


def read_title(text):
    """The first heading, or an empty string."""
    title = TITLE.search(text)
    return title.group(1).strip() if title else ""


def read_fields(text):
    """Every "- Name: value" line, by name. The last one counts when a name is repeated."""
    return {name: value.strip() for name, value in FIELD.findall(text)}


def read_index(text):
    """An index's rows, without its heading row and rule, and the lines around the table so they can be kept."""
    before, table, after = [], [], []
    for line in text.splitlines():
        if line.startswith("|"):
            table.append(line)
        else:
            (after if table else before).append(line)
    if len(table) > 1 and RULE.fullmatch(table[1]):
        del table[:2]
    return Index(before, [split_row(line) for line in table], after)


def write_index(path, index, title, columns):
    """Write the index, starting a new one with its title and columns. Leaves a file that is already right alone."""
    before = index.before if any(line.strip() for line in index.before) else [f"# {title}", ""]
    table = [make_row(columns), make_row(["---"] * len(columns)), *map(make_row, index.rows)]
    text = "\n".join([*before, *table, *index.after]) + "\n"
    if text != read_if_stored(path):
        write_whole(path, text)


def split_row(line):
    cells = [cell.strip().replace("\\|", "|") for cell in UNESCAPED_BAR.split(line)[1:]]
    return cells[:-1] if cells and not cells[-1] else cells


def make_row(cells):
    return "| " + " | ".join(str(cell).replace("|", "\\|") for cell in cells) + " |"


def read_if_stored(path):
    """The file's text, or an empty string when there is no file. Raises when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def write_whole(path, text):
    """Write all of the text or nothing, so a failed write cannot leave half a file or lose the earlier one."""
    partial = path.with_name(f".{path.name}.partial")
    try:
        partial.write_bytes(text.encode("utf-8", errors="replace"))
        partial.replace(path)
    finally:
        if partial.exists():
            partial.unlink()


def say(text, stream):
    """Print without ever changing the exit code, which tells the caller the result."""
    if stream is None:  # It was closed before the script started.
        return
    try:
        # A title the terminal cannot show must not stop the script.
        stream.reconfigure(errors="backslashreplace")
        print(text, file=stream, flush=True)
    except OSError:
        # Python writes what is left as it exits, and would fail again with its own exit code.
        os.dup2(os.open(os.devnull, os.O_WRONLY), stream.fileno())
