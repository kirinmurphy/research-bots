"""Build viewer.html in a subject folder: one page for reviewing the sources stored there.

Usage: python3 -I _tools/viewer/build_viewer.py <subject folder>

Reads <subject folder>/01-intake/ (sources/ and failed/) and writes only
<subject folder>/viewer.html, which can be deleted and rebuilt at any time. It reads
INDEX.md only to check that it can be read; stages/01-intake/check/check_index.py compares
it with sources/. It also prints a line for each file it could not read, which the page
names too. The page holds full copies of the sources, so the script refuses a subject
folder inside a copy of this repository.
"""
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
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
        sys.exit("Usage: build_viewer.py <subject folder>")
    # A title the terminal cannot show must not stop the build.
    sys.stdout.reconfigure(errors="backslashreplace")
    storage = Path(argv[0]).expanduser().resolve()
    check_storage(storage)
    intake = storage / "01-intake"
    # A file outside any copy, such as INDEX.md, that cannot be read is named at the top of the page.
    problems = []
    filed, failed = load_copies(intake / "sources", problems), load_copies(intake / "failed", problems)
    link_copies(filed + failed)
    newest_first = sorted(filed + failed, key=lambda s: s["fields"].get("Taken in", ""), reverse=True)
    read_or_note(read_if_stored, intake / "INDEX.md", problems)
    output = storage / "viewer.html"
    write_page(output, render(newest_first, problems))
    print(f"{len(filed)} source(s) and {len(failed)} copy(ies) in failed/ in {output}")
    for file in [file for copy in newest_first for file in copy["unreadable"]] + problems:
        print(f"Could not read {file['path']}: {file['reason']}")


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
        sys.exit(f"No 01-intake folder in {storage}. Check the subject folder path, or take in a source first.")
    for folder in (storage, *storage.parents):
        if (folder / "stages" / "01-intake" / "AGENTS.md").is_file():
            sys.exit(
                f"{storage} is inside a copy of the research-bots repository ({folder}). "
                "Content must stay outside it; use a subject folder elsewhere."
            )


def load_copies(parent, problems):
    """Each copy in parent. An entry that cannot be looked at is added to problems."""
    if not parent.is_dir():
        return []
    copies = []
    for entry in sorted(parent.iterdir()):
        # stat() rather than is_dir(): Python 3.9 raises from is_dir() when it cannot look,
        # stopping the build, and newer Pythons answer False, leaving the copy off the page.
        mode = read_or_note(lambda path: path.stat().st_mode, entry, problems)
        if mode is not None and stat.S_ISDIR(mode):
            copies.append(load_copy(entry))
    return copies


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
