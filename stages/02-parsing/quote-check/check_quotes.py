"""Check a findings file: its fields, and that every quote is found exactly once in the stored source.

Usage: python3 -I stages/02-parsing/quote-check/check_quotes.py [--older] <findings file> <stored source file>

--older is only for findings written before Basis replaced Evidence offered: it checks them by the
fields of that time, and refuses the newer ones.

Opens both files for reading only and never goes online. Exit codes: 0 no problem was
found; 1 a problem in the findings file, with a line for each; 2 the check could not run, and the
message says why. stages/02-parsing/references/findings.md describes the findings file.
"""
import re
import sys
from pathlib import Path

CLAIMS_HEADING = "## Claims"
CLAIM_HEADING = re.compile(r"### (\d+)\. \S")
QUOTE_FIELD = "- Quote:"
BASIS, GOES_STALE, OLDER_SUPPORT = "Basis", "Goes stale with", "Evidence offered"
CLAIM_FIELDS = (
    QUOTE_FIELD, "- Section:", "- Kind:", f"- {BASIS}:", f"- {GOES_STALE}:", f"- {OLDER_SUPPORT}:", "- Status:",
)
HEADER_FIELDS = ("Speakers", "Stake")
BASIS_WORDS = ("measured", "first-hand", "repeated", "asserted")
BASIS_VALUE = re.compile(rf"(?:{'|'.join(BASIS_WORDS)}); \S.*|asserted")
QUOTE_MARKS = "\"\u201c\u201d"
# Curly marks count as straight ones, in the quote and in the source alike.
STRAIGHT_MARKS = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"',
})
# Python's \s includes non-breaking and other Unicode spaces.
WHITESPACE = re.compile(r"\s+")


def main(argv):
    older = "--older" in argv
    paths = [argument for argument in argv if argument != "--older"]
    if len(paths) != 2:
        print("Usage: check_quotes.py [--older] <findings file> <stored source file>", file=sys.stderr)
        return 2
    findings_path, source_path = Path(paths[0]), Path(paths[1])
    try:
        findings_text = read_text(findings_path)
        source_text = read_text(source_path)
    except CannotRead as error:
        print(f"The check did not run: {error}", file=sys.stderr)
        return 2

    problems = header_problems(findings_text, source_path)
    claims, line_problems = read_claims(findings_text)
    problems += line_problems
    problems += newer_field_problems(findings_text) if older else field_problems(findings_text)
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
    header = read_header(findings_text)
    expected = {"Source": source_path.resolve().parent.name, "File": source_path.name}
    problems = []
    for field, value in expected.items():
        found = header_value(header, field)
        if not found:
            problems.append(f"The findings file has no {field} line.")
        elif found != value:
            problems.append(f"{field} names {found}, but the stored file is {value}.")
    return problems


def read_header(findings_text):
    return findings_text.split("\n## ", 1)[0]


def header_value(header, field):
    """The field's value, empty when the line is, or None when there is no such line."""
    found = re.search(rf"^- {field}:[ \t]*(.*?)[ \t]*$", header, re.MULTILINE)
    return found.group(1) if found else None


def field_problems(findings_text):
    """What is missing or wrong in who speaks, what they gain, and how each claim is supported."""
    header = read_header(findings_text)
    problems = [
        f"The findings file has no {field} line, or it is empty."
        for field in HEADER_FIELDS if not header_value(header, field)
    ]
    problems += [
        f"The findings file has more than one {field} line."
        for field in HEADER_FIELDS if len(re.findall(rf"^- {field}:", header, re.MULTILINE)) > 1
    ]
    older_claims = []
    for number, fields in read_claim_fields(findings_text):
        bases = [value for name, value in fields if name == BASIS]
        if any(name == OLDER_SUPPORT for name, _ in fields):
            older_claims.append(number)
        elif not bases:
            problems.append(f"Claim {number}: no {BASIS} line.")
        if len(bases) > 1:
            problems.append(f"Claim {number}: more than one {BASIS} line.")
        problems += [
            f'Claim {number}: {BASIS} must be one of {", ".join(BASIS_WORDS)}, then "; " and the detail, '
            f'which only asserted can leave out: "{value}"'
            for value in bases if not BASIS_VALUE.fullmatch(value)
        ]
        stale = [value for name, value in fields if name == GOES_STALE]
        if len(stale) > 1:
            problems.append(f"Claim {number}: more than one {GOES_STALE} line.")
        if not all(stale):
            problems.append(f"Claim {number}: {GOES_STALE} is empty. Leave the line out when nothing would date the claim.")
    if older_claims:
        advice = (
            f"Write {BASIS} instead: --older refuses a file that also has newer fields." if newer_field_problems(findings_text)
            else "The option --older allows it, only for findings that were there before this run, or a copy of them "
            "being corrected.")
        problems.append(f"Claims with {OLDER_SUPPORT}, which {BASIS} replaced: {', '.join(older_claims)}. {advice}")
    return problems


def newer_field_problems(findings_text):
    """An older file keeps one shape, so that a claim without a newer field is never read as judged."""
    header = read_header(findings_text)
    problems = [
        f"{field} is not a field of older findings; leave out --older for new ones."
        for field in HEADER_FIELDS if header_value(header, field) is not None
    ]
    return problems + [
        f"Claim {number}: {name} is not a field of older findings; leave out --older for new ones."
        for number, fields in read_claim_fields(findings_text)
        for name, _ in fields if name in (BASIS, GOES_STALE)
    ]


def claim_lines(findings_text):
    """The lines under ## Claims that are not blank."""
    in_claims = False
    for line in findings_text.splitlines():
        if line.startswith("## "):
            in_claims = line.rstrip() == CLAIMS_HEADING
        elif in_claims and line.strip():
            yield line


def read_claim_fields(findings_text):
    """Each claim's number and its (name, value) lines. read_claims reports lines that are neither."""
    claims = []
    for line in claim_lines(findings_text):
        heading = CLAIM_HEADING.match(line)
        if heading:
            claims.append((heading.group(1), []))
        elif claims and line.startswith(CLAIM_FIELDS):
            name, _, value = line[2:].partition(":")
            claims[-1][1].append((name, value.strip()))
    return claims


def read_claims(findings_text):
    """Return each claim's number and quotes, and a problem for every line that is not allowed.

    A quote that cannot be read is None: its problem is listed, and it is not searched for.

    Every line under ## Claims must be blank, a claim heading or a claim field, so a misspelled
    heading or field cannot hide a quote from the check.
    """
    claims, problems = [], []
    for line in claim_lines(findings_text):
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
