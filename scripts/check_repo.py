"""Check the repository's own rules: stage structure, decision records, and what a change needs.

Usage: python3 scripts/check_repo.py   (from anywhere in the repository; run `git fetch origin` first)

Reads files and Git only: it never writes a file or goes online. The rules about the change
compare committed work since the branch left origin/main. Exit codes: 0 pass, with or without
warnings; 1 a rule failed, and each failure names the file and what to change; 2 the check
could not run, and the message says what to correct. docs/development.md describes the rules.
"""
import os
import re
import subprocess
import sys
from collections import namedtuple
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

BASE_REF = "origin/main"
ROOT_MAP = "AGENTS.md"
STAGE_CONTRACT = "CONTEXT.md"
# The folder in stages/ for rules that several stages follow. It is not a stage.
SHARED_RULES = "_shared"
CHANGELOG = "CHANGELOG.md"
ADR_DIR = "docs/adr"
ADR_INDEX = "docs/adr/README.md"
ADR_TEMPLATE = "docs/adr/template.md"
# 0001-0005 live in an earlier repository, as the index explains.
FIRST_ADR = 6
ROOT_MAP_MAX_LINES = 60
STAGE_CONTRACT_MAX_WORDS = 2000
CONTRACT_SECTIONS = ("## Inputs", "## Process", "## Outputs", "## Check")
# A change here is a change a user of the workflow could notice.
PRODUCT_FOLDERS = ("stages/", "setup/", "_tools/")
# Adding, deleting or renaming a file here may be an architectural decision.
STRUCTURE_FOLDERS = PRODUCT_FOLDERS + ("scripts/",)
CHANGELOG_EXEMPTION = "Changelog: none needed, because"
ADR_EXEMPTION = "ADR: none needed, because"

