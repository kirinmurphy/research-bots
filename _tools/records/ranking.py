"""Read what ranking stores: reasoning files, shortlists and recommendation files.

A module for other scripts, not a command; records.py says how a script adds this folder. The
shapes are described in stages/03-ranking/references/: reasoning.md, shortlist.md and
recommendations.md. Nothing here raises for a line it cannot read: a reader returns those lines
as problems, so that the check can refuse them and the review page can show the rest.
"""
import re
from collections import namedtuple

from records import read_fields, read_title, split_row

EXPLORE = "Explore"
UNREAD_ENTRY = f"Cannot read this row under {EXPLORE}"
# Where a topic can go, as the reasoning file writes it, and the shortlist section that lists it.
SECTION_OF = {
    "Explore": EXPLORE,
    "Quick check": "Quick checks",
    "Under way": "Already under way",
    "Decided": "Already decided",
    "Not listed": "Considered, not listed",
    "No match": "No match",
}
CANDIDATE = "candidate"
LABELS = ("depends", "superseded", "unresolved")
BOTH = "both"
TYPES = ("tool to try", "practice to change", "experiment to run")
STATUSES = ("suggested", "chosen", "declined", "done")

TOGETHER = "What the sources say together"
DISAGREEMENTS = "Where sources disagree"
TOPICS = "Topics"
UNPLACED = "Claims in no topic"
COMPARISON = "How the candidates compare"
MOVES = "What moved"
SOURCES = "Sources read"
REASONING_SECTIONS = (TOGETHER, DISAGREEMENTS, TOPICS, UNPLACED, COMPARISON, MOVES, SOURCES)
TOPIC_COLUMNS = ("#", "Topic", "Project", "Where it went", "Claims for", "Claims against", "Claims on method")
COMPARISON_COLUMNS = ("Candidate", "Effect", "Evidence", "Cost of the first step")

# Python refuses to convert a number of thousands of digits, so a longer one is a line that cannot be read.
NUMBER = r"\d{1,9}"
RUN_NAME = re.compile(rf"(\d{{4}}-\d{{2}}-\d{{2}})(?:-({NUMBER}))?$")
CLAIMS_OF_SOURCE = re.compile(rf"(\S+) ({NUMBER}(?:, ?{NUMBER})*)$")
DISAGREEMENT_HEADING = re.compile(r"### (D\d+)\. (\S.*)$")
LIST_FIELD = re.compile(r"- ([^:]+):(?: (.*))?$")
NO_CONFLICT = re.compile(r"- (T\d+): no conflict: \S")
SIDE_OF_TOPIC = re.compile(r"(T\d+) \(([^()]+)\)$")
SOURCE_LINE = re.compile(r"- (\S+), (\S+\.md)( \(new\))?$")
MOVE_LINE = re.compile(r"- ([\w.-]+): ([^:]+?)(?:: (.*))?$")
IDEA_LINK = re.compile(r"recommendations/([\w.-]+)\.md")
# Topics and disagreements named in brackets, as in "(T2)" or "(T4; D1)".
REFERENCES = re.compile(r"\(([TD]\d+\b[^()]*)\)")
TOPIC_BRACKET = re.compile(r"\((T\d+(?:, ?T\d+)*)(?:; ([^()]*))?\)")
MENTION = re.compile(r"(D\d+), (\w+)(?:; other side: (.+))?$")
ENTRY_NAME = re.compile(rf"Explore ({NUMBER})$|(T\d+)$")
IDEA_CLAIM = re.compile(rf"- (\S+), (\S+\.md), claim ({NUMBER}): ?(.*)$")
IDEA_DISAGREEMENT = re.compile(r"- \*\*Sources disagree:\*\* ?(.*)$")
HISTORY_LINE = re.compile(r"- (\d{4}-\d{2}-\d{2}): ?(.*)$")
EMPTY_LINES = ("- None.", "- None found.", "- Nothing.", "- Nothing to compare with.")

Reasoning = namedtuple(
    "Reasoning", "fields sections disagreements no_conflict topics unplaced comparison moves sources problems")
