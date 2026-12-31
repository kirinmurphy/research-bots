"""Check that every quote in a findings file is found exactly once in the stored source.

Usage: python3 -I stages/02-parsing/quote-check/check_quotes.py <findings file> <stored source file>

Opens both files for reading only and never goes online. Exit codes: 0 every quote was found
once; 1 a problem in the findings file, with a line for each; 2 the check could not run, and the
message says why. stages/02-parsing/references/findings.md describes the findings file.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools" / "records"))
from findings import count_matches, normalize, read_claims


def main(argv):
    if len(argv) != 2:
        print("Usage: check_quotes.py <findings file> <stored source file>", file=sys.stderr)
        return 2
    findings_path, source_path = Path(argv[0]), Path(argv[1])
    try:
        findings_text = read_text(findings_path)
        source_text = read_text(source_path)
    except CannotRead as error:
        print(f"The check did not run: {error}", file=sys.stderr)
        return 2

    problems = header_problems(findings_text, source_path)
    claims, line_problems = read_claims(findings_text)
    problems += line_problems
    if not claims and not line_problems:
        problems.append("The findings file has no claims under ## Claims.")

    source = normalize(source_text)
    quotes = found_once = 0
    for number, claim_quotes in claims:
        if not claim_quotes:
            problems.append(f"Claim {number}: no quote.")
        for quote in claim_quotes:
            quotes += 1
            if quote is None:
                continue
            count = count_matches(normalize(quote), source)
            if count == 1:
                found_once += 1
            elif count == 0:
                problems.append(f'Claim {number}: not found: "{quote}"')
            else:
                problems.append(f'Claim {number}: found {count} times: "{quote}"')

    for problem in problems:
        print(problem)
    print(f"{found_once} of {quotes} quotes found once")
    return 1 if problems else 0


class CannotRead(Exception):
    """One of the two files is missing or is not text."""


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise CannotRead(f"{path} cannot be read as text: it is not UTF-8.") from None
    except OSError as error:
        raise CannotRead(f"{path} cannot be read: {error.strerror}.") from None


def header_problems(findings_text, source_path):
    """The Source and File lines must name the stored file the quotes are checked against."""
    header = findings_text.split("\n## ", 1)[0]
    expected = {"Source": source_path.resolve().parent.name, "File": source_path.name}
    problems = []
    for field, value in expected.items():
        found = re.search(rf"^- {field}:[ \t]*(.*?)[ \t]*$", header, re.MULTILINE)
        if not found or not found.group(1):
            problems.append(f"The findings file has no {field} line.")
        elif found.group(1) != value:
            problems.append(f"{field} names {found.group(1)}, but the stored file is {value}.")
    return problems


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
