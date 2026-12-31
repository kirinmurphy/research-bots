"""Read what parsing, ranking and research stored for each subject, and work out the links between them.

Used by build_viewer.py, which puts the result in the page. The stages store most links in one
direction; here each item gets both: what it came from and what it led to. Reads only the files
the stages' contracts name, and never raises for one it cannot read: that file is named, and the
rest is built.

What the page gets:

    subjects   for each subject its counts, runs, ideas and answers, and what waits for the owner
    items      every claim, run, idea and answer, by its address inside the page
    sources    the claims each stored source led to, by the source's id
    problems   files that could not be read, or only in part
    broken     links that lead nowhere

An item's "from" and "to" are groups of links: {"label", "links", "text"}. A link is {"text",
"to", "note"}, where "to" is an address, or None for one that has nowhere to go.
"""
import os
import re
from collections import Counter
from urllib.parse import quote

from findings import find_quote, read_whole_claims
from ranking import (
    BOTH,
    DISAGREEMENTS,
    EXPLORE,
    RUN_NAME,
    SOURCES,
    TOPICS,
    UNPLACED,
    is_settled,
    left_positions,
    read_reasoning,
    read_recommendation,
    read_sections,
    read_shortlist,
    reopened_since,
    run_order,
    side_of,
    topics_of,
)
from records import read_fields, read_index, read_title

INTAKE = "01-intake"
REJECTED = " (rejected)"
FINDINGS_FILE = re.compile(r"findings(?:-\d{4}-\d{2}-\d{2}(?:-\d+)?)?\.md$")
# A Markdown link to a file, or a stored file's path standing in the text.
FILE_LINK = re.compile(
    r"\[([^\]\n]*)\]\((?!https?:|#)([^)\s]+)\)"
    r"|(?<![\w/(`\[])((?:\.\./)*(?:0\d-[a-z]+/)?(?:shortlists|reasoning|recommendations|answers)/[\w.-]+\.md)")
STORED_FILE = re.compile(r"(shortlists|reasoning|recommendations|answers)/([\w.-]+)\.md$")
VIEW_OF_FOLDER = {"shortlists": "runs", "reasoning": "runs", "recommendations": "ideas", "answers": "research"}
STAGE_OF_FOLDER = {"shortlists": "03-ranking", "reasoning": "03-ranking", "recommendations": "03-ranking", "answers": "04-research"}
NOT_A_DECISION = ("suggested", "not suggested", "first step rewritten")
LABEL_WORDS = {
    "depends": "Both hold, under different conditions",
    "superseded": "One side has been replaced",
    "unresolved": "Not settled",
}


def load_later_stages(storage, copies):
    page = {"subjects": [], "items": {}, "sources": {copy["id"]: [] for copy in copies}, "problems": [], "broken": []}
    texts = {copy["id"]: copy["text"] or {} for copy in copies}
    for folder in find_subjects(storage, page["problems"]):
        subject = Subject(folder, texts, page["problems"], page["broken"])
        page["subjects"].append(subject.summary())
        page["items"].update(subject.items())
        for source, groups in subject.claims_by_source().items():
            page["sources"].setdefault(source, []).extend(groups)
    return page


def find_subjects(storage, problems):
    """The folders directly inside storage that hold subject.md or 02-parsing/, as setup/AGENTS.md says."""
    subjects = []
    for folder in sorted(path for path in storage.iterdir() if not path.name.startswith(".") and path.name != INTAKE):
        if not os.path.isdir(folder):
            continue
        try:
            names = set(os.listdir(folder))
            os.stat(os.path.join(folder, "."))  # raises when it can be listed but not entered
        except OSError as error:
            problems.append(problem(folder, error))
            continue
        if names & {"subject.md", "02-parsing"}:
            subjects.append(folder)
    return subjects


def problem(path, error):
    return {"path": str(path), "reason": getattr(error, "strerror", None) or str(error)}


def address(*parts):
    return "#/" + "/".join(quote(str(part), safe="") for part in parts)


def link(text, to=None, note=""):
    return {"text": text, "to": to, "note": note}