# sides maps each side's name to its claims, and affects each topic's number to the side it is on.
Disagreement = namedtuple("Disagreement", "number question sides label detail basis affects")
# group is a key of SECTION_OF; idea is the short name of the topic's recommendation file, or None.
Topic = namedtuple("Topic", "number title project went group candidate idea claims_for claims_against claims_on_method")
Unplaced = namedtuple("Unplaced", "reason claims")
Shortlist = namedtuple("Shortlist", "fields explore lines sources sections problems")
Suggestion = namedtuple("Suggestion", "position title idea project type disagreement")
# One disagreement an entry names, with the entries it names on the other side: ("Explore", 1) or ("T", "T4").
Mention = namedtuple("Mention", "number label others")
Recommendation = namedtuple("Recommendation", "title fields sections claims disagreements history problems")
IdeaClaim = namedtuple("IdeaClaim", "source file number text")


def run_order(name):
    """Sorts runs from oldest to newest. A name that is not a run's comes first."""
    match = RUN_NAME.match(name)
    return (match.group(1), int(match.group(2) or 1)) if match else ("", 0)


def read_sections(text):
    """The lines above the first "## " heading, and each section's lines by its heading."""
    header, sections, lines = [], {}, None
    for line in text.splitlines():
        line = line.rstrip()
        if line.startswith("## "):
            lines = sections.setdefault(line[3:].strip(), [])
        else:
            (header if lines is None else lines).append(line)
    return "\n".join(header), sections


def read_table(lines):
    """The table's columns, and each row as a dictionary. A short row has empty cells."""
    rows = [split_row(line) for line in lines if line.startswith("|")]
    if not rows:
        return [], []
    columns = rows[0]
    body = [row for row in rows[1:] if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]
    return columns, [dict(zip(columns, row + [""] * (len(columns) - len(row)))) for row in body]


def read_claim_list(text):
    """The (source, number) pairs in "yt-a 1, 4; web-b 2", or None when it cannot be read."""
    if text.strip().rstrip(".").lower() == "none":
        return []
    claims = []
    for part in text.split(";"):
        match = CLAIMS_OF_SOURCE.match(part.strip())
        if not match:
            return None
        claims += [(match.group(1), int(number)) for number in match.group(2).split(",")]
    return claims


def read_outcome(text):
    """A topic's (group, candidate, idea) from its "Where it went" cell. The group is None for unknown words."""
    group, *rest = [part.strip() for part in text.split(":")]
    candidate = group == "Not listed" and rest[:1] == [CANDIDATE]
    if candidate:
        rest = rest[1:]
    if group not in SECTION_OF or len(rest) > 1 or "" in rest:
        return None, False, None
    return group, candidate, rest[0] if rest else None


def read_reasoning(text):
    header, sections = read_sections(text)
    problems = [f'There is no "## {name}" section' for name in REASONING_SECTIONS if name not in sections]
    disagreements, no_conflict = read_disagreements(sections.get(DISAGREEMENTS, []), problems)
    return Reasoning(
        read_fields(header), sections, disagreements, no_conflict,
        read_topics(sections.get(TOPICS, []), problems),
        read_unplaced(sections.get(UNPLACED, []), problems),
        read_comparison(sections.get(COMPARISON, []), problems),
        read_moves(sections.get(MOVES, []), problems),
        read_sources(sections.get(SOURCES, []), problems),
        problems)


def read_disagreements(lines, problems):
    disagreements, no_conflict, current = [], set(), None
    for line in filter(None, lines):
        heading = DISAGREEMENT_HEADING.match(line)
        settled = NO_CONFLICT.match(line)
        field = LIST_FIELD.match(line)
        if heading:
            current = {"number": heading.group(1), "question": heading.group(2), "fields": []}
            disagreements.append(current)
        elif settled:
            no_conflict.add(settled.group(1))
        elif line in EMPTY_LINES:
            continue
        elif field and current:
            current["fields"].append((field.group(1).strip(), (field.group(2) or "").strip()))
        else:
            problems.append(f"Cannot read this line under {DISAGREEMENTS}: {line}")
    numbers = [found["number"] for found in disagreements]
    problems += [f"{number} is used for more than one disagreement" for number in repeated(numbers)]
    return [make_disagreement(found, problems) for found in disagreements], no_conflict


