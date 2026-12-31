"""Build viewer.html in the storage folder: one page that shows every stage and how its items lead to each other.

Usage: python3 -I _tools/viewer/build_viewer.py <storage>

<storage> is the folder that holds 01-intake/ and a folder for each subject, not a subject
folder. Reads <storage>/01-intake/ (sources/ and failed/) and, in each subject folder, the files
that parsing, ranking and research store, as later_stages.py says. Writes only
<storage>/viewer.html, which can be deleted and rebuilt at any time. It reads intake's INDEX.md
only to check that it can be read; stages/01-intake/index/build_index.py keeps it.
It also prints a line for each file or folder it could not read, and for each link that leads
nowhere. The page names both too.
It refuses, and leaves an earlier page as it is, when sources are still kept inside a subject
folder, and when the storage folder is inside a copy of this repository, because the page holds
full copies of the sources and facts about the owner's projects.
"""
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
from pathlib import Path

# Python's -I leaves this script's own folder off the import path too.
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "records"), str(Path(__file__).resolve().parent)]
from later_stages import load_later_stages
from records import read_fields, read_if_stored, read_title

TEMPLATE = Path(__file__).with_name("template.html")
DATA_SLOT = "/*STORED*/null"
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
        sys.exit("Usage: build_viewer.py <storage>")
    # A title the terminal cannot show must not stop the build.
    sys.stdout.reconfigure(errors="backslashreplace")
    storage = Path(argv[0]).expanduser().resolve()
    check_storage(storage)
    stored = load_stored(storage / "01-intake")
    stored["later"] = later = load_later_stages(storage, stored["copies"])
    output = storage / "viewer.html"
    write_page(output, render(stored))
    filed = "sources not read" if stored["filed"] is None else f"{stored['filed']} source(s)"
    failed = "failed/ not read" if stored["failed"] is None else f"{stored['failed']} copy(ies) in failed/"
    print(f"{filed} and {failed}")
    for subject in later["subjects"]:
        counts = [count for stage in ("parsing", "ranking", "research") for count in subject[stage]]
        print(f"{subject['name']}: {', '.join(counts) or 'nothing yet'}")
    print(f"Built {output}")
    for file in [file for copy in stored["copies"] for file in copy["unreadable"]] + stored["problems"] + later["problems"]:
        print(f"Could not read {file['path']}: {file['reason']}")
    for lost in later["broken"]:
        print(f"Leads nowhere, in {lost['path']}: {lost['target']}")


def write_page(path, html):
    """Write the whole page or nothing, so a failed write cannot cut the earlier page short.

    Each build writes its own private file, so builds that overlap cannot replace or remove
    each other's, and gives it the earlier page's mode, so permissions the owner chose are kept.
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
    """The earlier page's mode, or readable only by the owner for a new page.

    The page copies every source, including any whose folder the owner made private.
    """
    try:
        return stat.S_IMODE(path.stat().st_mode)
    except FileNotFoundError:
        return 0o600


def check_storage(storage):
    """Stop the script when storage is not a storage folder with its sources in one 01-intake/."""
    try:
        entries = sorted(storage.iterdir())
        is_folder(storage)  # raises when it can be listed but not entered
        is_subject = exists(storage / "subject.md") or exists(storage / "02-parsing")
    except OSError as error:
        sys.exit(f"Could not look into {storage}: {error.strerror or error}")
    for folder in (storage, *storage.parents):
        # Copies made before ADR 0022 name the contract AGENTS.md.
        intake = folder / "stages" / "01-intake"
        if (intake / "CONTEXT.md").is_file() or (intake / "AGENTS.md").is_file():
            sys.exit(
                f"{storage} is inside a copy of the research-bots repository ({folder}). "
                "Content must stay outside it; use a storage folder elsewhere."
            )
    if is_subject:
        sys.exit(
            f"{storage} holds a subject.md or 02-parsing/, so it is taken for a subject folder. Give the storage "
            "folder, which holds 01-intake/ and a folder for each subject. If this is the storage folder, move "
            "those into their subject's folder."
        )
    # isdir() answers False for a folder that cannot be looked into: a private folder must not stop the build.
    old = [entry for entry in entries if not entry.name.startswith(".") and os.path.isdir(entry / "01-intake")]
    if old:
        sys.exit(
            f"{old[0]} holds its own 01-intake/, but stored sources belong in {storage / '01-intake'}. Nothing was "
            "built. CHANGELOG.md in the research-bots repository gives the move to make."
        )
    if not os.path.isdir(storage / "01-intake"):
        sys.exit(
            f"No 01-intake folder in {storage}. Check the storage folder path, or take in a source first."
        )


def exists(path):
    """Whether something is at path. Unlike Path.exists(), raises on every Python when it cannot look."""
    try:
        os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return False
    return True


def is_folder(path):
    """Whether path is a folder. Raises when what is in it cannot be looked at."""
    # Looking up "." needs permission to enter the folder, so it fails here, once,
    # rather than for each thing inside.
    return exists(os.path.join(path, "."))


def load_stored(intake):
    """What the page shows. A count is None when those copies could not be read.

    "problems" names what could not be read outside any one copy, such as INDEX.md.
    """
    problems = []
    filed = failed = None
    if read_or_note(is_folder, intake, problems) is not None:
        filed = load_copies(intake / "sources", problems)
        failed = load_copies(intake / "failed", problems)
        read_or_note(read_if_stored, intake / "INDEX.md", problems)
    for ready, group in ((True, filed or []), (False, failed or [])):
        for copy in group:
            copy["ready"] = ready
    copies = (filed or []) + (failed or [])
    link_copies(copies)
    return {
        "filed": None if filed is None else len(filed),
        "failed": None if failed is None else len(failed),
        "copies": sorted(copies, key=lambda copy: copy["fields"].get("Taken in", ""), reverse=True),
        "problems": problems,
    }


def load_copies(parent, problems):
    """Each copy in parent, or None when none could be read. What could not be looked at is added to problems."""
    entries = read_or_note(list_if_stored, parent, problems)
    if entries is None:
        return None
    copies, unseen = [], False
    for entry in entries:
        # stat() rather than is_dir(): Python 3.9 raises from is_dir() when it cannot look,
        # stopping the build, and newer Pythons answer False, leaving the copy off the page.
        mode = read_or_note(lambda path: path.stat().st_mode, entry, problems)
        if mode is None:
            unseen = True
        elif stat.S_ISDIR(mode):
            copies.append(load_copy(entry))
    return None if unseen and not copies else copies


def load_copy(folder):
    """One stored copy. What cannot be read is None or left out, and named in "unreadable"."""
    unreadable = []
    record = read_or_note(read_if_stored, folder / "source.md", unreadable)
    text = record or ""
    fields = read_fields(text)
    files = read_or_note(lambda path: stored_files(path, fields.get("File", "")), folder, unreadable) or []
    pages = [p for p in files if p.suffix.lower() in PAGE_SUFFIXES]
    texts = [p for p in files if p not in pages]
    if texts:
        pages.sort(key=lambda p: p.stem != texts[0].stem)
    return {
        "id": folder.name,
        "title": read_title(text) or folder.name,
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


def list_if_stored(folder):
    try:
        return sorted(folder.iterdir())
    except (FileNotFoundError, NotADirectoryError):
        return []


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def render(stored):
    # Escaping "<" keeps stored text from closing the script element that holds it.
    data = json.dumps(stored).replace("<", "\\u003c")
    return TEMPLATE.read_text(encoding="utf-8").replace(DATA_SLOT, data)


if __name__ == "__main__":
    main(sys.argv[1:])
