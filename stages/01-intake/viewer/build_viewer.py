"""Build viewer.html in a storage folder: one page for reviewing every stored source.

Usage: python3 -I stages/01-intake/viewer/build_viewer.py <storage folder>

Reads <storage>/01-intake/ (sources/, failed/ and INDEX.md) and writes only
<storage>/viewer.html, which can be deleted and rebuilt at any time. It also prints a
line for each file it could not read, which the page names too, and for each difference
between INDEX.md and sources/. The page holds full copies of the sources, so the script
refuses a storage folder inside a copy of this repository.
"""
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")
DATA_SLOT = "/*SOURCES*/[]"
PROBLEMS_SLOT = "/*PROBLEMS*/[]"
TEXT_SUFFIXES = {".md", ".txt", ".html", ".htm"}
PAGE_SUFFIXES = {".html", ".htm"}
OWN_FILES = {"source.md", "check.md"}

# Stored pages are untrusted. The viewer shows them in a frame that runs no scripts,
# and this policy stops them loading anything from the network. Links are switched off
# because following one would be blocked and leave the frame blank.
PAGE_PREFIX = (
    "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; "
    "style-src 'unsafe-inline'; img-src data:; font-src data:\">"
    "<style>body{font:16px/1.6 system-ui,sans-serif;max-width:46rem;margin:1.5rem auto;"
    "padding:0 1rem;color:#1c1f23;background:#fff}svg{max-width:100%;height:auto}"
    "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.3rem .5rem}"
    "a{pointer-events:none}</style>"
)


def main(argv):
    if len(argv) != 1:
        sys.exit("Usage: build_viewer.py <storage folder>")
    # A title the terminal cannot show must not stop the build.
    sys.stdout.reconfigure(errors="backslashreplace")
    storage = Path(argv[0]).expanduser().resolve()
    check_storage(storage)
    intake = storage / "01-intake"
    filed, failed = load_copies(intake / "sources"), load_copies(intake / "failed")
    link_copies(filed + failed)
    newest_first = sorted(filed + failed, key=lambda s: s["fields"].get("Taken in", ""), reverse=True)
    # A file outside any copy, such as INDEX.md, that cannot be read is named at the top of the page.
    problems = []
    rows = read_or_note(load_index, intake / "INDEX.md", problems)
    output = storage / "viewer.html"
    write_page(output, render(newest_first, problems))
    print(f"{len(filed)} source(s) and {len(failed)} copy(ies) in failed/ in {output}")
    for file in [file for copy in newest_first for file in copy["unreadable"]] + problems:
        print(f"Could not read {file['path']}: {file['reason']}")
    for difference in compare_index(rows, filed) if rows is not None else []:
        print(f"INDEX.md: {difference}")


def write_page(path, html):
    """Write the whole page or nothing, so a failed write cannot cut the earlier page short.

    Each build writes its own private file, so builds that overlap cannot replace or remove
    each other's, and gives it the earlier page's mode, so a page the owner made private stays so.
    """
    handle, name = tempfile.mkstemp(prefix=".viewer.html.", suffix=".partial", dir=path.parent)
    partial = Path(name)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(html)
        partial.chmod(page_mode(path))
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)


def page_mode(path):
    """The earlier page's mode, or the mode a plain write would give a new file."""
    try:
        return stat.S_IMODE(path.stat().st_mode)
    except FileNotFoundError:
        umask = os.umask(0)
        os.umask(umask)
        return 0o666 & ~umask


def check_storage(storage):
    if not (storage / "01-intake").is_dir():
        sys.exit(f"No 01-intake folder in {storage}. Check the storage folder path, or take in a source first.")
    for folder in (storage, *storage.parents):
        if (folder / "stages" / "01-intake" / "AGENTS.md").is_file():
            sys.exit(
                f"{storage} is inside a copy of the research-bots repository ({folder}). "
                "Content must stay outside it; use a storage folder elsewhere."
            )


def load_copies(parent):
    if not parent.is_dir():
        return []
    return [load_copy(folder) for folder in sorted(parent.iterdir()) if folder.is_dir()]


