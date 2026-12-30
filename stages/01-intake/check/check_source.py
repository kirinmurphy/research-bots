"""Check one stored source: did intake finish properly?

Usage: python3 -I stages/01-intake/check/check_source.py <storage>/01-intake/failed/<id>

Reads the folder it is given, writes only check.md in it, and never goes online.
Exit codes: 0 pass, with or without notes; 1 fail, and check.md says why; 2 the check
could not run, nothing was written, and the message says what to correct.
stages/01-intake/references/records.md describes check.md.
"""
import codecs
import filecmp
import re
import sys
import unicodedata
from collections import namedtuple
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools" / "records"))
from records import read_fields, say, write_whole

MIN_WORDS = 50
MIN_KEPT_PERCENT = 75
# Code and data tables have their own limit, because a page can lose all of either and
# still keep most of its words.
MIN_KEPT_PERCENT_OF_KIND = 50
MIN_WORDS_OF_KIND = 50
# A longer page that has one of these phrases is more likely an article that mentions it.
MAX_WORDS_OF_ERROR_PAGE = 300
ERROR_PAGE_PHRASES = (
    "sign in", "log in", "not found", "access denied", "are you a robot", "enable JavaScript",
)
MIN_WORDS_OF_BLOCK = 6
RUN_LENGTH = 4
MAX_MISSING_LISTED = 20
EXCERPT_WORDS = 12
EXCERPT_CHARACTERS = 120

WEB_PAGE, VIDEO, DOCUMENT, PASTED = "web page", "YouTube video", "document file", "pasted text"
KINDS = (VIDEO, WEB_PAGE, DOCUMENT, PASTED)
OWN_FILES = {"source.md", "check.md"}
PUBLISHED = re.compile(r"([0-9]{4})(?:-([0-9]{2})(?:-([0-9]{2}))?)?(?: \(updated\))?")
NOT_CHECKED = {
    VIDEO: "whether the transcript covers the whole video",
    PASTED: "whether the text matches the original",
}

CODE, TABLE, CAPTION, TEXT = "code", "table", "caption", "text"
KIND_NAMES = {
    CODE: ("code block", "code blocks"),
    TABLE: ("data table", "data tables"),
    CAPTION: ("caption", "captions"),
    TEXT: ("text block", "text blocks"),
}
SKIPPED_TAGS = {"script", "style", "noscript", "template", "nav", "header", "footer", "form", "button"}
BLOCK_KINDS = {
    "pre": CODE, "table": TABLE, "figcaption": CAPTION,
    **dict.fromkeys(
        ("p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "dt", "dd", "blockquote",
         "div", "section", "article", "main", "figure", "body"), TEXT),
}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# Tags that separate words even when the page has no space between them.
SEPARATING_TAGS = {"br", "hr", "tr", "td", "th", *BLOCK_KINDS}

# Tags that trafilatura keeps, escapes, bold, code and struck text. They are ignored in the page
# too, so a word written with one still matches.
MARKS_INSIDE_WORDS = r"</?(?:sup|sub|u)>|[\\*`~]"

# What an open tag means for the text inside it: its block, whether it is left out, whether it is a
# link, and how deep the innermost tag in BLOCK_KINDS is (-1 for none).
OpenTag = namedtuple("OpenTag", "tag block skipped in_link block_depth")
Result = namedtuple("Result", "file reasons notes kept missing", defaults=(None, (), (), None, ()))


class CannotCheck(Exception):
    """The folder or its record needs correcting before the check can run."""


