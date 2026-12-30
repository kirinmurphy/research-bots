"""Keep the check file of parsing's coverage check: start it, record the answers, go on or end it.

Usage, from the top of the repository:
  python3 -I stages/02-parsing/coverage-check/update_check.py start <findings file> [--again]
  python3 -I stages/02-parsing/coverage-check/update_check.py answer <check file> "<outcome>" ...
  python3 -I stages/02-parsing/coverage-check/update_check.py next <check file>
  python3 -I stages/02-parsing/coverage-check/update_check.py no-reader <check file>

start creates the check file at pass 1; --again starts another check of findings already checked.
answer ends the suggestions of the newest pass that have no outcome with the ones given, in order.
next reads those outcomes, then opens the next pass or ends the check with its verdict.
no-reader ends the check when nobody could run the pass that is open.
Writes only the check file, and never one whose check has ended. Exit codes: 0 done; 1 something in
the files must be put right first, and the message says what; 2 the script could not run.
stages/02-parsing/references/findings.md describes the check file.
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "_tools" / "records"))
from records import read_fields, read_title, say, write_whole

MOST_PASSES = 3
TITLE_START = "Findings: "
FINDINGS_NAME = re.compile(r"findings(-\d{4}-\d{2}-\d{2}(-\d+)?)?\.md")
OPEN = re.compile(r"fail: pass (\d+) not yet answered")
PASSES = re.compile(r"^- Passes: \d+ of", re.MULTILINE)
PASS_HEADING = re.compile(r"^## Pass (\d+), by \S.*$", re.MULTILINE)
NOTHING = "Nothing to add."
SUGGESTION_HEADINGS = ("### Missed", "### Unsupported")
CLAIM_HEADING = re.compile(r"^### (\d+)\. \S", re.MULTILINE)
CHANGE = r"(?:Added as|Narrowed|Added a quote to|Dropped) claim \d+\."
OUTCOME = re.compile(rf"(?:{CHANGE}(?: {CHANGE})*|Turned down: \S.*\.)")
# After the space, so that a suggestion that mentions an earlier outcome partway is not taken as answered.
ANSWERED = re.compile(rf" (?:{CHANGE}(?: {CHANGE})*|Turned down: [^\n]*\.)$")
# A reason may not name a change, so a line that ends with changes was never turned down.
CHANGED = re.compile(rf" {CHANGE}(?: {CHANGE})*$")
EACH_CHANGE = re.compile(r"(Added as|Narrowed|Added a quote to|Dropped) claim (\d+)\.")


class NotYet(Exception):
    """Something in the check file or the findings must be put right first."""


class CannotRun(Exception):
    """The command or its files need correcting before the script can run."""


def main(argv):
    parser = argparse.ArgumentParser(prog="update_check.py", description="Keep a coverage check's file.")
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="create the check file at pass 1")
    start.add_argument("file", metavar="findings_file")
    start.add_argument("--again", action="store_true", help="check findings that were already checked")
    answer = commands.add_parser("answer", help="record an outcome for each suggestion, in order")
    answer.add_argument("file", metavar="check_file")
    answer.add_argument("outcomes", nargs="+")
    for name, words in (("next", "open the next pass or end the check"), ("no-reader", "end a check nobody could run")):
        commands.add_parser(name, help=words).add_argument("file", metavar="check_file")
    options = parser.parse_args(argv)
    try:
        # Not resolve(): a subject folder may be a link, and the reader needs the name it has in storage.
        path = Path(os.path.abspath(Path(options.file).expanduser()))
        if options.command == "start":
            message = start_check(path, options.again)
        elif options.command == "answer":
            message = answer_pass(path, options.outcomes)
        elif options.command == "next":
            message = go_on(path)
        else:
            message = end_without_reader(path)
    except NotYet as reason:
        say(f"The check file was not changed: {reason}", sys.stdout)
        return 1
    except CannotRun as problem:
        say(f"The check file was not changed: {problem}", sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - Python would exit 1, which means "put this right first" to the caller
        say(f"The check file was not changed: {type(error).__name__}: {error}", sys.stderr)
        return 2
    say(message, sys.stdout)
    return 0


def start_check(findings, again):
    if not FINDINGS_NAME.fullmatch(findings.name):
        raise CannotRun(f"{findings} is not named findings.md or findings-<YYYY-MM-DD>.md")
    subject_of(findings)  # refuse a misplaced file before anything is written
    title = read_title(findings.read_text(encoding="utf-8-sig"))
    if not title.startswith(TITLE_START):
        raise CannotRun(f'{findings} needs a "# {TITLE_START}<title>" heading')
    for other in sorted([*findings.parent.glob("check*.md"), *findings.parent.glob("recheck*.md")]):
        text = other.read_text(encoding="utf-8")
        if read_fields(text).get("Findings") == findings.name and OPEN.fullmatch(first_line(text)):
            raise NotYet(f"{other.name} is a check of the same findings that has not ended. Finish that one")
    path = findings.with_name(findings.name.replace("findings", "check", 1))
    if again:
        if not path.exists():
            raise NotYet("these findings have no check yet. Leave out --again")
        path = free_name(findings.with_name(f"recheck-{date.today().isoformat()}.md"))
    elif path.exists():
        raise NotYet(f"{path.name} is already there. Use --again when the owner asked for another check")
    write_whole(path, "\n".join([
        f"fail: pass 1 not yet answered\n\n# Coverage check: {title[len(TITLE_START):]}\n",
        f"- Findings: {findings.name}",
        procedure_line(),
        f"- Passes: 1 of at most {MOST_PASSES}",
    ]) + "\n")
    return f"{path}\n{reader_prompt(path, findings.name, 1)}"


def answer_pass(path, outcomes):
    text, number = read_open(path)
    for outcome in outcomes:
        if not OUTCOME.fullmatch(outcome):
            raise NotYet(f'"{outcome}" is not an outcome that references/findings.md lists')
        if outcome.startswith("Turned down") and EACH_CHANGE.search(outcome):
            raise NotYet(f'"{outcome}" reads as a change too. Give the reason without the words of another outcome')
    lines = text.splitlines()
    waiting = [at for at, line in suggestions(text, number) if not ANSWERED.search(line)]
    if len(waiting) != len(outcomes):
        raise NotYet(f"pass {number} has {len(waiting)} suggestions without an outcome, and {len(outcomes)} outcomes were given")
    for at, outcome in zip(waiting, outcomes):
        lines[at] = f"{lines[at].rstrip()} {outcome}"
    write_whole(path, "\n".join(lines) + "\n")
    return f"Answered {len(outcomes)} suggestions of pass {number}. Run the quote check if the findings changed, then next."


def go_on(path):
    text, number = read_open(path)
    findings = read_fields(text).get("Findings", "")
    found = suggestions(text, number)
    waiting = [line for _, line in found if not ANSWERED.search(line)]
    if waiting:
        raise NotYet(f"pass {number} has {len(waiting)} suggestions without an outcome, starting with: {waiting[0]}")
    changes = [change for _, line in found for change in changes_in(line)]
    compare_with_findings(path.with_name(findings), changes)
    if changes and number < MOST_PASSES:
        text = PASSES.sub(f"- Passes: {number + 1} of", text, count=1)
        write_whole(path, with_first_line(text, f"fail: pass {number + 1} not yet answered"))
        return reader_prompt(path, findings, number + 1)
    verdict = "pass"
    if any(kind in ("Added as", "Dropped") for kind, _ in changes):
        verdict = "fail: the last allowed pass still added or dropped a claim"
    elif changes:
        claims = ", ".join(str(claim) for claim in sorted({int(claim) for _, claim in changes}))
        verdict = f"pass: no reader has read pass {number}'s corrections to claims {claims}"
    write_whole(path, with_first_line(text, verdict))
    return f"The check has ended. {path.name}: {verdict}"


def end_without_reader(path):
    text, number = read_open(path)
    if PASS_HEADING.search(text) and int(PASS_HEADING.findall(text)[-1]) == number:
        raise NotYet(f"pass {number} has a section. Answer it, or remove its heading if nothing is under it")
    verdict = "fail: no fresh reader could be run"
    text = PASSES.sub(f"- Passes: {number - 1} of", text, count=1)
    write_whole(path, with_first_line(text, verdict))
    return f"The check has ended. {path.name}: {verdict}"


def read_open(path):
    """The check file's text and the number of its open pass."""
    text = path.read_text(encoding="utf-8")
    opened = OPEN.fullmatch(first_line(text))
    if not opened:
        raise NotYet(f'{path.name} has no open pass: its first line is "{first_line(text)}"')
    if not PASSES.search(text) or not read_fields(text).get("Findings"):
        raise CannotRun(f"{path} needs a Findings line and a Passes line")
    return text, int(opened.group(1))