STAGE_NAME = re.compile(r"^(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
# Archived records keep their numbers, so they count too.
ADR_FILE = re.compile(r"^docs/adr/(?:archive/)?(\d{4})-[^/]+\.md$")
ADR_LINK = re.compile(r"\[(\d{4})\]\([^)\s]+\)")
ADR_LINK_TARGET = re.compile(r"\[(\d{4})\]\(([^)\s]+)\)")
LINK = r"\[\d{4}\]\([^)\s]+\)"
STATUS = re.compile(
    # Several amendments read "[a](...), [b](...) and [c](...)" or are all separated by commas.
    rf"^(?:Proposed|Accepted|Deprecated|Superseded by {LINK})(?:; amended by {LINK}(?:(?:, | and ){LINK})*)?$"
)
# Up to three spaces, not tabs, as in CommonMark and new-adr.sh.
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# Only spaces may follow a closing fence; "```example" inside a block is still code.
CLOSING_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")
CODE_SPAN = re.compile(r"(`+)(.+?)\1")
# A destination may hold balanced parentheses, as in plan(old).md.
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*(<[^>]*>|(?:[^()\s]|\([^()\s]*\))+)(?:\s+[\"'(][^)]*)?\)")
# A label starting "^" is a footnote, whose text is not a link.
REFERENCE_LINK = re.compile(r"^\s{0,3}\[(?!\^)[^\]]+\]:\s*(<[^>]*>|\S+)")
# How the procedures point to a section: `file.md` (Heading, Heading), or "Heading" and "Heading" in `file.md`.
SECTIONS_AFTER_PATH = re.compile(r"`([^`\s]+\.md)`,? \(([^)]+)\)")
SECTIONS_BEFORE_PATH = re.compile(r"((?:\"[^\"]+\"(?:, | and | or )?)+)[^\".`]{0,40} in `([^`\s]+\.md)`")
QUOTED = re.compile(r"\"([^\"]+)\"")
SCRIPT_IN_COMMAND = re.compile(r"\bpython3 (?:-I )?((?:stages|_tools|scripts)/[^\s`<]+\.py)\b")
URL_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
UNESCAPED_BAR = re.compile(r"(?<!\\)\|")

Report = namedtuple("Report", "failures warnings accepted")
Adr = namedtuple("Adr", "number path title status date supersedes amends lines")


class CannotRun(Exception):
    """The check could not run; the message says what to correct."""


def main():
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        report = check(root)
    except CannotRun as error:
        print(f"check_repo: {error}", file=sys.stderr)
        return 2
    print_report(report)
    return 1 if report.failures else 0


def check(root):
    report = Report([], [], [])
    files = repository_files(root)
    check_stages(root, files, report)
    check_links(root, files, report)
    check_paths(root, files, report)
    check_adrs(root, files, report)
    check_change(root, report)
    return report


# Reading the repository


def git(root, *args):
    try:
        result = subprocess.run(  # noqa: S603 - the arguments are fixed by this script, never taken from input
            ["git", *args],  # noqa: S607 - git is found on PATH like any developer tool
            cwd=root, capture_output=True, text=True, encoding="utf-8", check=False,
        )
    except FileNotFoundError:
        raise CannotRun("git was not found on PATH.") from None
    if result.returncode != 0:
        raise CannotRun(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def repository_files(root):
    """Tracked and new files, so ignored folders and other worktrees are never read."""
    listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    # A nested repository is listed as a folder ending in "/"; a deleted file is not yet gone from Git.
    return sorted({name for name in listed if name and not name.endswith("/") and (root / name).is_file()})


def read(root, name):
    return (root / name).read_text(encoding="utf-8")


def folders_of(files):
    # "." is the repository root, which a link such as ../ from docs/ points to.
    folders = {"."}
    for name in files:
        parent = PurePosixPath(name).parent
        while str(parent) != ".":
            folders.add(str(parent))
            parent = parent.parent
    return folders


def outside_code(text):
    """Lines of Markdown with fenced code blocks blanked, keeping line numbers."""
    lines, fence = [], None
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence:
            closing = CLOSING_FENCE.match(line)
            if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
                fence = None
            lines.append("")
        elif match:
            fence = match.group(1)
            lines.append("")
        else:
            lines.append(line)
    return lines


def headings(text):
    return [line.rstrip() for line in outside_code(text) if line.startswith("#")]


# Structure rules


def check_stages(root, files, report):
    stage_names = sorted({name.split("/")[1] for name in files if name.startswith("stages/") and name.count("/") >= 2} - {SHARED_RULES})
    map_text = read(root, ROOT_MAP) if ROOT_MAP in files else ""
    map_rows = [line for line in outside_code(map_text) if line.lstrip().startswith("|")]
    numbers = {}
    for stage in stage_names:
        folder = f"stages/{stage}/"
        match = STAGE_NAME.match(stage)
        if not match:
            report.failures.append(f"{folder}: a stage folder is named NN-name, such as 02-parsing. Rename it.")
        else:
            numbers.setdefault(match.group(1), []).append(stage)
        contract = f"{folder}{STAGE_CONTRACT}"
        if contract not in files:
            report.failures.append(f"{contract}: missing. Every stage has a contract with {', '.join(CONTRACT_SECTIONS)}.")
        else:
            check_contract(root, contract, report)
        if not any(folder in row for row in map_rows):
            report.failures.append(f"{ROOT_MAP}: no row in the Actions table names `{folder}`. Add the stage's row.")
    for number, stages in sorted(numbers.items()):
        if len(stages) > 1:
            report.failures.append(f"stages/: {' and '.join(stages)} share the number {number}. Renumber one of them.")
    if ROOT_MAP in files:
        count = len(map_text.splitlines())
        if count > ROOT_MAP_MAX_LINES:
            report.warnings.append((ROOT_MAP, f"{count} lines, over {ROOT_MAP_MAX_LINES}. Move detail into the stage's folder."))


def check_contract(root, contract, report):
    text = read(root, contract)
    found = [line for line in headings(text) if line in CONTRACT_SECTIONS]
    missing = [section for section in CONTRACT_SECTIONS if section not in found]
    if missing:
        report.failures.append(f"{contract}: missing {', '.join(missing)}. A stage contract has {', '.join(CONTRACT_SECTIONS)}.")
    elif found != list(CONTRACT_SECTIONS):
        report.failures.append(f"{contract}: put {', '.join(CONTRACT_SECTIONS)} once each, in that order.")
    words = len(text.split())
    if words > STAGE_CONTRACT_MAX_WORDS:
        report.warnings.append((contract, f"{words} words, over {STAGE_CONTRACT_MAX_WORDS}. Move stable rules into the stage's references/."))


def check_links(root, files, report):
    existing = set(files) | folders_of(files)
    for name in files:
        if not name.endswith(".md"):
            continue
        for number, line in enumerate(outside_code(read(root, name)), start=1):
            line = CODE_SPAN.sub("", line)
            targets = [match.group(1) for match in INLINE_LINK.finditer(line)]
            targets += [match.group(1) for match in REFERENCE_LINK.finditer(line)]
            for target in targets:
                resolved = resolve_link(name, target)
                if resolved is not None and resolved not in existing:
                    report.failures.append(f"{name}:{number}: the link to {target} goes nowhere. Fix the path or remove the link.")


def resolve_link(source, target):
    """The repository path a relative link points to, or None when there is nothing to check."""
    target = target.strip("<>")
    if not target or target.startswith("#") or URL_SCHEME.match(target):
        return None
    path = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
    if not path:
        return None
    if path.startswith("/"):
        joined = PurePosixPath(path.lstrip("/"))
    else:
        joined = PurePosixPath(source).parent / path
    parts = []
    for part in joined.parts:
        if part == "..":
            if not parts:
                return "../"  # outside the repository, which never exists here
            parts.pop()
        elif part != ".":
            parts.append(part)
    return "/".join(parts) or "."


def check_paths(root, files, report):
    """Paths, scripts and section names that a procedure points to must exist, or an agent following it is lost."""
    existing = set(files) | folders_of(files)
    # Folders on main count too, so a path into a folder this change removed is still checked.
    top_folders = {name.split("/")[0] for name in files if "/" in name} | base_top_folders(root)
    for name in files:
        if name not in (ROOT_MAP, "setup/AGENTS.md") and not (name.startswith("stages/") and name.endswith(".md")):
            continue
        text = read(root, name)
        for number, line in enumerate(outside_code(text), start=1):
            where = f"{name}:{number}"
            for match in CODE_SPAN.finditer(line):
                path = from_root(name, match.group(2).strip())
                if " " in path or "<" in path or path.split("/")[0] not in top_folders or "/" not in path:
                    continue
                if path.rstrip("/") not in existing:
                    report.failures.append(f"{where}: `{path}` does not exist. Fix the path, or write it as a <placeholder>.")
            check_section_names(root, name, line, where, files, report)
        # Commands sit in code blocks and hold spaces, so their scripts are looked for on their own.
        for number, line in enumerate(text.splitlines(), start=1):
            for match in SCRIPT_IN_COMMAND.finditer(line):
                if match.group(1) not in existing:
                    report.failures.append(f"{name}:{number}: the command runs {match.group(1)}, which does not exist. Fix the path.")


def from_root(name, path):
    """`references/x.md` in a stage's file is short for the path in that stage's folder."""
    if path.startswith("references/") and name.startswith("stages/"):
        return "/".join(name.split("/")[:2] + [path])
    return path


def check_section_names(root, name, line, where, files, report):
    """The headings named in `file.md` (Heading, Heading) and in "Heading" in `file.md`."""
    named = [(match.group(1), match.group(2).split(", ")) for match in SECTIONS_AFTER_PATH.finditer(line)]
    named += [(match.group(2), QUOTED.findall(match.group(1))) for match in SECTIONS_BEFORE_PATH.finditer(line)]
    for path, sections in named:
        target = from_root(name, path)
        if target not in files:
            continue
        titles = {heading.lstrip("#").strip().replace("`", "") for heading in headings(read(root, target))}
        for section in sections:
            if section not in titles:
                report.failures.append(f"{where}: {target} has no heading \"{section}\". Fix the name, or the heading.")


def base_top_folders(root):
    try:
        return set(git(root, "ls-tree", "-d", "--name-only", BASE_REF).split())
    except CannotRun:
        return set()  # the rules about the change report a missing origin/main


# ADR rules


def check_adrs(root, files, report):
    adrs = {}
    for name in files:
        match = ADR_FILE.match(name)
        if not match:
            continue
        adr = read_adr(root, name, int(match.group(1)), report)
        if adr.number in adrs:
            report.failures.append(f"{name}: number {adr.number:04d} is also used by {adrs[adr.number].path}. Renumber the later record.")
            continue
        adrs[adr.number] = adr
    check_numbering(adrs, report)
    check_index(root, files, adrs, report)
    check_adr_links(adrs, report)
    check_template_text(root, files, adrs, report)


def read_adr(root, name, number, report):
    lines = read(root, name).splitlines()
    title, status, date, supersedes, amends = None, None, None, [], []
    for line_number, line in enumerate(lines, start=1):
        if line.startswith(("- Status:", "- Supersedes:", "- Amends:")):
            check_link_labels(f"{name}:{line_number}", line, report)
        if title is None and line.startswith("# "):
            heading = re.match(r"^# (\d{4})\. (.+)$", line)
            if not heading or int(heading.group(1)) != number:
                report.failures.append(f"{name}: the heading should start `# {number:04d}. `, matching the file name.")
            title = heading.group(2).strip() if heading else line[2:].strip()
        elif line.startswith("- Status:") and status is None:
            status = line[len("- Status:"):].strip()
        elif line.startswith("- Date:") and date is None:
            date = line[len("- Date:"):].strip()
        elif line.startswith("- Supersedes:"):
            supersedes += [int(n) for n in ADR_LINK.findall(line)]
        elif line.startswith("- Amends:"):
            amends += [int(n) for n in ADR_LINK.findall(line)]
    if status is None:
        report.failures.append(f"{name}: no `- Status:` line. Add one below the heading.")
    elif not STATUS.match(status):
        report.failures.append(
            f"{name}: the status `{status}` is not valid. Use Proposed, Accepted, Deprecated or Superseded by [NNNN](...), "
            "optionally followed by `; amended by [NNNN](...)`, with more links separated by commas or \"and\"."
        )
    if date is None:
        report.failures.append(f"{name}: no `- Date:` line. Add one below the status.")
    return Adr(number, name, title or "", status or "", date or "", supersedes, amends, lines)


def check_numbering(adrs, report):
    if not adrs:
        return
    expected = set(range(FIRST_ADR, max(adrs) + 1))
    for number in sorted(expected - set(adrs)):
        report.failures.append(f"{ADR_DIR}/: no record numbered {number:04d}. Numbers run without gaps from {FIRST_ADR:04d}; renumber the later records.")
    for number in sorted(n for n in adrs if n < FIRST_ADR):
        report.failures.append(f"{adrs[number].path}: numbers start at {FIRST_ADR:04d}; 0001-0005 live in an earlier repository. Renumber it.")


def index_rows(text):
    """The index table's rows: (line number, cells), with escaped bars unescaped."""
    rows, in_index = [], False
    for number, line in enumerate(outside_code(text), start=1):
        if line.startswith("## "):
            in_index = line.strip() == "## Index"
            continue
        if not in_index or not line.startswith("|"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in UNESCAPED_BAR.split(line.strip())[1:-1]]
        if cells and re.match(r"^\[\d{4}\]\(", cells[0]):
            rows.append((number, cells))
    return rows


def check_index(root, files, adrs, report):
    if ADR_INDEX not in files:
        if adrs:
            report.failures.append(f"{ADR_INDEX}: missing. It holds the index of decision records.")
        return
    rows = index_rows(read(root, ADR_INDEX))
    if not rows and adrs:
        report.failures.append(f"{ADR_INDEX}: no index table found under `## Index`. Restore the table with columns #, Decision, Status, Date.")
        return
    seen, numbers = {}, []
    for line, cells in rows:
        where = f"{ADR_INDEX}:{line}"
        if len(cells) != 4:
            report.failures.append(f"{where}: the row has {len(cells)} cells, not 4. Write a | inside a cell as \\|.")
            continue
        link, title, status, date = cells
        match = re.match(r"^\[(\d{4})\]\(([^)\s]+)\)$", link)
        if not match:
            report.failures.append(f"{where}: the first cell should be a link such as [0014](0014-title.md).")
            continue
        number, target = int(match.group(1)), match.group(2)
        numbers.append(number)
        if number in seen:
            report.failures.append(f"{where}: a second row for {number:04d}. Keep one row per record, and renumber the later record.")
            continue
        seen[number] = line
        adr = adrs.get(number)
        if adr is None:
            report.failures.append(f"{where}: no file for record {number:04d}. Remove the row, or add the record.")
            continue
        if f"{ADR_DIR}/{target}" != adr.path:
            report.failures.append(f"{where}: the row links to {target}, but the record is {adr.path[len(ADR_DIR) + 1:]}. Fix the link.")
        if title != adr.title:
            report.failures.append(f"{where}: the title differs from {adr.path}. Make the row say \"{adr.title}\".")
        check_link_labels(where, status, report)
        if normalize_links(status) != normalize_links(adr.status):
            report.failures.append(f"{where}: the status \"{status}\" differs from {adr.path}, which says \"{adr.status}\". Make them agree.")
        if date != adr.date:
            report.failures.append(f"{where}: the date {date} differs from {adr.path}, which says {adr.date}. Make them agree.")
    for number, adr in sorted(adrs.items()):
        if number not in seen:
            report.failures.append(f"{ADR_INDEX}: no row for {adr.path}. Add it to the end of the index table.")
    if numbers != sorted(numbers):
        report.failures.append(f"{ADR_INDEX}: the index rows are out of number order. Sort them by number.")


def check_link_labels(where, text, report):
    """Links are compared by their number, so the number must name the file the link opens."""
    for label, target in ADR_LINK_TARGET.findall(text):
        if not PurePosixPath(re.split(r"[#?]", target, maxsplit=1)[0]).name.startswith(f"{label}-"):
            report.failures.append(f"{where}: the link labelled {label} points to {target}. Point it at record {label}'s file, or fix the number.")


def normalize_links(text):
    """Compare links by record number, because paths differ from docs/adr/archive/."""
    return ADR_LINK.sub(lambda match: f"[{match.group(1)}]", text)


def status_links(status):
    superseded_by = re.match(r"^Superseded by \[(\d{4})\]", status)
    amended = status.split("; amended by ", 1)[1] if "; amended by " in status else ""
    return (int(superseded_by.group(1)) if superseded_by else None), [int(n) for n in ADR_LINK.findall(amended)]


def check_adr_links(adrs, report):
    for number, adr in sorted(adrs.items()):
        superseded_by, amended_by = status_links(adr.status)
        for other in adr.supersedes:
            if other < FIRST_ADR:
                continue
            target = adrs.get(other)
            if target is None:
                report.failures.append(f"{adr.path}: supersedes {other:04d}, which does not exist. Fix the link.")
            elif status_links(target.status)[0] != number:
                report.failures.append(f"{target.path}: {adr.path} supersedes it, so its status should be `Superseded by [{number:04d}](...)`.")
        for other in adr.amends:
            if other < FIRST_ADR:
                continue
            target = adrs.get(other)
            if target is None:
                report.failures.append(f"{adr.path}: amends {other:04d}, which does not exist. Fix the link.")
            elif number not in status_links(target.status)[1]:
                report.failures.append(f"{target.path}: {adr.path} amends it, so its status should end `; amended by [{number:04d}](...)`.")
        if superseded_by is not None and superseded_by >= FIRST_ADR:
            source = adrs.get(superseded_by)
            if source is None:
                report.failures.append(f"{adr.path}: superseded by {superseded_by:04d}, which does not exist. Fix the link.")
            elif number not in source.supersedes:
                report.failures.append(f"{source.path}: {adr.path} says it is superseded by this record, so add `- Supersedes: [{number:04d}](...)`.")
        for other in amended_by:
            source = adrs.get(other)
            if source is None:
                report.failures.append(f"{adr.path}: amended by {other:04d}, which does not exist. Fix the link.")
            elif number not in source.amends:
                report.failures.append(f"{source.path}: {adr.path} says this record amends it, so add `- Amends: [{number:04d}](...)`.")


def check_template_text(root, files, adrs, report):
    if ADR_TEMPLATE not in files:
        return
    template = {
        line.strip() for line in read(root, ADR_TEMPLATE).splitlines()
        if line.strip() and not line.startswith("#") and line.strip() != "- Status: Proposed"
    }
    for _, adr in sorted(adrs.items()):
        for number, line in enumerate(adr.lines, start=1):
            if line.strip() in template:
                report.failures.append(f"{adr.path}:{number}: still has the template's text \"{line.strip()}\". Replace it.")


# Rules about the change


def check_change(root, report):
    try:
        git(root, "rev-parse", "--verify", "--quiet", f"{BASE_REF}^{{commit}}")
    except CannotRun:
        raise CannotRun(f"{BASE_REF} was not found, so the rules about this change cannot run. Run `git fetch origin`, then try again.") from None
    base = git(root, "merge-base", BASE_REF, "HEAD").strip()
    changes = changed_files(root, base)
    if not changes:
        return
    messages = git(root, "log", "--format=%B", f"{base}..HEAD").splitlines()
    touched = {path for _, paths in changes for path in paths}

    product = sorted(path for path in touched if path.startswith(PRODUCT_FOLDERS) or path == ROOT_MAP)
    if product and not (CHANGELOG in touched and adds_unreleased_line(root, base)):
        require_exemption(
            messages, CHANGELOG_EXEMPTION, report,
            f"{CHANGELOG}: this change touches {describe(product)} but adds no changelog line. "
            f"Add a line under ## [Unreleased], or a commit message line `{CHANGELOG_EXEMPTION} <reason>`.",
        )

    structural = sorted({
        path for status, paths in changes if status[0] in "ADR" for path in paths if path.startswith(STRUCTURE_FOLDERS)
    })
    new_adr = any(
        status[0] == "A" and re.match(rf"^{ADR_DIR}/\d{{4}}-[^/]+\.md$", paths[-1]) for status, paths in changes
    )
    if structural and not new_adr:
        require_exemption(
            messages, ADR_EXEMPTION, report,
            f"{ADR_DIR}/: this change adds, deletes or renames {describe(structural)} but adds no decision record. "
            f"If it makes a decision, start one with scripts/new-adr.sh; if not, add a commit message line `{ADR_EXEMPTION} <reason>`.",
        )


def adds_unreleased_line(root, base):
    """Whether the committed changelog gains an entry under ## [Unreleased] that main never had.

    Every entry sits under Unreleased until a release is cut, so a reworded entry or one moved
    up from a release must not count. Entries with text main's changelog lacks must outnumber
    main's Unreleased entries whose text is gone from the changelog altogether. An entry moved
    down into a release is still in the file, so it does not count against a new one.
    """
    head = changelog_at(root, "HEAD")
    if head is None:
        return False
    old = changelog_at(root, base) or ""
    in_old, in_head = set(visible_lines(old)), set(visible_lines(head))
    new = [entry for entry in unreleased_entries(head) if entry not in in_old]
    gone = [entry for entry in unreleased_entries(old) if entry not in in_head]
    return len(new) > len(gone)


def changelog_at(root, commit):
    try:
        return git(root, "show", f"{commit}:{CHANGELOG}")
    except CannotRun:
        return None  # no changelog at that commit


def unreleased_entries(text):
    """The lines of text under ## [Unreleased], leaving out headings, empty or nested markers, and rules like ---."""
    entries, inside = [], False
    for line in visible_lines(text):
        if line.startswith("## "):
            inside = line == "## [Unreleased]"
        elif inside and not line.startswith("#") and re.sub(r"^(?:(?:[-*+>]|\d+[.)]|\[[ xX]?\])\s*)+", "", line) and not re.fullmatch(r"[-*_\s]+", line):
            entries.append(line)
    return entries


def visible_lines(text):
    """Each line as a reader sees it: code blocks blanked, HTML comments removed, spaces trimmed."""
    in_comment = False
    for line in outside_code(text):
        visible, in_comment = without_comments(line, in_comment)
        yield visible.strip()


def without_comments(line, in_comment):
    """The line with HTML comments removed, and whether a comment is still open at its end."""
    visible = ""
    while line:
        if in_comment:
            close = line.find("-->")
            if close < 0:
                return visible, True
            line, in_comment = line[close + 3:], False
        else:
            opening = line.find("<!--")
            if opening < 0:
                return visible + line, False
            visible, line, in_comment = visible + line[:opening], line[opening + 4:], True
    return visible, in_comment


def changed_files(root, base):
    """(status, paths) for committed changes since the branch left the base; a rename has both paths."""
    fields = git(root, "diff", "--name-status", "-z", "-M", "--no-ext-diff", base, "HEAD").split("\0")
    changes, index = [], 0
    while index < len(fields) and fields[index]:
        status = fields[index]
        count = 2 if status[0] in "RC" else 1
        changes.append((status, fields[index + 1:index + 1 + count]))
        index += 1 + count
    return changes


def require_exemption(messages, prefix, report, failure):
    reasons = [line.strip()[len(prefix):].strip() for line in messages if line.strip().startswith(prefix)]
    given = [reason for reason in reasons if reason]
    if given:
        report.accepted.extend(f"{prefix} {reason}" for reason in given)
    elif reasons:
        report.failures.append(f"{failure} The line `{prefix}` in a commit message gives no reason after \"because\".")
    else:
        report.failures.append(failure)


def describe(paths):
    shown = ", ".join(paths[:3])
    return shown + (f" and {len(paths) - 3} more" if len(paths) > 3 else "")


# Output


def print_report(report):
    in_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    for path, message in report.warnings:
        print(f"::warning file={path}::{message}" if in_ci else f"Warning: {path}: {message}")
    for line in report.accepted:
        print(f"Accepted: {line}")
    if report.failures:
        print(f"{len(report.failures)} rule(s) failed:")
        for line in report.failures:
            print(f"- {line}")
    else:
        print("All repository checks passed.")


if __name__ == "__main__":
    sys.exit(main())
