"""Check that every quote in a findings file is found exactly once in the stored source.

Usage: python3 -I stages/02-parsing/quote-check/check_quotes.py <findings file> <stored source file>

Opens both files for reading only and never goes online. Exit codes: 0 every quote was found
once; 1 a problem in the findings file, with a line for each; 2 the check could not run, and the
message says why. stages/02-parsing/references/findings.md describes the findings file.
"""
import re
import sys
from pathlib import Path

CLAIMS_HEADING = "## Claims"
CLAIM_HEADING = re.compile(r"### (\d+)\. \S")
QUOTE_FIELD = "- Quote:"
CLAIM_FIELDS = (QUOTE_FIELD, "- Section:", "- Kind:", "- Evidence offered:", "- Status:")
QUOTE_MARKS = "\"\u201c\u201d"
# Curly marks count as straight ones, in the quote and in the source alike.
STRAIGHT_MARKS = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"',
})
# Python's \s includes non-breaking and other Unicode spaces.
WHITESPACE = re.compile(r"\s+")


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


def read_claims(findings_text):
    """Return each claim's number and quotes, and a problem for every line that is not allowed.

    A quote that cannot be read is None: its problem is listed, and it is not searched for.

    Every line under ## Claims must be blank, a claim heading or a claim field, so a misspelled
    heading or field cannot hide a quote from the check.
    """
    claims, problems = [], []
    in_claims = False
    for line in findings_text.splitlines():
        if line.startswith("## "):
            in_claims = line.rstrip() == CLAIMS_HEADING
            continue
        if not in_claims or not line.strip():
            continue
        heading = CLAIM_HEADING.match(line)
        if heading:
            if any(number == heading.group(1) for number, _ in claims):
                # A number names one claim for good, so a repeat would make every message about it ambiguous.
                problems.append(f"Claim {heading.group(1)}: the number is used more than once.")
            claims.append((heading.group(1), []))
        elif not line.startswith(CLAIM_FIELDS):
            problems.append(f"Not a claim heading or field: {line}")
        elif not claims:
            problems.append(f"A field before the first claim heading: {line}")
        elif line.startswith(QUOTE_FIELD):
            quote, problem = read_quote(line[len(QUOTE_FIELD):])
            if problem:
                problems.append(f"Claim {claims[-1][0]}: {problem}: {line}")
            # A malformed quote still counts as one, so the total says how many were written.
            claims[-1][1].append(quote)
    return claims, problems


def read_quote(value):
    """The text between the first and last quote mark, so a quote may contain quote marks."""
    first = next((i for i, c in enumerate(value) if c in QUOTE_MARKS), None)
    last = next((i for i in range(len(value) - 1, -1, -1) if value[i] in QUOTE_MARKS), None)
    if first is None or first == last:
        return None, "the quote needs a quote mark at each end"
    quote = value[first + 1:last]
    if not quote.strip():
        return None, "the quote has no words"
    return quote, None


def normalize(text):
    return WHITESPACE.sub(" ", text.translate(STRAIGHT_MARKS)).strip()


def count_matches(quote, source):
    """Count places the quote appears, never starting or ending in the middle of a word."""
    count = 0
    start = source.find(quote)
    while start != -1:
        end = start + len(quote)
        starts_clean = start == 0 or not (is_word(quote[0]) and is_word(source[start - 1]))
        ends_clean = end == len(source) or not (is_word(quote[-1]) and is_word(source[end]))
        count += starts_clean and ends_clean
        start = source.find(quote, start + 1)
    return count


def is_word(character):
    return character.isalnum() or character == "_"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