def suggestions(text, number):
    """The line number and text of each suggestion in one pass. Raises unless the reader finished its section."""
    lines = text.splitlines()
    starts = [at for at, line in enumerate(lines) if PASS_HEADING.fullmatch(line.rstrip())]
    if not starts or int(PASS_HEADING.match(lines[starts[-1]]).group(1)) != number:
        raise NotYet(f'the fresh reader has not written "## Pass {number}, by <model>, …" yet')
    found, nothing = [], False
    for at in range(starts[-1] + 1, len(lines)):
        line = lines[at].rstrip()
        if line.startswith("- "):
            found.append((at, line))
        elif line == NOTHING:
            nothing = True
        elif line and line not in SUGGESTION_HEADINGS:
            raise NotYet(f"pass {number} has a line that is not a suggestion on one line of its own: {line}")
    if bool(found) == nothing:
        raise NotYet(f'pass {number} needs either suggestions or "{NOTHING}"')
    return found


def changes_in(line):
    """Each change at the end of an answered suggestion: its kind and claim number."""
    changed = CHANGED.search(line)
    return EACH_CHANGE.findall(changed.group()) if changed else []


def compare_with_findings(findings, changes):
    """An outcome must be true of the findings, so that a change nobody made cannot be recorded."""
    text = findings.read_text(encoding="utf-8-sig")
    claims = set(CLAIM_HEADING.findall(text.partition("\n## Claims")[2].partition("\n## ")[0]))
    dropped = {claim for kind, claim in changes if kind == "Dropped"}
    for kind, claim in changes:
        if kind == "Dropped" and claim in claims:
            raise NotYet(f'an outcome says "Dropped claim {claim}.", but {findings.name} still has it')
        if kind != "Dropped" and claim not in claims | dropped:
            raise NotYet(f'an outcome says "{kind} claim {claim}.", but {findings.name} has no claim {claim}')