def make_disagreement(found, problems):
    number = found["number"]
    own = {name: value for name, value in found["fields"] if name in ("Label", "Based on", "Affects")}
    sides = {}
    for name, value in found["fields"]:
        if name in own:
            continue
        claims = read_claim_list(value)
        if claims is None:
            problems.append(f'{number}: cannot read the claims on side {name}: "{value}"')
        sides[name] = claims or []
    if len(sides) != 2:
        problems.append(f"{number} has {len(sides)} sides, not two")
    problems += [f"{number} has no {name} line" for name in ("Label", "Based on", "Affects") if not own.get(name)]
    affects = {}
    parts = own.get("Affects", "none")
    for part in [] if parts.rstrip(".").lower() == "none" else parts.split(","):
        match = SIDE_OF_TOPIC.match(part.strip())
        if match:
            affects[match.group(1)] = match.group(2).strip()
        else:
            problems.append(f'{number}: cannot read "{part.strip()}" on its Affects line')
    label, _, detail = own.get("Label", "").partition(" ")
    return Disagreement(
        number, found["question"], sides, label.rstrip(".:,;"), detail.strip(), own.get("Based on", ""), affects)


def read_topics(lines, problems):
    columns, rows = read_table(lines)
    problems += missing_columns(TOPICS, TOPIC_COLUMNS, columns)
    topics = []
    for row in rows:
        number = row.get("#", "")
        if not re.fullmatch(r"T\d+", number):
            problems.append(f'A topic\'s number is T and digits, not "{number}"')
        claims = []
        for column in TOPIC_COLUMNS[4:]:
            found = read_claim_list(row.get(column, "none"))
            if found is None:
                problems.append(f'{number}: cannot read its {column}: "{row[column]}"')
            claims.append(found or [])
        went = row.get("Where it went", "")
        topics.append(Topic(number, row.get("Topic", ""), row.get("Project", ""), went, *read_outcome(went), *claims))
    problems += [f"{number} is used for more than one topic" for number in repeated([topic.number for topic in topics])]
    return topics


def read_unplaced(lines, problems):
    unplaced = []
    for line in filter(None, lines):
        if line in EMPTY_LINES:
            continue
        # A reason may hold a colon; a list of claims cannot.
        reason, _, listed = line[2:].rpartition(": ") if line.startswith("- ") else ("", "", "")
        claims = read_claim_list(listed)
        if reason and claims:
            unplaced.append(Unplaced(reason, claims))
        else:
            problems.append(f"Cannot read this line under {UNPLACED}: {line}")
    return unplaced


def read_comparison(lines, problems):
    columns, rows = read_table(lines)
    if columns:
        problems += missing_columns(COMPARISON, COMPARISON_COLUMNS, columns)
    names = [row.get("Candidate", "") for row in rows]
    problems += [f"{name} has more than one row under {COMPARISON}" for name in repeated(names)]
    return dict(zip(names, rows))


def read_moves(lines, problems):
    moves = {}
    for line in filter(None, lines):
        match = MOVE_LINE.match(line)
        if line in EMPTY_LINES:
            continue
        if match and match.group(1) in moves:
            problems.append(f"{match.group(1)} is listed twice under {MOVES}")
        elif match:
            moves[match.group(1)] = (match.group(2).strip(), match.group(3) or "")
        else:
            problems.append(f"Cannot read this line under {MOVES}: {line}")
    return moves


def read_sources(lines, problems):
    """Each source's findings file, by the source's id."""
    sources = {}
    for line in filter(None, lines):
        match = SOURCE_LINE.match(line)
        if line in EMPTY_LINES:
            continue
        if not match:
            problems.append(f"Cannot read this line under {SOURCES}: {line}")
        elif match.group(1) in sources:
            problems.append(f"{match.group(1)} is listed twice under {SOURCES}")
        else:
            sources[match.group(1)] = match.group(2)
    return sources


