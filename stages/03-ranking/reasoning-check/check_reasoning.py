"""Check that a ranking run's reasoning file leaves nothing out, and agrees with its shortlist.

Usage: python3 -I stages/03-ranking/reasoning-check/check_reasoning.py <subject folder> <name>

<name> is the run's, such as 2027-01-10. Run it before the shortlist is written, when it also
compares the sources with parsing's index, and again after, when it compares the two files and
prints how each idea's position changed. Opens files for reading only and never goes online.
Exit codes: 0 complete; 1 problems, with a line for each; 2 the check could not run, and the
message says why. It cannot tell whether a claim was put in the right place, or whether there is
a disagreement nobody wrote down. stages/03-ranking/references/reasoning.md describes the file.
"""
import re
import sys
from collections import namedtuple
from itertools import chain
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools" / "records"))
from findings import read_whole_claims
from ranking import (
    BOTH,
    COMPARISON,
    EXPLORE,
    LABELS,
    MOVES,
    RUN_NAME,
    SECTION_OF,
    SOURCES,
    STATUSES,
    TOGETHER,
    TYPES,
    UNPLACED,
    UNREAD_ENTRY,
    claims_of,
    read_line_topics,
    read_mentions,
    read_reasoning,
    read_recommendation,
    read_shortlist,
    references,
    repeated,
    run_order,
    side_of,
    topics_of,
)
from records import read_index, say

REJECTED = " (rejected)"
FIRST_WORDS = {
    "Effect": ("High", "Medium", "Low", "Unknown"),
    "Evidence": ("Measured", "Confirmed online", "Several sources", "One source", "No source"),
    "Cost of the first step": ("Low", "Medium", "High"),
}
CAUSES = ("New source", "New project figure", "Corrected fact", "Your decision", "Not in this run", "Judged again")
RUN_DISAGREEMENT = re.compile(r"(D\d+) in reasoning/(\S+)\.md, (\w+)\. (.*)$")
NO_DISAGREEMENT = re.compile(r"none found in reasoning/(\S+)\.md\.?$")

# earlier is the shortlist this run is compared with, or None. shortlist is None until this run's is written.
Run = namedtuple("Run", "folder name reasoning shortlist earlier")
# One line of a shortlist: name is how others refer to it, and mentions the disagreements it names.
Entry = namedtuple("Entry", "name section topics mentions")


class CannotRun(Exception):
    """A file the check needs is missing or cannot be read."""


def main(argv):
    if len(argv) != 2:
        say("Usage: check_reasoning.py <subject folder> <name>", sys.stderr)
        return 2
    try:
        run, problems = load_run(Path(argv[0]).expanduser(), argv[1])
        claims, unread = stored_claims(run)
        problems += unread + check(run, claims)
    except CannotRun as error:
        say(f"The check did not run: {error}", sys.stderr)
        return 2
    for problem in problems:
        say(problem, sys.stdout)
    if problems:
        say(f"{len(problems)} problem(s) in the reasoning for {run.name}", sys.stdout)
        return 1
    for line in position_changes(run) if run.shortlist else []:
        say(line, sys.stdout)
    count = sum(len(numbers) for numbers in claims.values())
    compared = "and the shortlist agrees" if run.shortlist else "and the shortlist can be written"
    say(f"Complete: each of the {count} claims has a place, {compared}. Whether it is the right place, and whether "
        "a disagreement was missed, is for you to judge.", sys.stdout)
    return 0


def check(run, claims):
    problems = [
        *source_problems(run, claims),
        *claim_problems(run, claims),
        *topic_problems(run),
        *disagreement_problems(run),
        *summary_problems(run),
        *comparison_problems(run),
        *move_problems(run),
    ]
    for idea in explored(run):
        problems += idea_problems(run, idea)
    return problems + (shortlist_problems(run) if run.shortlist else index_problems(run))


# Reading the files