def reader_prompt(path, findings, number):
    return (f"Start a fresh reader for pass {number} with this prompt:\n"
            f"Follow stages/02-parsing/references/coverage-check.md in the research-bots folder for subject {subject_of(path)}, "
            f"source {path.parent.name}, "
            f"findings file {findings}, check file {path.name}, pass {number}.")


def subject_of(path):
    """The subject folder's name, from <subject>/02-parsing/findings/<id>/<file>. The reader starts without it."""
    if len(path.parents) < 4 or path.parents[1].name != "findings" or path.parents[2].name != "02-parsing":
        raise CannotRun(f"{path} is not in <subject folder>/02-parsing/findings/<id>/")
    return path.parents[3].name


def procedure_line():
    result = subprocess.run(  # noqa: S603 - runs this repository's own script
        [sys.executable, "-I", str(ROOT / "_tools" / "records" / "procedure_line.py"), "02-parsing"],
        capture_output=True, text=True, check=False)
    if result.returncode:
        raise CannotRun(result.stderr.strip())
    return result.stdout.strip()


def free_name(path):
    number, free = 2, path
    while free.exists():
        free = path.with_name(f"{path.stem}-{number}.md")
        number += 1
    return free


def first_line(text):
    return text.partition("\n")[0].strip()


def with_first_line(text, line):
    return line + "\n" + text.partition("\n")[2]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
