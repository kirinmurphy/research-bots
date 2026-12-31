"""Read the claims and quotes in a findings file, and find a quote in its stored source.

A module for other scripts, not a command; records.py says how a script adds this folder.
stages/02-parsing/references/findings.md describes the findings file.
"""
import re
from collections import Counter, namedtuple
from functools import lru_cache

CLAIMS_HEADING = "## Claims"
# Python refuses to convert a number of thousands of digits, so a longer one is a heading that cannot be read.
CLAIM_HEADING = re.compile(r"### (\d{1,9})\. \S")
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
# A run of whitespace, or a run of anything else.
RUN = re.compile(r"\s+|\S+")
ANY_FIELD = re.compile(r"- (\w[\w ]*):(.*)$")

# One claim as it is stored. fields holds its other lines, such as Kind, as (name, value) pairs in order.
Claim = namedtuple("Claim", "number text quotes fields")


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


def read_whole_claims(findings_text):
    """Every claim with its wording and fields, for showing rather than checking, and what is wrong with their numbers.

    It keeps any "- Name: value" line, known or not, so that a newer shape of claim is shown too.
    A claim without a number of its own is left out, because nothing can refer to it.
    """
    claims, problems, in_claims = [], [], False
    for line in findings_text.splitlines():
        if line.startswith("## "):
            in_claims = line.rstrip() == CLAIMS_HEADING
            continue
        heading = CLAIM_HEADING.match(line) if in_claims else None
        if heading:
            claims.append(Claim(int(heading.group(1)), line[heading.end() - 1:].strip(), [], []))
        elif in_claims and line.startswith("### "):
            problems.append(f"Cannot read this claim heading: {line}")
            claims.append(Claim(None, "", [], []))  # Takes the lines below it, which are not the claim before's.
        elif in_claims and claims and line.startswith(QUOTE_FIELD):
            quote, problem = read_quote(line[len(QUOTE_FIELD):])
            claims[-1].quotes.append(line[len(QUOTE_FIELD):].strip() if problem else quote)
        elif in_claims and claims and (field := ANY_FIELD.match(line)):
            claims[-1].fields.append((field.group(1), field.group(2).strip()))
    uses = Counter(claim.number for claim in claims if claim.number is not None)
    problems += [f"Claim {number}: the number is used more than once, so none of them can be shown"
                 for number, count in uses.items() if count > 1]
    return [claim for claim in claims if uses[claim.number] == 1], problems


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


def find_quote(quote, source):
    """Where the quote stands in the source as (start, end), or None unless it is there exactly once.

    The positions count characters of the source as it is stored, not as it is compared.
    """
    compared, places = normalize_with_places(source)
    wanted = normalize(quote)
    if not wanted or count_matches(wanted, compared) != 1:
        return None
    start = next(whole_matches(wanted, compared))
    return places[start], places[start + len(wanted) - 1] + 1


# A source has many quotes, and each one is looked up in the same text.
@lru_cache(maxsize=2)
def normalize_with_places(text):
    """normalize(text), and for each of its characters the place in text it came from."""
    characters, places = [], []
    for run in RUN.finditer(text):
        if run.group()[0].isspace():
            characters.append(" ")
            places.append(run.start())
        else:
            characters.append(run.group().translate(STRAIGHT_MARKS))
            places.extend(range(run.start(), run.end()))
    joined = "".join(characters)
    first = len(joined) - len(joined.lstrip())
    last = len(joined.rstrip())
    return joined[first:last], places[first:last]


def count_matches(quote, source):
    """Count places the quote appears, never starting or ending in the middle of a word."""
    return sum(1 for _ in whole_matches(quote, source))


def whole_matches(quote, source):
    start = source.find(quote)
    while start != -1:
        end = start + len(quote)
        starts_clean = start == 0 or not (is_word(quote[0]) and is_word(source[start - 1]))
        ends_clean = end == len(source) or not (is_word(quote[-1]) and is_word(source[end]))
        if starts_clean and ends_clean:
            yield start
        start = source.find(quote, start + 1)


def is_word(character):
    return character.isalnum() or character == "_"