def group(label, links=(), text=""):
    return {"label": label, "links": list(links), "text": text}


class Subject:
    """One subject's files, read once, and the items made from them."""

    def __init__(self, folder, texts, problems, broken):
        self.folder, self.name, self.texts = folder, folder.name, texts
        self.problems, self.broken = problems, broken
        self.unreadable = set()
        self.parsing_index = folder / "02-parsing" / "INDEX.md"
        self.in_use, self.rejected = self.read_parsing_index()
        self.findings = self.read_findings()
        self.compare_findings_with_the_index()
        ranking = folder / "03-ranking"
        self.reasonings = self.read_each(ranking / "reasoning", read_reasoning, RUN_NAME)
        self.shortlists = self.read_each(ranking / "shortlists", read_shortlist, RUN_NAME)
        self.ideas = self.read_each(ranking / "recommendations", read_recommendation)
        self.answers = self.read_each(folder / "04-research" / "answers", read_answer)
        self.runs = sorted({*self.reasonings, *self.shortlists}, key=run_order)

    # Reading

    def read(self, path):
        """The file's text, or None with the reason noted. A missing file is an empty text."""
        try:
            return path.read_text(encoding="utf-8-sig", errors="replace")
        except (FileNotFoundError, NotADirectoryError):
            return ""
        except OSError as error:
            self.problems.append(problem(path, error))
            self.unreadable.add(path)
            return None

    def files(self, folder):
        try:
            return sorted(path for path in folder.iterdir() if not path.name.startswith("."))
        except (FileNotFoundError, NotADirectoryError):
            return []
        except OSError as error:
            self.problems.append(problem(folder, error))
            self.unreadable.add(folder)
            return []

    def read_each(self, folder, reader, names=None):
        """What reader makes of each Markdown file in folder, by the file's name without .md."""
        found = {}
        for path in self.files(folder):
            if path.suffix != ".md" or os.path.isdir(path) or (names and not names.match(path.stem)):
                continue
            text = self.read(path)
            if text is None:
                continue
            found[path.stem] = read = reader(text)
            unread = [*getattr(read, "problems", []), *([] if names or read_title(text) else ["it has no heading"])]
            self.problems += [{"path": str(path), "reason": reason} for reason in unread]
        return found

    def read_parsing_index(self):
        """The findings file each source's row names, and the sources whose findings were rejected."""
        rows = [row for row in read_index(self.read(self.parsing_index) or "").rows if len(row) >= 5]
        return ({row[0]: row[2].rpartition("/")[2] for row in rows}, {row[0] for row in rows if row[4].endswith(REJECTED)})

    def read_findings(self):
        """Each findings file's fields and claims, by (source, file name)."""
        findings = {}
        for folder in self.files(self.folder / "02-parsing" / "findings"):
            for path in self.files(folder) if os.path.isdir(folder) else []:
                if not FINDINGS_FILE.match(path.name):
                    continue
                text = self.read(path)
                if text is None:
                    continue
                claims, unread = read_whole_claims(text)
                self.problems += [{"path": str(path), "reason": reason} for reason in unread]
                if not claims and not unread:
                    self.problems.append({"path": str(path), "reason": "it holds no claims"})
                findings[folder.name, path.name] = (
                    read_fields(text.partition("\n## ")[0]), {claim.number: claim for claim in claims})
        return findings

    def compare_findings_with_the_index(self):
        """The overview counts what is both stored and in the index, so what only one of them has must not go unseen."""
        if self.parsing_index in self.unreadable:
            return
        folder = self.folder / "02-parsing" / "findings"
        self.problems += [{"path": str(folder / source), "reason": "parsing's index has no row for it"}
                          for source in dict.fromkeys(source for source, _ in self.findings) if source not in self.in_use]
        self.problems += [{"path": str(folder / source / file), "reason": "parsing's index names it, but there is no such findings file"}
                          for source, file in self.in_use.items() if (source, file) not in self.findings
                          and not {folder, folder / source, folder / source / file} & self.unreadable]

    # Links

    def link_to(self, view, name, text, where, note=""):
        """A link to one of this subject's runs, ideas or answers. One that leads nowhere is noted with where it stands."""
        stored = {"runs": self.runs, "ideas": self.ideas, "research": self.answers}[view]
        if name in stored:
            return link(text, address("subjects", self.name, view, name), note)
        return self.lost(where, name, text)

    def link_to_claim(self, source, file, number, where, with_text=False, note=""):
        short = f"{source} {number}"
        claims = self.findings.get((source, file), ({}, {}))[1]
        if number in claims:
            text = f"{number}. {claims[number].text}" if with_text else short
            return link(text, self.claim_address(source, file, number), note or ("" if with_text else claims[number].text))
        return self.lost(where, f"{source}, {file or 'no findings file named'}, claim {number}", short)

    def link_to_source(self, source, where, note=""):
        if source in self.texts:
            return link(source, address("sources", source), note)
        return self.lost(where, source, source)

    def lost(self, where, target, text):
        entry = {"path": str(where), "target": target}
        if entry not in self.broken:
            self.broken.append(entry)
        return link(text, None, "leads nowhere")

    def claim_address(self, source, file, number):
        return address("subjects", self.name, "claims", source, file, number)

    def with_links(self, text, where):
        """The Markdown with links to stored files turned into addresses on the page."""
        def replace(match):
            label, target = (match.group(1), match.group(2)) if match.group(2) else (match.group(3), match.group(3))
            stored = STORED_FILE.search(target)
            if not stored:
                return f"{label} ({target})"
            if self.names_stored_file(target, stored, where, is_link=bool(match.group(2))):
                found = self.link_to(VIEW_OF_FOLDER[stored.group(1)], stored.group(2), label, where)
            else:
                found = self.lost(where, target, label)
            return f"[{label}]({found['to']})" if found["to"] else f"{label} (this link leads nowhere: {target})"
        return FILE_LINK.sub(replace, text)

    def names_stored_file(self, target, stored, where, is_link):
        """Whether target is the place this subject keeps such a file, and the file is there.

        A link starts from the folder of the file it stands in. A path in the text starts from the
        subject folder or its stage's, unless it begins with "../".
        """
        folder, name = stored.groups()
        path = self.path(STAGE_OF_FOLDER[folder], folder, name)
        # A run has a page when only one of its two files is there, so the page alone does not show that this one is.
        kept = {"shortlists": self.shortlists, "reasoning": self.reasonings, "recommendations": self.ideas, "answers": self.answers}
        if name not in kept[folder] and path not in self.unreadable:
            return False
        if is_link or target.startswith("../"):
            return os.path.normpath(where.parent / target) == os.path.normpath(path)
        return target in (f"{folder}/{name}.md", f"{STAGE_OF_FOLDER[folder]}/{folder}/{name}.md")

    def sections(self, path, sections, leave_out=()):
        return [{"kind": "text", "heading": heading, "text": self.with_links("\n".join(lines).strip(), path)}
                for heading, lines in sections.items() if heading not in leave_out]

    # What a run says

    def path(self, *parts):
        return self.folder.joinpath(*parts[:-1], f"{parts[-1]}.md")

    def reasoning_path(self, run):
        return self.path("03-ranking", "reasoning", run)

    def shortlist_path(self, run):
        return self.path("03-ranking", "shortlists", run)

    def topics(self, run):
        return self.reasonings[run].topics if run in self.reasonings else []

    def explore(self, run):
        return self.shortlists[run].explore if run in self.shortlists else []

    def sources_read(self, run):
        """The findings file the run read for each source."""
        return self.kept_in(run).sources

    def kept_in(self, run):
        """The file that lists the run's sources: runs before reasoning files list them in the shortlist."""
        return self.reasonings.get(run) or self.shortlists[run]

    def reasoning_is_unreadable(self, run):
        return bool({self.reasoning_path(run), self.reasoning_path(run).parent} & self.unreadable)

    def may_have_read_more(self):
        """Whether a file that could not be read, or only in part, may hide that a run read a claim."""
        reasoning, shortlists = self.folder / "03-ranking" / "reasoning", self.folder / "03-ranking" / "shortlists"
        hidden = any(path in (reasoning, shortlists) or path.parent == reasoning
                     or (path.parent == shortlists and path.stem not in self.reasonings) for path in self.unreadable)
        return hidden or any(not self.sources_read(run) or any(SOURCES in reason for reason in self.kept_in(run).problems)
                             for run in self.runs)

    def positions(self, run):
        return {suggestion.idea: suggestion.position for suggestion in self.explore(run)}

    def newest(self):
        """The newest run that has a shortlist, or None."""
        finished = [run for run in self.runs if run in self.shortlists]
        return finished[-1] if finished else None

    # Items

    def items(self):
        return {
            **{self.claim_address(source, file, number): self.claim_item(source, file, claim)
               for (source, file), (_, claims) in self.findings.items() for number, claim in claims.items()},
            **{address("subjects", self.name, "runs", run): self.run_item(run) for run in self.runs},
            **{address("subjects", self.name, "ideas", name): self.idea_item(name) for name in self.ideas},
            **{address("subjects", self.name, "research", name): self.answer_item(name) for name in self.answers},
        }

    def item(self, kind, title, facts, came_from, led_to, **more):
        return {"kind": kind, "subject": self.name, "title": title, "facts": [fact for fact in facts if fact],
                "from": came_from, "to": led_to, **more}

    # A claim

    def claim_item(self, source, file, claim):
        fields, _ = self.findings[source, file]
        where = self.path("02-parsing", "findings", source, file[:-3])
        text = self.texts.get(source, {})
        content = text.get("content") if text.get("name") == fields.get("File") else None
        quotes = []
        for words in claim.quotes:
            place = find_quote(words, content) if content else None
            if content and place is None:
                self.lost(where, f"the quote of claim {claim.number} in the stored text", "")
            quotes.append({"text": words, "at": place and [utf16_length(content[:end]) for end in place]})
        warnings = []
        if self.in_use.get(source) != file:
            warnings.append("These findings are not the ones in use: parsing's index names another file, or none.")
        elif source in self.rejected:
            warnings.append("You rejected these findings, so ranking skips them.")
        header = [[name, value] for name, value in fields.items() if name not in ("Source", "File")]
        return self.item(
            "claim", claim.text, [f"Claim {claim.number}", f"{source}, {file}"],
            [group("Source", [self.link_to_source(source, where, marked_quotes(quotes))])],
            self.claim_led_to(source, file, claim.number),
            source=source, quotes=quotes, fields=[*map(list, claim.fields), *header], warnings=warnings)

    def claim_led_to(self, source, file, number):
        citing = [name for name, idea in self.ideas.items() if (source, file, number) in {each[:3] for each in idea.claims}]
        groups, unrecorded = [], []
        for run in reversed(self.runs):
            if self.sources_read(run).get(source) != file:
                continue
            if run in self.reasonings:
                groups.append(self.claim_in_run(run, (source, number)))
            elif not self.reasoning_is_unreadable(run):
                unrecorded.append(link(f"Run of {run}", address("subjects", self.name, "runs", run)))
        if citing:
            groups.append(group("Ideas that quote it", [self.idea_link(name, "") for name in citing]))
        if unrecorded:
            groups.append(group("Read by runs that recorded no reasoning", unrecorded,
                                "" if citing else "What became of this claim was not recorded."))
        unranked = "Not known: which sources a ranking run read is missing or cannot be read" if self.may_have_read_more() else "Not ranked yet"
        return groups or [group("Ranking", text=unranked)]

    def claim_in_run(self, run, claim):
        reasoning, to = self.reasonings[run], address("subjects", self.name, "runs", run)
        links = []
        for topic in reasoning.topics:
            roles = [role for role, claims in (("for", topic.claims_for), ("against", topic.claims_against),
                                               ("on method", topic.claims_on_method)) if claim in claims]
            if roles:
                links.append(link(f"{topic.number}. {topic.title}", to, f"claim {' and '.join(roles)}; {topic.went}"))
                if topic.idea:
                    links.append(self.idea_link(topic.idea, self.reasoning_path(run)))
        links += [link(f"{found.number}. {found.question}", to, f"it is on the side {side}")
                  for found in reasoning.disagreements for side, claims in found.sides.items() if claim in claims]
        reasons = [each.reason for each in reasoning.unplaced if claim in each.claims]
        text = f"In no topic: {reasons[0]}" if reasons else "" if links else "The run gave this claim no place."
        return group(f"Run of {run}", unique(links), text)

    def idea_link(self, name, where, note=""):
        title = self.ideas[name].title if name in self.ideas else name
        return self.link_to("ideas", name, title, where, note)

    def claims_by_source(self):
        """For each source, a group of links to the claims this subject took from it, for each findings file."""
        groups = {}
        for (source, file), (_, claims) in self.findings.items():
            if self.in_use.get(source) != file:
                state = ", not in use"
            else:
                state = ", rejected" if source in self.rejected else ""
            label = self.name if file == "findings.md" and not state else f"{self.name} ({file}{state})"
            links = [link(f"{number}. {claim.text}", self.claim_address(source, file, number))
                     for number, claim in claims.items()]
            groups.setdefault(source, []).append(group(label, links))
        return groups

    # A run

    def run_item(self, run):
        reasoning, shortlist = self.reasonings.get(run), self.shortlists.get(run)
        warnings, blocks = [], []
        if shortlist:
            blocks += self.sections(self.shortlist_path(run), {
                f"Shortlist: {name}": lines for name, lines in shortlist.sections.items() if name != SOURCES})
        else:
            warnings.append("This run is unfinished: it has no shortlist.")
        if reasoning:
            blocks += self.reasoning_blocks(run)
        elif self.reasoning_is_unreadable(run):
            warnings.append("The reasoning for this run could not be read.")
        else:
            warnings.append("The reasoning was not recorded for this run.")
        fields = (shortlist or reasoning).fields
        path = self.shortlist_path(run) if run not in self.reasonings else self.reasoning_path(run)
        read = [self.link_to_source(source, path, f"{len(self.findings.get((source, file), ({}, {}))[1])} claims, {file}")
                for source, file in self.sources_read(run).items()]
        return self.item(
            "run", f"Ranking run of {run}",
            [f"Settled: {fields['Settled']}" if "Settled" in fields else "",
             f"Compared with {reasoning.fields.get('Compared with', 'nothing named')}" if reasoning else ""],
            [group("Sources read", read)], [group("Ideas", self.ideas_of_run(run))], warnings=warnings, blocks=blocks)

    def ideas_of_run(self, run):
        links = [self.idea_link(each.idea, self.shortlist_path(run), f"Explore {each.position}" + (f", {each.type}" if each.type else ""))
                 for each in self.explore(run)]
        listed = self.positions(run)
        others = {topic.idea: topic.went.partition(":")[0] for topic in self.topics(run) if topic.idea and topic.idea not in listed}
        # A quick check gets its file only once the owner decides, so only that file names the run.
        others.update({name: self.place_in(run, name) for name in self.ideas
                       if name not in listed and name not in others and run in self.runs_of(name)})
        return links + [self.idea_link(name, self.reasoning_path(run), went) for name, went in others.items()]

    def reasoning_blocks(self, run):
        """The reasoning file in its own order, with the parts that hold claims as linked data."""
        reasoning, where = self.reasonings[run], self.reasoning_path(run)
        def claim_links(claims):
            return [self.link_to_claim(source, reasoning.sources.get(source), number, where) for source, number in claims]
        linked = {
            DISAGREEMENTS: {"kind": "disagreements", "items": [
                {"title": f"{found.number}. {found.question}", "label": LABEL_WORDS.get(found.label, found.label),
                 "detail": found.detail, "basis": found.basis, "sides": self.sides(run, found, claim_links)}
                for found in reasoning.disagreements],
                "notes": [line[2:] for line in reasoning.sections.get(DISAGREEMENTS, []) if re.match(r"- (?:T\d+: no conflict|None)", line)]},
            TOPICS: {"kind": "topics", "items": [
                {"title": f"{topic.number}. {topic.title}", "project": topic.project, "went": topic.went,
                 "idea": self.idea_link(topic.idea, where) if topic.idea else None,
                 "for": claim_links(topic.claims_for), "against": claim_links(topic.claims_against),
                 "method": claim_links(topic.claims_on_method)} for topic in reasoning.topics]},
            UNPLACED: {"kind": "claims", "items": [
                {"title": each.reason, "claims": claim_links(each.claims)} for each in reasoning.unplaced]},
        }
        return [{**block, **linked.get(block["heading"], {})}
                for block in self.sections(where, reasoning.sections, leave_out=(SOURCES,))]

    def sides(self, run, disagreement, claim_links):
        topics = self.topics(run)
        entries = {name: [] for name in [*disagreement.sides, BOTH]}
        for suggestion in self.explore(run):
            own = [topic for topic in topics_of(topics, suggestion.idea) if topic.group == EXPLORE]
            side = side_of(own, disagreement)
            entries.get(side, []).append(self.idea_link(suggestion.idea, self.shortlist_path(run), f"Explore {suggestion.position}"))
        listed = self.positions(run)
        for topic in topics:
            if topic.number in disagreement.affects and not (topic.group == EXPLORE and topic.idea in listed):
                entries.get(disagreement.affects[topic.number], []).append(link(f"{topic.number}. {topic.title}", None, topic.went))
        sides = [{"name": name, "claims": claim_links(disagreement.sides.get(name, [])), "entries": entries[name]}
                 for name in entries]
        return [side for side in sides if side["name"] != BOTH or side["entries"]]

    # An idea

    def idea_item(self, name):
        idea, where = self.ideas[name], self.path("03-ranking", "recommendations", name)
        status = idea.fields.get("Status", "no status")
        claims = [self.link_to_claim(claim.source, claim.file, claim.number, where, with_text=True, note=claim.source)
                  for claim in idea.claims]
        runs = [self.link_to("runs", run, f"Run of {run}", where, self.place_in(run, name)) for run in self.runs_of(name)]
        answers = [self.answer_link(answer, where) for answer in self.answers_to(name)]
        decisions = [link(f"{date}: {FILE_LINK.sub(lambda match: match.group(1) or match.group(3), text)}")
                     for date, text in idea.history if not text.startswith(NOT_A_DECISION)]
        return self.item(
            "idea", idea.title or name,
            [f"Status: {status}", f"Type: {idea.fields['Type']}" if "Type" in idea.fields else "", idea.fields.get("Target", "")],
            [group("Claims", claims), group("Runs that listed it", runs)],
            [group("Research", answers, "" if answers else "None yet"),
             group("Your decision", decisions, "" if decisions else "Not made yet")],
            warnings=[], blocks=self.sections(where, idea.sections, leave_out=("History",)),
            history=[{"date": date, "text": self.with_links(text, where)} for date, text in idea.history])

    def runs_of(self, name):
        said = {run for _, text in self.ideas[name].history for run in re.findall(r"shortlists/([\w.-]+)\.md", text)}
        listing = {run for run in self.runs if name in self.positions(run) or topics_of(self.topics(run), name)}
        return sorted(said | listing, key=run_order)

    def place_in(self, run, name):
        if run not in self.runs:
            return ""
        if name in self.positions(run):
            return f"Explore {self.positions(run)[name]}"
        return next((topic.went.partition(":")[0] for topic in topics_of(self.topics(run), name)), "not under Explore")

    def answers_to(self, name):
        said = {answer for _, text in self.ideas[name].history for answer in re.findall(r"answers/([\w.-]+)\.md", text)}
        naming = {answer for answer, stored in self.answers.items() if stored["idea"] == name}
        return sorted(said | naming)

    # An answer

    def answer_link(self, answer, where):
        stored = self.answers.get(answer)
        return self.link_to("research", answer, stored["title"] if stored else answer, where,
                            f"Status: {stored['fields'].get('Status', 'none')}" if stored else "")

    def answer_item(self, name):
        answer, where = self.answers[name], self.path("04-research", "answers", name)
        ideas = {idea for idea in self.ideas if name in self.answers_to(idea)} | ({answer["idea"]} - {None})
        if not ideas:
            self.lost(where, f"the Suggestion line \"{answer['fields'].get('Suggestion', '')}\"", "")
        decision = [line[2:] for line in answer["sections"].get("Decision", []) if line.startswith("- ")]
        return self.item(
            "answer", answer["title"] or name,
            [f"Status: {answer['fields'].get('Status', 'none')}", f"Updated {answer['fields'].get('Updated', 'on no date given')}"],
            [group("The idea it is about", [self.idea_link(idea, where) for idea in sorted(ideas)])],
            [group("Your decision", [link(line) for line in decision], "" if decision else "Not made yet")],
            warnings=[], blocks=self.sections(where, answer["sections"]))

    # The overview

    def summary(self):
        statuses = Counter(idea.fields.get("Status", "no status") for idea in self.ideas.values())
        used = {(source, file): claims for (source, file), (_, claims) in self.findings.items() if self.in_use.get(source) == file}
        return {
            "name": self.name,
            "parsing": counted((len(used), "source parsed", "sources parsed"), (sum(map(len, used.values())), "claim", "claims")),
            "ranking": counted((len(self.runs), "run", "runs"), (len(self.ideas), "idea", "ideas"),
                               *((count, status, status) for status, count in statuses.items())),
            "research": counted((len(self.answers), "answer", "answers")),
            "waiting": self.waiting(),
            "runs": [link(run, address("subjects", self.name, "runs", run), "" if run in self.shortlists else "unfinished")
                     for run in self.runs],
            "ideas": [{**self.idea_link(name, ""), "note": idea.fields.get("Status", ""),
                       "positions": [self.positions(run).get(name) for run in self.runs]} for name, idea in self.ideas.items()],
            "answers": [self.answer_link(name, "") for name in self.answers],
        }

    def waiting(self):
        """What only the owner can settle, worked out from the files each time."""
        waiting, newest = [], self.newest()
        settled = self.shortlists[newest].fields.get("Settled", "") if newest else ""
        for suggestion in self.explore(newest):
            idea = self.ideas.get(suggestion.idea)
            if not idea or idea.fields.get("Status") != "suggested":
                continue
            # Settling a shortlist leaves every idea still suggested, except one the owner reopened since.
            if reopened_since(idea, settled) if is_settled(settled) else suggestion.position not in left_positions(settled):
                waiting.append(self.idea_link(suggestion.idea, "", f"Choose, decline or leave it: Explore {suggestion.position} of {newest}"))
        waiting += [{**self.answer_link(name, ""), "note": "Decide on this answer"}
                    for name, answer in self.answers.items() if answer["fields"].get("Status") == "ready"]
        waiting += [self.idea_link(name, "", "Optional: chosen, with no research yet")
                    for name, idea in self.ideas.items() if idea.fields.get("Status") == "chosen" and not self.answers_to(name)]
        return waiting


def read_answer(text):
    header, sections = read_sections(text)
    fields = read_fields(header)
    stored = STORED_FILE.search(fields.get("Suggestion", ""))
    return {"title": read_title(text), "fields": fields, "sections": sections, "idea": stored and stored.group(2)}


def counted(*counts):
    """Such as ["2 runs", "1 idea"], or an empty list when there is nothing at all."""
    return [f"{count} {one if count == 1 else many}" for count, one, many in counts] if any(each[0] for each in counts) else []


def marked_quotes(quotes):
    marked = sum(1 for each in quotes if each["at"])
    return f"{len(quotes)} quote(s), " + ("marked in the stored text" if marked == len(quotes) else f"{marked} marked in the stored text")


def unique(links):
    return [each for position, each in enumerate(links) if each not in links[:position]]


def utf16_length(text):
    """How JavaScript counts the text's length."""
    return len(text.encode("utf-16-le", errors="surrogatepass")) // 2