def read_shortlist(text):
    header, sections = read_sections(text)
    problems = [f'There is no "## {name}" section' for name in SECTION_OF.values() if name not in sections]
    explore = []
    for row in read_table(sections.get(EXPLORE, []))[1]:
        idea = IDEA_LINK.search(row.get("File", ""))
        if not re.fullmatch(NUMBER, row.get("#", "")) or not idea:
            problems.append(f"{UNREAD_ENTRY}: {' | '.join(row.values())}")
            continue
        explore.append(Suggestion(
            int(row["#"]), row.get("Recommendation", ""), idea.group(1), row.get("Project", ""),
            row.get("Type", ""), row.get("Disagreement", "")))
    problems += [f"Explore {position} is used for more than one entry"
                 for position in repeated([suggestion.position for suggestion in explore])]
    lines = {
        section: [line for line in sections.get(section, []) if line.startswith("- ") and line not in EMPTY_LINES]
        for section in SECTION_OF.values() if section != EXPLORE}
    return Shortlist(
        read_fields(header), explore, lines, read_sources(sections.get(SOURCES, []), problems), sections, problems)


def read_line_topics(line):
    """The topics a shortlist line names, its mentions of disagreements, and what in them cannot be read."""
    topics, mentions, problems = [], [], []
    for listed, rest in TOPIC_BRACKET.findall(line):
        topics += [topic.strip() for topic in listed.split(",")]
        found, unread = read_mentions(rest or "none")
        mentions += found
        problems += unread
    return topics, mentions, problems


def read_mentions(text):
    """The disagreements in "D1, depends; other side: Explore 1, T6 / D3, unresolved", and the parts it cannot read."""
    mentions, problems = [], []
    if text.strip().lower() == "none":
        return mentions, problems
    for part in text.split(" / "):
        match = MENTION.match(part.strip())
        others = [ENTRY_NAME.match(name.strip()) for name in (match.group(3) or "").split(",")] if match else []
        if match and not match.group(3):
            others = []
        if not match or None in others:
            problems.append(part.strip())
            continue
        named = {("Explore", int(other.group(1))) if other.group(1) else ("T", other.group(2)) for other in others}
        mentions.append(Mention(match.group(1), match.group(2), named))
    return mentions, problems


def left_positions(settled):
    """The positions a Settled line says were left, as in "not yet; left: 2, 4"."""
    return {int(number) for number in re.findall(rf"\b{NUMBER}\b", settled.partition("left:")[2])}


def is_settled(settled):
    return bool(re.match(r"\d{4}-\d{2}-\d{2}", settled))


def references(lines):
    """The topics and disagreements these lines name in brackets, in order and each once."""
    return list(dict.fromkeys(name for found in REFERENCES.findall("\n".join(lines))
                              for name in re.findall(r"\b[TD]\d+\b", found)))


def reopened_since(recommendation, settled):
    """Whether the owner reopened the idea on or after the date on a Settled line, and nothing followed."""
    date, text = recommendation.history[-1] if recommendation.history else ("", "")
    return text.lower().startswith("reopened") and date >= settled[:10]


def read_recommendation(text):
    header, sections = read_sections(text)
    claims, problems = [], []
    for line in sections.get("Claims", []):
        match = IDEA_CLAIM.match(line)
        if match:
            claims.append(IdeaClaim(match.group(1), match.group(2), int(match.group(3)), match.group(4)))
        elif line.startswith("- "):  # A claim's quotes are indented under it.
            problems.append(f"Cannot read this line under Claims: {line}")
    disagreements = [match.group(1) for match in map(IDEA_DISAGREEMENT.match, sections.get("Where this comes from", []))
                     if match]
    history = [match.groups() for match in map(HISTORY_LINE.match, sections.get("History", [])) if match]
    return Recommendation(read_title(text), read_fields(header), sections, claims, disagreements, history, problems)


def topics_of(topics, idea):
    return [topic for topic in topics if topic.idea == idea]


def claims_of(topic):
    return [*topic.claims_for, *topic.claims_against, *topic.claims_on_method]


def side_of(topics, disagreement):
    """The side these topics are on together, BOTH when they differ, or None when it affects none of them."""
    sides = {disagreement.affects[topic.number] for topic in topics if topic.number in disagreement.affects}
    if not sides:
        return None
    return sides.pop() if len(sides) == 1 else BOTH


def missing_columns(section, wanted, columns):
    return [f'The table under {section} has no "{column}" column' for column in wanted if column not in columns]


def repeated(values):
    return sorted({value for value in values if values.count(value) > 1})