def load_run(folder, name):
    """The run, and a problem for each line in its own files that cannot be read."""
    ranking = folder / "03-ranking"
    reasoning = read_reasoning(read_needed(ranking / "reasoning" / f"{name}.md"))
    problems = [*reasoning.problems]
    shortlist = None
    if (ranking / "shortlists" / f"{name}.md").exists():
        shortlist = read_shortlist(read_needed(ranking / "shortlists" / f"{name}.md"))
        problems += [f"Shortlist: {problem}" for problem in shortlist.problems]
    compared_with = reasoning.fields.get("Compared with", "")
    before = [path.stem for path in (ranking / "shortlists").glob("*.md")
              if RUN_NAME.match(path.stem) and run_order(path.stem) < run_order(name)]
    newest = max(before, key=run_order, default="none")
    if compared_with != newest:
        problems.append(f'Compared with says "{compared_with}", but the newest earlier shortlist is {newest}')
    earlier = read_shortlist(read_needed(ranking / "shortlists" / f"{newest}.md")) if before else None
    if earlier:  # An older shortlist may lack sections, but an entry that cannot be read would hide a move.
        problems += [f"Shortlist {newest}: {problem}" for problem in earlier.problems if problem.startswith(UNREAD_ENTRY)]
    return Run(folder, name, reasoning, shortlist, earlier), problems