def load_copy(folder):
    """One stored copy. What cannot be read is None or left out, and named in "unreadable"."""
    unreadable = []
    record = read_or_note(read_if_stored, folder / "source.md", unreadable)
    text = record or ""
    title = re.search(r"^# (.+)$", text, re.MULTILINE)
    fields = dict(re.findall(r"^- (\w[\w ]*): (.*)$", text, re.MULTILINE))
    files = read_or_note(lambda path: stored_files(path, fields.get("File", "")), folder, unreadable) or []
    pages = [p for p in files if p.suffix.lower() in PAGE_SUFFIXES]
    texts = [p for p in files if p not in pages]
    if texts:
        pages.sort(key=lambda p: p.stem != texts[0].stem)
    return {
        "id": folder.name,
        "title": title.group(1).strip() if title else folder.name,
        "hasRecord": record != "",
        "recordRead": record is not None,
        "fields": fields,
        "check": load_check(read_or_note(read_if_stored, folder / "check.md", unreadable), fields),
        "text": read_or_note(load_file, texts[0], unreadable) if texts else None,
        "page": read_or_note(load_page, pages[0], unreadable) if pages else None,
        "files": [{"path": str(p), "size": p.stat().st_size} for p in files],
        "unreadable": unreadable,
    }


def read_or_note(load, path, unreadable):
    """What load(path) returns, or None with the path and the reason added to unreadable."""
    try:
        return load(path)
    except OSError as error:
        unreadable.append({"path": str(path), "reason": error.strerror or str(error)})
        return None


def link_copies(copies):
    """Link copies of one source both ways. Only the later copy's record names the other."""
    by_id = {copy["id"]: copy for copy in copies}
    for copy in copies:
        copy["copies"] = []
    for copy in copies:
        earlier = copy["fields"].get("Earlier copy", "").strip()
        if earlier:
            copy["copies"].insert(0, {"label": "Earlier copy", "id": earlier, "stored": earlier in by_id})
        if earlier in by_id:
            by_id[earlier]["copies"].append({"label": "Later copy", "id": copy["id"], "stored": True})


def stored_files(folder, file_line):
    """The content files, starting with the one the record names."""
    files = [p for p in folder.iterdir()
             if p.is_file() and not p.name.startswith(".") and p.name.lower() not in OWN_FILES]
    # macOS can spell an accented name differently on disk and in the record.
    named = unicodedata.normalize("NFC", file_line)
    return sorted(files, key=lambda p: (not named.startswith(unicodedata.normalize("NFC", p.name)), p.name))


def load_check(text, fields):
    """Read check.md's text, whose shape is in stages/01-intake/references/records.md."""
    result, _, missing = (text or "").partition("\n## Missing\n")
    first, *lines = result.splitlines() or [""]
    notes = [line[len("- Note: "):] for line in lines if line.startswith("- Note: ")]
    if text is None:
        state = "unknown"
    elif first == "pass":
        state = "passed with notes" if notes else "passed"
    elif first.startswith("fail"):
        state = "accepted" if fields.get("Accepted", "").strip() else "failed"
    else:
        state = "not checked"
    return {
        "state": state,
        "reasons": first[len("fail: "):].split("; ") if first.startswith("fail: ") else [],
        "notes": notes,
        "other": [line[2:] for line in lines if re.match(r"- (Kept|Not checked): ", line)],
        "missing": [line[2:] for line in missing.splitlines() if line.startswith("- ")],
    }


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


def load_file(path, prefix=""):
    previewable = path.suffix.lower() in TEXT_SUFFIXES
    return {"name": path.name, "path": str(path), "content": prefix + read(path) if previewable else None}


def load_page(path):
    return load_file(path, PAGE_PREFIX)


def read_if_stored(path):
    try:
        return read(path)
    except FileNotFoundError:
        return ""


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def render(sources, problems):
    # Escaping "<" keeps stored text from closing the script element that holds it.
    def data(value):
        return json.dumps(value).replace("<", "\\u003c")

    template = TEMPLATE.read_text(encoding="utf-8")
    return template.replace(DATA_SLOT, data(sources)).replace(PROBLEMS_SLOT, data(problems))


if __name__ == "__main__":
    main(sys.argv[1:])