def main(argv):
    if len(argv) != 1:
        say("Usage: check_source.py <folder of one stored source>", sys.stderr)
        return 2
    try:
        folder = Path(argv[0]).expanduser()
        record = read_record(folder)
        result = check(folder, record)
        write_whole(folder / "check.md", render(result, record["Kind"]))
    except CannotCheck as problem:
        say(f"The check did not run: {problem}", sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - Python would exit 1, which means "this source failed" to the caller
        say(f"The check did not run: {type(error).__name__}: {error}", sys.stderr)
        return 2
    say(f"{verdict(result)}\nWritten to {folder / 'check.md'}", sys.stdout)
    return 1 if result.reasons else 0


def read_record(folder):
    if not folder.is_dir():
        raise CannotCheck(f"there is no folder {folder}")
    path = folder / "source.md"
    if not path.is_file():
        raise CannotCheck(f"{folder} has no source.md; write the record first")
    text = path.read_text(encoding="utf-8", errors="replace")
    record = read_fields(text)
    if record.get("Kind") not in KINDS:
        raise CannotCheck(f"the Kind line in {path} must be one of: {', '.join(KINDS)}")
    if not is_published(record.get("Published", "")):
        raise CannotCheck(
            f'the Published line in {path} must be YYYY-MM-DD, YYYY-MM or YYYY, with " (updated)" after it '
            'when the source gives only a last-changed date, or "unknown"')
    if not record.get("Publisher"):
        raise CannotCheck(f'the Publisher line in {path} must name who put the source out, or say "unknown"')
    return record


def is_published(value):
    if value == "unknown":
        return True
    parts = PUBLISHED.fullmatch(value)
    if not parts:
        return False
    try:
        date(*(int(part or 1) for part in parts.groups()))
    except ValueError:  # Such as month 13.
        return False
    return True


def check(folder, record):
    kind = record["Kind"]
    stored = sorted(
        p for p in folder.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.name.lower() not in OWN_FILES
    )
    if kind == WEB_PAGE:
        texts = [p for p in stored if p.suffix.lower() == ".md"]
        pages = [p for p in stored if p.suffix.lower() == ".html"]
        reasons = [*content_problem(texts, "extracted text (.md)"), *content_problem(pages, "saved page (.html)")]
    else:
        texts, pages = stored, []
        reasons = content_problem(texts, "content file")
    if reasons:
        return Result(reasons=reasons)

    file = named_file(record, texts, folder)
    page = next((p for p in pages if p.stem == file.stem), pages[0]) if pages else None
    empty = [f"{p.name} is empty" for p in (file, page) if p and is_empty(p)]
    if empty:
        return Result(file.name, empty)
    if kind == WEB_PAGE:
        return check_web_page(file, page)
    if kind == DOCUMENT:
        return check_document(file, record.get("Source", ""))
    if kind == VIDEO:
        count = len(words(read(file)))
        notes = [f"the transcript has only {plural(count, 'word', 'words')}"] if count < MIN_WORDS else []
        return Result(file.name, notes=notes)
    return Result(file.name)


def content_problem(files, description):
    if not files:
        return [f"there is no {description}"]
    if all(map(is_empty, files)):
        return [f"{files[0].name} is empty"]
    return []


def is_empty(path):
    return not path.read_bytes().strip()


def named_file(record, files, folder):
    name = record.get("File", "")
    if record["Kind"] == WEB_PAGE:
        name = name.split(" (backup:")[0].strip()
    for path in files:
        # macOS can spell an accented name differently on disk and in the record.
        if unicodedata.normalize("NFC", path.name) == unicodedata.normalize("NFC", name):
            return path
    found = ", ".join(p.name for p in files)
    raise CannotCheck(f'the File line in {folder / "source.md"} says "{name}", but the folder holds: {found}')


def check_document(file, source):
    original = Path(source).expanduser()
    if not original.is_absolute():
        raise CannotCheck(f'the Source line in source.md must hold the document\'s full path, not "{source}"')
    if not original.is_file():
        return Result(file.name, notes=[f"the original is no longer at {source}, so the copy was not compared"])
    if not filecmp.cmp(file, original, shallow=False):
        return Result(file.name, [f"the copy differs from {original}"])
    return Result(file.name)


def check_web_page(file, page):
    text_words = words(read(file))
    parser = parse_page(page)
    blocks = [b for b in parser.blocks if b.is_counted()]
    runs = set(word_runs(text_words))
    missing = [b for b in blocks if b.is_missing_from(runs)]

    reasons = []
    if len(text_words) < MIN_WORDS:
        reasons.append(f"{file.name} has only {plural(len(text_words), 'word', 'words')}")
    if len(text_words) < MAX_WORDS_OF_ERROR_PAGE:
        for phrase in ERROR_PAGE_PHRASES:
            if has_phrase(text_words, phrase) or has_phrase(words(parser.title), phrase):
                reasons.append(f'a short page that says "{phrase}"')
    if not blocks:
        return Result(file.name, reasons, ["the saved page has no blocks to compare, so lost text would not show"])

    kept, total = count_kept(blocks, missing)
    if is_below(kept, total, MIN_KEPT_PERCENT):
        reasons.append(f"only {percent(kept, total)}% of the page's words were kept")
    for kind in (CODE, TABLE):
        kept_of_kind, total_of_kind = count_kept([b for b in blocks if b.kind == kind], missing)
        if total_of_kind >= MIN_WORDS_OF_KIND and is_below(kept_of_kind, total_of_kind, MIN_KEPT_PERCENT_OF_KIND):
            reasons.append(
                f"only {percent(kept_of_kind, total_of_kind)}% of the words in {KIND_NAMES[kind][1]} were kept")

    notes = []
    for kind, (one, many) in KIND_NAMES.items():
        lost = sum(b.kind == kind for b in missing)
        if lost:
            count = plural(sum(b.kind == kind for b in blocks), one, many)
            notes.append(f"{lost} of {count} {'is' if lost == 1 else 'are'} missing")
    return Result(file.name, reasons, notes, (kept, total), missing)


def count_kept(blocks, missing):
    lost = set(missing)
    kept = sum(len(b.words) for b in blocks if b not in lost)
    return kept, sum(len(b.words) for b in blocks)


def is_below(kept, total, limit):
    return kept * 100 < limit * total


def percent(kept, total):
    """Rounded down, so a page that fails just under a limit does not read as reaching it."""
    return kept * 100 // total


def words(text):
    """Lowercase words, without the marks that trafilatura adds, escapes or drops inside one."""
    plain = re.sub(MARKS_INSIDE_WORDS, "", unicodedata.normalize("NFC", text).lower())
    return re.findall(r"\w+", "".join(c for c in plain if not is_invisible(c)))


def is_invisible(character):
    """Soft hyphens, direction marks and control characters, which trafilatura drops."""
    return unicodedata.category(character) in ("Cf", "Cc") and not character.isspace()


def word_runs(word_list):
    return [tuple(word_list[i:i + RUN_LENGTH]) for i in range(len(word_list) - RUN_LENGTH + 1)]


def has_phrase(word_list, phrase):
    # Whole words, so "design in" does not count as "sign in".
    return f" {phrase.lower()} " in f" {' '.join(word_list)} "


def plural(count, one, many):
    return f"{count:,} {one if count == 1 else many}"


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


class Block:
    """One paragraph, heading, list item, caption, code block or table of a saved page."""

    def __init__(self, kind):
        self.kind = kind
        self.parts = []
        self.link_parts = []
        self.has_header_cell = False

    def finish(self):
        self.text = " ".join("".join(self.parts).split())
        self.words = words(self.text)

    def is_counted(self):
        if len(self.words) < MIN_WORDS_OF_BLOCK:
            return False
        # Menus, notices and layouts are often built as tables; they are not content.
        links = len(words("".join(self.link_parts)))
        return self.kind != TABLE or (self.has_header_cell and links * 2 < len(self.words))

    def is_missing_from(self, runs):
        own = word_runs(self.words)
        return sum(run in runs for run in own) * 2 < len(own)

    def excerpt(self):
        short = " ".join(self.text.split(" ")[:EXCERPT_WORDS])[:EXCERPT_CHARACTERS]
        return short if short == self.text else short + "…"


class PageParser(HTMLParser):
    """Splits a saved page into blocks. Text belongs to the innermost block around it."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.title = ""
        self.open = []  # OpenTag, outermost first
        self.depths = {}  # Where each tag is in self.open, so an end tag finds its start without a search

    def handle_starttag(self, tag, attrs):
        _, block, skipped, in_link, block_depth = self.open[-1] if self.open else OpenTag(None, None, False, False, -1)
        if block and tag in SEPARATING_TAGS:
            block.parts.append(" ")
        if block and (tag == "a" or in_link and tag in SEPARATING_TAGS):
            block.link_parts.append(" ")
        if tag in VOID_TAGS:
            return
        skipped = skipped or tag in SKIPPED_TAGS
        # A code block or table is one block, whatever is inside it.
        if tag in BLOCK_KINDS and not skipped and not (block and block.kind in (CODE, TABLE)):
            block = Block(BLOCK_KINDS[tag])
            self.blocks.append(block)
        if block and tag == "th" and not skipped:
            block.has_header_cell = True
        depth = len(self.open)
        if tag in BLOCK_KINDS:
            block_depth = depth
        self.depths.setdefault(tag, []).append(depth)
        self.open.append(OpenTag(tag, block, skipped, in_link or tag == "a", block_depth))

    def handle_endtag(self, tag):
        # Pages leave tags unclosed, so closing one closes everything opened inside it. A
        # stray inline end tag must not close the block around it.
        if not self.depths.get(tag):
            return
        depth = self.depths[tag][-1]
        if tag not in BLOCK_KINDS and tag not in SKIPPED_TAGS and depth < self.open[-1].block_depth:
            return
        for closed in self.open[depth:]:
            self.depths[closed.tag].pop()
        del self.open[depth:]

    def handle_data(self, data):
        if not self.open:
            return
        tag, block, skipped, in_link, _ = self.open[-1]
        if tag == "title" and not block and not skipped:
            self.title += data
        elif block and not skipped:
            block.parts.append(data)
            if in_link:
                block.link_parts.append(data)


def parse_page(path):
    parser = PageParser()
    # Browsers read "<![...>" as a comment; Python's parser stops with an error on some.
    parser.feed(read_page(path).replace("<![", "<! ["))
    parser.close()
    for block in parser.blocks:
        block.finish()
    return parser


def read_page(path):
    """Older pages name another encoding in a meta tag; reading one as UTF-8 would garble its words."""
    data = path.read_bytes()
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        declared = re.search(rb"<meta[^>]*charset=[\"']?([\w-]+)", data[:4096], re.IGNORECASE)
        try:
            encoding = codecs.lookup(declared.group(1).decode("ascii")).name if declared else "utf-8"
            # Browsers read these two as Windows-1252, where older pages keep their curly quotes.
            if encoding in ("iso8859-1", "ascii"):
                encoding = "cp1252"
            return data.decode(encoding, errors="replace")
        except LookupError:
            return data.decode("utf-8", errors="replace")


def verdict(result):
    return f"fail: {'; '.join(result.reasons)}" if result.reasons else "pass"


def render(result, kind):
    lines = [f"- File: {result.file}"] if result.file else []
    if result.kept:
        kept, total = result.kept
        lines.append(f"- Kept: {percent(kept, total)}% of words ({kept:,} of {total:,})")
    lines += [f"- Note: {note}" for note in result.notes]
    if kind in NOT_CHECKED:
        lines.append(f"- Not checked: {NOT_CHECKED[kind]}")
    sections = [verdict(result)]
    if lines:
        sections.append("\n".join(lines))
    if result.missing:
        listed = [f'- {b.kind}: "{b.excerpt()}"' for b in result.missing[:MAX_MISSING_LISTED]]
        if len(result.missing) > MAX_MISSING_LISTED:
            listed.append(f"- and {len(result.missing) - MAX_MISSING_LISTED:,} more")
        sections += ["## Missing", "\n".join(listed)]
    return "\n\n".join(sections) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