def read_needed(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise CannotRun(f"{path} cannot be read as text: it is not UTF-8") from None
    except OSError as error:
        raise CannotRun(f"{path} cannot be read: {error.strerror}") from None


def stored_claims(run):
    """The claim numbers in each findings file the run read, by source, and the claims whose number cannot be used.

    A source whose file is gone is left out.
    """
    claims, problems = {}, []
    for source, file in run.reasoning.sources.items():
        path = run.folder / "02-parsing" / "findings" / source / file
        if path.is_file():
            found, unread = read_whole_claims(read_needed(path))
            claims[source] = {claim.number for claim in found}
            problems += [f"{source}, {file}: {problem}" for problem in unread]
    return claims, problems


def recommendation(run, idea):
    """The idea's file, or None when it has none."""
    path = run.folder / "03-ranking" / "recommendations" / f"{idea}.md"
    return read_recommendation(read_needed(path)) if path.is_file() else None


def explored(run):
    """The ideas this run put under Explore, in the order its topics name them."""
    return list(dict.fromkeys(topic.idea for topic in run.reasoning.topics if topic.group == EXPLORE and topic.idea))


# What the run read, and where each claim went


def source_problems(run, claims):
    return [f"{source}, {file} is under {SOURCES}, but there is no such findings file, or it holds no claims"
            for source, file in run.reasoning.sources.items() if not claims.get(source)]


def index_problems(run):
    """Compared only before the shortlist exists: a source parsed or rejected later must not fail a finished run."""
    in_use, rejected, problems = {}, set(), []
    for row in read_index(read_needed(run.folder / "02-parsing" / "INDEX.md")).rows:
        if len(row) < 5:
            problems.append(f"Parsing's index has a row that cannot be read: {' | '.join(row)}")
        elif row[4].endswith(REJECTED):
            rejected.add(row[0])
        else:
            in_use[row[0]] = Path(row[2]).name
    for source, file in in_use.items():
        listed = run.reasoning.sources.get(source)
        if listed is None:
            problems.append(f"{source} is in parsing's index, but not under {SOURCES}")
        elif listed != file:
            problems.append(f"{source} is under {SOURCES} with {listed}, but parsing's index names {file}")
    for source in run.reasoning.sources:
        if source in rejected:
            problems.append(f"{source} is under {SOURCES}, but its findings were rejected")
        elif source not in in_use:
            problems.append(f"{source} is under {SOURCES}, but not in parsing's index")
    return problems


def claim_problems(run, claims):
    reasoning = run.reasoning
    in_topics = {claim for topic in reasoning.topics for claim in claims_of(topic)}
    unplaced = {claim for group in reasoning.unplaced for claim in group.claims}
    places = [
        *((topic.number, claims_of(topic)) for topic in reasoning.topics),
        *((f"{found.number}, side {name},", side) for found in reasoning.disagreements for name, side in found.sides.items()),
        *((UNPLACED, group.claims) for group in reasoning.unplaced),
    ]
    problems = []
    for place, named in places:
        for source, number in named:
            if source not in reasoning.sources:
                problems.append(f"{place} names {source} {number}, but {source} is not under {SOURCES}")
            elif claims.get(source) and number not in claims[source]:
                problems.append(f"{place} names {source} {number}, but its findings hold no claim {number}")
    for source, numbers in claims.items():
        missing = sorted(number for number in numbers if (source, number) not in in_topics | unplaced)
        if missing:
            problems.append(f"No place for {source} {listing(missing)}: put each in a topic or under {UNPLACED}")
    for source, number in sorted(in_topics & unplaced):
        problems.append(f"{source} {number} is both in a topic and under {UNPLACED}")
    return problems


def topic_problems(run):
    problems, sections = [], {}
    in_disagreement = {number for found in run.reasoning.disagreements for number in found.affects}
    for topic in run.reasoning.topics:
        if topic.group is None:
            problems.append(f'{topic.number}: "{topic.went}" is not a place a topic can go')
            continue
        if topic.idea:
            sections.setdefault(topic.idea, {}).setdefault(SECTION_OF[topic.group], topic.number)
            if recommendation(run, topic.idea) is None:
                problems.append(f"{topic.number}: there is no recommendation file {topic.idea}.md")
        elif topic.group == EXPLORE:
            problems.append(f"{topic.number} is under Explore, but names no recommendation file")
        opposed = any(one[0] != other[0] for one in topic.claims_for for other in topic.claims_against)
        if opposed and topic.number not in in_disagreement | run.reasoning.no_conflict:
            problems.append(f"{topic.number} has claims for and against it from different sources, but is in no "
                            'disagreement and has no "no conflict" line')
    for idea, found in sections.items():
        if len(found) > 1:
            places = listing(f"{section} ({number})" for section, number in found.items())
            problems.append(f"{idea} is in more than one group: {places}")
    return problems


def disagreement_problems(run):
    topics = {topic.number: topic for topic in run.reasoning.topics}
    problems = []
    for found in run.reasoning.disagreements:
        if found.label not in LABELS:
            problems.append(f'{found.number}: "{found.label}" is not a label. Use {listing(LABELS, "or")}')
        elif not found.detail:
            problems.append(f'{found.number}: "{found.label}" needs the text that references/reasoning.md asks for after it')
        problems += [f"{found.number}: side {name} has no claims" for name, claims in found.sides.items() if not claims]
        for number, topic in topics.items():
            holds = {*topic.claims_for, *topic.claims_against}
            if number not in found.affects and any(holds & {*claims} for claims in found.sides.values()):
                problems.append(f"{found.number} does not say that it affects {number}, which holds one of its claims")
        for number, side in found.affects.items():
            if number not in topics:
                problems.append(f"{found.number} affects {number}, but there is no such topic")
            elif not {*topics[number].claims_for, *topics[number].claims_against} & {*chain(*found.sides.values())}:
                problems.append(f"{found.number} says that it affects {number}, which holds none of its claims for or against")
            elif side != side_from_claims(topics[number], found):
                problems.append(f"{found.number} puts {number} on side {side}, but its Claims for put it on "
                                f"{side_from_claims(topics[number], found)}")
    for number in sorted(run.reasoning.no_conflict - topics.keys()):
        problems.append(f"{number} has a no conflict line, but there is no such topic")
    return problems


def summary_problems(run):
    known = {each.number for each in [*run.reasoning.topics, *run.reasoning.disagreements]}
    return [f"{TOGETHER} names {name}, but there is no such {'topic' if name.startswith('T') else 'disagreement'}"
            for name in references(run.reasoning.sections.get(TOGETHER, [])) if name not in known]


def side_from_claims(topic, disagreement):
    sides = [name for name, claims in disagreement.sides.items() if {*topic.claims_for} & {*claims}]
    return sides[0] if len(sides) == 1 else BOTH


def comparison_problems(run):
    wanted = {topic.idea or topic.number for topic in run.reasoning.topics if topic.group == EXPLORE or topic.candidate}
    known = {name for topic in run.reasoning.topics for name in (topic.idea, topic.number) if name}
    compared = run.reasoning.comparison
    problems = [f"{name} is a candidate, but has no row under {COMPARISON}" for name in sorted(wanted - compared.keys())]
    problems += [f'"{name}" under {COMPARISON} is no idea or topic of this run' for name in compared if name not in known]
    for name, row in compared.items():
        for column, words in FIRST_WORDS.items():
            if not re.match(rf"(?:{'|'.join(words)})(?![\w-])", row.get(column, "")):
                problems.append(f'{name}: {column} says "{row.get(column, "")}". Start it with {listing(words, "or")}')
    return problems


def move_problems(run):
    moves = run.reasoning.moves
    wanted = dict.fromkeys([*explored(run), *(entry.idea for entry in run.earlier.explore)]) if run.earlier else ()
    known = {*wanted, *(topic.idea for topic in run.reasoning.topics)}
    return [
        *(f"{idea} is missing from {MOVES}" for idea in wanted if idea not in moves),
        *(f"{idea} is under {MOVES}, but is no idea of this run or the one before" for idea in moves if idea not in known),
        *(f'{idea}: "{cause}" is not a cause. Use {listing(CAUSES, "or")}' for idea, (cause, _) in moves.items()
          if cause not in CAUSES),
    ]


# The recommendation file of each Explore entry


def idea_problems(run, idea):
    file = recommendation(run, idea)
    if file is None:  # Reported with its topic.
        return []
    topics = [topic for topic in topics_of(run.reasoning.topics, idea) if topic.group == EXPLORE]
    held = {(source, run.reasoning.sources.get(source), number)
            for topic in topics for source, number in claims_of(topic)}
    problems = [f"{idea}.md cites {claim.source}, {claim.file}, claim {claim.number}, which none of its topics holds"
                for claim in file.claims if claim[:3] not in held]
    problems += [f"{idea}.md: {problem}" for problem in file.problems]
    if not file.claims and not file.problems:
        problems.append(f"{idea}.md names no claim it rests on")
    if file.fields.get("Status") not in STATUSES:
        problems.append(f'{idea}.md: its Status is "{file.fields.get("Status", "")}". Use {listing(STATUSES, "or")}')
    if file.fields.get("Type") not in TYPES:
        problems.append(f'{idea}.md: its Type is "{file.fields.get("Type", "")}". Use {listing(TYPES, "or")}')
    # A file the owner has decided on stays as it was.
    if file.fields.get("Status") == "suggested":
        problems += disagreement_line_problems(run, idea, file, topics)
    return problems


def disagreement_line_problems(run, idea, file, topics):
    if not file.disagreements:
        return [f'{idea}.md has no "Sources disagree" line']
    named, problems = {}, []
    for line in file.disagreements:
        none, one = NO_DISAGREEMENT.match(line), RUN_DISAGREEMENT.match(line)
        if not none and not one:
            problems.append(f"{idea}.md: cannot read its Sources disagree line: {line}")
        elif (none.group(1) if none else one.group(2)) != run.name:
            problems.append(f"{idea}.md: its Sources disagree line does not name reasoning/{run.name}.md: {line}")
        elif one:
            number, _, label, rest = one.groups()
            if number in named:
                problems.append(f"{idea}.md has more than one Sources disagree line for {number}")
            named[number] = (label, side_in(rest, run, number))
    if problems:
        return problems
    expected = {found.number: (found.label, side_of(topics, found)) for found in run.reasoning.disagreements
                if side_of(topics, found)}
    for number, (label, side) in expected.items():
        if number not in named:
            problems.append(f"{idea}.md does not name {number}, which affects it")
        elif named[number] != (label, side):
            problems.append(f"{idea}.md says {number} is {named[number][0]} and the idea is on {named[number][1]}; "
                            f"the reasoning file says {label} and {side}")
    return problems + [f"{idea}.md names {number}, which does not affect it" for number in named if number not in expected]


def side_in(text, run, number):
    """The side named after the last "This idea is on", or "no side"."""
    _, found, said = text.rpartition("This idea is on ")
    sides = [name for each in run.reasoning.disagreements if each.number == number for name in each.sides]
    for name in sorted([*sides, BOTH], key=len, reverse=True):
        if found and re.match(rf"{re.escape(name)}(?!\w)", said):
            return name
    return "no side"


# The shortlist, once it is written


def shortlist_problems(run):
    entries, problems = read_entries(run)
    problems += place_problems(run, entries)
    for entry in entries:
        problems += entry_problems(run, entry, entries)
    for suggestion in run.shortlist.explore:
        file = recommendation(run, suggestion.idea)
        if file and suggestion.type != file.fields.get("Type"):
            problems.append(f'Shortlist: Explore {suggestion.position} has the type "{suggestion.type}"; '
                            f'{suggestion.idea}.md says "{file.fields.get("Type", "")}"')
    return problems


def read_entries(run):
    """Each line of the shortlist as an Entry, and a problem for each that cannot be matched to a topic."""
    entries, problems = [], []
    topics = {topic.number: topic for topic in run.reasoning.topics}
    for suggestion in run.shortlist.explore:
        name = f"Explore {suggestion.position}"
        mentions, unread = read_mentions(suggestion.disagreement)
        problems += [f'Shortlist: {name}: cannot read its disagreement: "{part}"' for part in unread]
        own = [topic for topic in topics_of(run.reasoning.topics, suggestion.idea) if topic.group == EXPLORE]
        if not own:
            problems.append(f"Shortlist: {name} is {suggestion.idea}, which the reasoning file does not put under Explore")
        entries.append(Entry(name, EXPLORE, own, mentions))
    for section, lines in run.shortlist.lines.items():
        for line in lines:
            numbers, mentions, unread = read_line_topics(line)
            start = line if len(line) < 80 else line[:77] + "..."
            problems += [f'Shortlist: cannot read "{part}" in: {start}' for part in unread]
            problems += [f"Shortlist: {number} is no topic of this run: {start}" for number in numbers if number not in topics]
            own = [topics[number] for number in numbers if number in topics]
            if own:
                entries.append(Entry(listing(numbers), section, own, mentions))
            problems += misplaced_ideas(run, section, line, own)
    return entries, problems


def misplaced_ideas(run, section, line, own):
    """An idea the line links must be its topics' own. A line without one may link any idea this run put in no other group."""
    linked = dict.fromkeys(re.findall(r"recommendations/([\w.-]+)\.md", line))
    ideas = {topic.idea for topic in own if topic.idea}
    if ideas:
        return [f"Shortlist: a line for {listing(topic.number for topic in own)} links {idea}, which is not its idea"
                for idea in linked if idea not in ideas]
    missing = [f"Shortlist: a line under {section} links {idea}, but there is no recommendation file {idea}.md"
               for idea in linked if recommendation(run, idea) is None]
    return missing + [
        f"Shortlist: {idea} is under {section}; the reasoning file puts it under {SECTION_OF[topic.group]}"
        for idea in linked
        for topic in topics_of(run.reasoning.topics, idea)[:1]
        if topic.group and SECTION_OF[topic.group] != section]


def place_problems(run, entries):
    problems = []
    for topic in run.reasoning.topics:
        if topic.group is None:
            continue
        section = SECTION_OF[topic.group]
        found = [entry.section for entry in entries if topic in entry.topics]
        if not found:
            problems.append(f"Shortlist: {topic.number} belongs under {section}, but is not in it")
        elif found != [section]:
            problems.append(f"Shortlist: {topic.number} is under {listing(found)}; "
                            f"the reasoning file puts it once under {section}")
    return problems


def entry_problems(run, entry, entries):
    problems = []
    named = {mention.number: mention for mention in entry.mentions}
    problems += [f"Shortlist: {entry.name} names {number} more than once"
                 for number in repeated([mention.number for mention in entry.mentions])]
    affecting = {found.number: found for found in run.reasoning.disagreements if side_of(entry.topics, found)}
    for number in sorted(named.keys() - affecting.keys()):
        problems.append(f"Shortlist: {entry.name} names {number}, which does not affect it")
    for number, found in affecting.items():
        if number not in named:
            problems.append(f"Shortlist: {entry.name} does not name {number}, which affects it")
            continue
        if named[number].label != found.label:
            problems.append(f"Shortlist: {entry.name} says {number} is {named[number].label}; "
                            f"the reasoning file says {found.label}")
        opposite = opposite_entries(entry, found, entries)
        for other in opposite:
            if not refers_to(named[number].others, other):
                problems.append(f"Shortlist: {entry.name} does not name {other.name}, on the other side of {number}")
        for name in sorted(named[number].others, key=str):
            if not any(refers_to({name}, other) for other in opposite):
                shown = f"Explore {name[1]}" if name[0] == EXPLORE else name[1]
                problems.append(f"Shortlist: {entry.name} names {shown}, which is not on the other side of {number}")
    return problems


def opposite_entries(entry, disagreement, entries):
    """The entries on the other side. One that is on both sides is opposite nothing."""
    side = side_of(entry.topics, disagreement)
    if side == BOTH:
        return []
    return [other for other in entries if side_of(other.topics, disagreement) not in (None, BOTH, side)]


def refers_to(names, entry):
    if entry.section == EXPLORE:
        return (EXPLORE, int(entry.name.split()[1])) in names
    return any(("T", topic.number) in names for topic in entry.topics)


def position_changes(run):
    now = {suggestion.idea: suggestion.position for suggestion in run.shortlist.explore}
    before = {suggestion.idea: suggestion.position for suggestion in run.earlier.explore} if run.earlier else {}
    return [f"{idea}: was {before.get(idea, 'not listed')}, now {now.get(idea, 'not listed')}" for idea in {**now, **before}]


def listing(values, last="and"):
    *most, final = map(str, values)
    return f"{', '.join(most)} {last} {final}" if most else final


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
