#!/usr/bin/env python3
"""Build viewer.html in a storage folder: one page for reviewing every stored source.

Usage: python3 -I stages/01-intake/viewer/build_viewer.py <storage folder>

Reads <storage>/01-intake/sources/ and writes only <storage>/viewer.html, which can
be deleted and rebuilt at any time. The page holds full copies of the sources, so the
script refuses a storage folder inside a copy of this repository.
"""
import json
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")
DATA_SLOT = "/*SOURCES*/[]"
TEXT_SUFFIXES = {".md", ".txt", ".html", ".htm"}
PAGE_SUFFIXES = {".html", ".htm"}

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
    storage = Path(argv[0]).expanduser().resolve()
    check_storage(storage)
    sources = load_sources(storage / "01-intake" / "sources")
    output = storage / "viewer.html"
    output.write_text(render(sources), encoding="utf-8")
    print(f"{len(sources)} source(s) in {output}")


def check_storage(storage):
    if not (storage / "01-intake").is_dir():
        sys.exit(f"No 01-intake folder in {storage}. Check the storage folder path, or take in a source first.")
    for folder in (storage, *storage.parents):
        if (folder / "stages" / "01-intake" / "AGENTS.md").is_file():
            sys.exit(
                f"{storage} is inside a copy of the research-bots repository ({folder}). "
                "Content must stay outside it; use a storage folder elsewhere."
            )


def load_sources(sources_dir):
    folders = [p for p in sources_dir.glob("*") if p.is_dir()]
    sources = [load_source(folder) for folder in sorted(folders)]
    return sorted(sources, key=lambda s: s["fields"].get("Taken in", ""), reverse=True)


def load_source(folder):
    record = folder / "source.md"
    text = read(record) if record.is_file() else ""
    title = re.search(r"^# (.+)$", text, re.M)
    return {
        "id": folder.name,
        "title": title.group(1) if title else folder.name,
        "hasRecord": bool(text),
        "fields": dict(re.findall(r"^- (\w[\w ]*): (.*)$", text, re.M)),
        "versions": load_versions(folder),
    }


def load_versions(folder):
    """Pair each stored text with the page it came from: page.md with page.html."""
    versions = {}
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.name == "source.md" or path.name.startswith("."):
            continue
        is_page = path.suffix.lower() in PAGE_SUFFIXES
        version = versions.setdefault(path.stem, {"name": path.stem, "text": None, "page": None})
        version["page" if is_page else "text"] = load_file(path, PAGE_PREFIX if is_page else "")
    return list(versions.values())


def load_file(path, prefix):
    previewable = path.suffix.lower() in TEXT_SUFFIXES
    return {
        "name": path.name,
        "path": str(path),
        "size": path.stat().st_size,
        "content": prefix + read(path) if previewable else None,
    }


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def render(sources):
    # Escaping "<" keeps stored text from closing the script element that holds it.
    data = json.dumps(sources).replace("<", "\\u003c")
    return TEMPLATE.read_text(encoding="utf-8").replace(DATA_SLOT, data)


if __name__ == "__main__":
    main(sys.argv[1:])
