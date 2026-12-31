"""Run: python3 -m unittest discover -s _tools/viewer

Every source, claim and idea here is invented.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "records"), str(HERE)]
from build_viewer import render
from later_stages import load_later_stages

VIDEO, PAGE = "yt-INVENTEDvid", "web-invented-page"
RUN, EARLIER = "2027-01-10", "2026-12-28"

REASONING = f"""# How the shortlist of {RUN} was reached

- Compared with: {EARLIER}

## What the sources say together

- **Disagree:** whether to send alerts in batches (D1).

## Where sources disagree

### D1. Should alerts be sent in batches?

- Yes: {PAGE} 1
- No: {VIDEO} 2
- Label: depends. Yes for routine updates; no for a failed delivery
- Based on: the agent's reading
- Affects: T1 (Yes), T3 (No)

## Topics

| # | Topic | Project | Where it went | Claims for | Claims against | Claims on method |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Send alerts in batches | parcel-tracker | Explore: batch-alerts | {PAGE} 1 | {VIDEO} 2 | none |
| T2 | Use a jobs table | parcel-tracker | Under way: jobs-table | {VIDEO} 1 | none | none |
| T3 | Alert at once | parcel-tracker | Quick check | {VIDEO} 2 | {PAGE} 1 | none |

## Claims in no topic

- Suggests nothing to do: {PAGE} 2

## How the candidates compare

| Candidate | Effect | Evidence | Cost of the first step |
| --- | --- | --- | --- |
| batch-alerts | Medium: many alerts | One source | Low: two hours |

## What moved

- batch-alerts: New source: {PAGE}
- jobs-table: Your decision: chosen

## Sources read

- {VIDEO}, findings.md
- {PAGE}, findings.md
"""

SHORTLIST = f"""# Shortlist, {RUN}

- Settled: not yet

## Explore

| # | Recommendation | Project | Type | Disagreement | Origin | File |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Send alerts in batches | Parcel tracker | practice to change | D1, depends; other side: T3 | One page | [file](../recommendations/batch-alerts.md) |

## Quick checks

- Alert at once (T3; D1, depends; other side: Explore 1).

## Already under way

- Use a jobs table: [chosen](../recommendations/jobs-table.md) (T2).

## Already decided

- Nothing.

## Considered, not listed

- Nothing.

## No match

- Nothing.
"""

EARLIER_SHORTLIST = f"""# Shortlist, {EARLIER}

- Settled: {EARLIER}

## Explore

| # | Recommendation | Project | Origin | File |
| --- | --- | --- | --- | --- |
| 1 | Use a jobs table | Parcel tracker | One video | [file](../recommendations/jobs-table.md) |
| 2 | Send alerts in batches | Parcel tracker | One page | [file](../recommendations/batch-alerts.md) |

## Quick checks

- Nothing.

## Already under way

- Nothing.

## Already decided

- Nothing.

## Considered, not listed

- Nothing.

## No match

- Nothing.

## Sources read

- {VIDEO}, findings.md
"""

ANSWER = """# Is a jobs table fast enough?

- Suggestion: 03-ranking/recommendations/jobs-table.md
- Status: decided
- Updated: 2026-12-29

## Answer

Yes.

## Decision

- 2026-12-29: go ahead
"""


def findings(source, *claims, file="page.md"):
    parts = [f"# Findings: Invented\n\n- Source: {source}\n- File: {file}\n\n## Claims\n"]
    for number, (text, quote) in enumerate(claims, start=1):
        parts.append(f'### {number}. {text}\n\n- Quote: "{quote}"\n- Kind: fact\n')
    return "\n".join(parts)


def idea(title, *claims, status="suggested", history=()):
    return "\n".join([
        f"# {title}", "", "- Target: project: parcel-tracker", f"- Status: {status}", "", "## Claims", "",
        *(f"- {source}, {file}, claim {number}: A claim." for source, file, number in claims), "",
        "## History", "", *(f"- {line}" for line in history), ""])


def links(groups, label):
    return next(group["links"] for group in groups if group["label"] == label)


class LaterStagesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name).resolve()
        (self.storage / "01-intake").mkdir()
        self.copies = [self.copy(VIDEO, "Use a jobs table. Alert people at once."), self.copy(PAGE, "Batch them. Alerts exist.")]
        self.subject = self.storage / "programming"
        self.write("02-parsing/INDEX.md", self.index())
        self.write(f"02-parsing/findings/{VIDEO}/findings.md", findings(
            VIDEO, ("A jobs table works.", "Use a jobs table."), ("Alert at once.", "Alert people at once.")))
        self.write(f"02-parsing/findings/{PAGE}/findings.md", findings(
            PAGE, ("Batch alerts.", "Batch them."), ("Alerts exist.", "Alerts exist.")))
        self.write(f"03-ranking/reasoning/{RUN}.md", REASONING)
        self.write(f"03-ranking/shortlists/{RUN}.md", SHORTLIST)
        self.write(f"03-ranking/shortlists/{EARLIER}.md", EARLIER_SHORTLIST)
        self.write("03-ranking/recommendations/batch-alerts.md", idea("Send alerts in batches", (PAGE, "findings.md", 1)))
        self.write("03-ranking/recommendations/jobs-table.md", idea(
            "Use a jobs table", (VIDEO, "findings.md", 1), status="chosen",
            history=[f"{EARLIER}: suggested in shortlists/{EARLIER}.md", f"{EARLIER}: chosen",
                     "2026-12-29: researched in 04-research/answers/jobs-table.md; go ahead"]))
        self.write("04-research/answers/jobs-table.md", ANSWER)

    def copy(self, source, text, name="page.md"):
        return {"id": source, "text": {"name": name, "content": text}}

    def index(self, **rows):
        rows = {VIDEO: ("findings.md", ""), PAGE: ("findings.md", ""), **rows}
        return "# Findings\n\n| Source | Title | Findings | Claims | Parsed |\n| --- | --- | --- | --- | --- |\n" + "".join(
            f"| {source} | Invented | findings/{source}/{file} | 2 | 2026-12-27{mark} |\n" for source, (file, mark) in rows.items())

    def write(self, path, text, subject=None):
        file = (subject or self.subject) / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        return file

    def change(self, path, old, new):
        text = (self.subject / path).read_text(encoding="utf-8")
        self.assertIn(old, text)
        return self.write(path, text.replace(old, new, 1))

    def load(self):
        return load_later_stages(self.storage, self.copies)

    def item(self, *path, page=None):
        return (page or self.load())["items"]["#/subjects/programming/" + "/".join(map(str, path))]

    def waiting(self):
        return [(each["text"], each["note"]) for each in self.load()["subjects"][0]["waiting"]]

    # Links

    def test_a_complete_subject_has_no_problem_and_no_link_that_leads_nowhere(self):
        page = self.load()
        self.assertEqual((page["problems"], page["broken"]), ([], []))
        targets = [each["to"] for item in page["items"].values() for group in item["from"] + item["to"] for each in group["links"]]
        self.assertTrue(targets)
        for target in filter(None, targets):
            self.assertTrue(target in page["items"] or target.startswith("#/sources/"), target)

    def test_a_claim_and_its_source_lead_to_each_other(self):
        page = self.load()
        claim = f"#/subjects/programming/claims/{VIDEO}/findings.md/1"
        self.assertIn(claim, [each["to"] for each in links(page["sources"][VIDEO], "programming")])
        self.assertEqual(links(page["items"][claim]["from"], "Source")[0]["to"], f"#/sources/{VIDEO}")

    def test_a_claim_and_the_idea_that_quotes_it_lead_to_each_other(self):
        page = self.load()
        claim = f"#/subjects/programming/claims/{PAGE}/findings.md/1"
        self.assertEqual(links(self.item("ideas", "batch-alerts", page=page)["from"], "Claims")[0]["to"], claim)
        self.assertEqual([each["to"] for each in links(page["items"][claim]["to"], "Ideas that quote it")],
                         ["#/subjects/programming/ideas/batch-alerts"])

    def test_an_idea_and_the_runs_that_listed_it_lead_to_each_other(self):
        page = self.load()
        listed = links(self.item("ideas", "batch-alerts", page=page)["from"], "Runs that listed it")
        self.assertEqual([(each["to"], each["note"]) for each in listed], [
            (f"#/subjects/programming/runs/{EARLIER}", "Explore 2"), (f"#/subjects/programming/runs/{RUN}", "Explore 1")])
        ideas = links(self.item("runs", RUN, page=page)["to"], "Ideas")
        self.assertEqual([(each["to"], each["note"]) for each in ideas], [
            ("#/subjects/programming/ideas/batch-alerts", "Explore 1, practice to change"),
            ("#/subjects/programming/ideas/jobs-table", "Under way")])

    def test_a_quick_check_chosen_after_the_run_and_its_run_lead_to_each_other(self):
        self.write("03-ranking/recommendations/alert-at-once.md", idea(
            "Alert at once", (VIDEO, "findings.md", 2), status="chosen",
            history=[f"{RUN}: suggested in shortlists/{RUN}.md", f"{RUN}: chosen"]))
        page = self.load()
        self.assertEqual([each["to"] for each in links(self.item("ideas", "alert-at-once", page=page)["from"], "Runs that listed it")],
                         [f"#/subjects/programming/runs/{RUN}"])
        self.assertIn(("#/subjects/programming/ideas/alert-at-once", "not under Explore"),
                      [(each["to"], each["note"]) for each in links(self.item("runs", RUN, page=page)["to"], "Ideas")])

    def test_an_idea_and_its_answer_lead_to_each_other_and_to_the_decision(self):
        page = self.load()
        chosen = self.item("ideas", "jobs-table", page=page)
        self.assertEqual(links(chosen["to"], "Research")[0]["to"], "#/subjects/programming/research/jobs-table")
        self.assertEqual([each["text"] for each in links(chosen["to"], "Your decision")], [
            f"{EARLIER}: chosen", "2026-12-29: researched in 04-research/answers/jobs-table.md; go ahead"])
        answer = self.item("research", "jobs-table", page=page)
        self.assertEqual(links(answer["from"], "The idea it is about")[0]["to"], "#/subjects/programming/ideas/jobs-table")
        self.assertEqual(links(answer["to"], "Your decision")[0]["text"], "2026-12-29: go ahead")

    def test_an_answer_is_linked_when_only_one_of_the_two_files_names_the_other(self):
        for path, old in (("03-ranking/recommendations/jobs-table.md", "answers/jobs-table.md"),
                          ("04-research/answers/jobs-table.md", "recommendations/jobs-table.md")):
            with self.subTest(path):
                before = (self.subject / path).read_text()
                self.change(path, old, "elsewhere")
                self.assertEqual(links(self.item("ideas", "jobs-table")["to"], "Research")[0]["text"], "Is a jobs table fast enough?")
                self.assertEqual(links(self.item("research", "jobs-table")["from"], "The idea it is about")[0]["text"], "Use a jobs table")
                self.write(path, before)

    def test_a_claim_says_what_each_run_did_with_it(self):
        against = self.item("claims", VIDEO, "findings.md", 2)["to"]
        self.assertEqual([(each["text"], each["note"]) for each in links(against, f"Run of {RUN}")], [
            ("T1. Send alerts in batches", "claim against; Explore: batch-alerts"), ("Send alerts in batches", ""),
            ("T3. Alert at once", "claim for; Quick check"),
            ("D1. Should alerts be sent in batches?", "it is on the side No")])
        unplaced = next(group for group in self.item("claims", PAGE, "findings.md", 2)["to"] if group["label"] == f"Run of {RUN}")
        self.assertEqual((unplaced["links"], unplaced["text"]), ([], "In no topic: Suggests nothing to do"))

    def test_a_disagreement_links_its_claims_and_the_entries_on_each_side(self):
        blocks = self.item("runs", RUN)["blocks"]
        [found] = next(block for block in blocks if block["kind"] == "disagreements")["items"]
        self.assertEqual(found["label"], "Both hold, under different conditions")
        self.assertEqual([(side["name"], [each["text"] for each in side["claims"]], [each["text"] for each in side["entries"]])
                          for side in found["sides"]], [
            ("Yes", [f"{PAGE} 1"], ["Send alerts in batches"]), ("No", [f"{VIDEO} 2"], ["T3. Alert at once"])])

    def test_a_link_to_nothing_is_plain_and_named_with_the_file_it_stands_in(self):
        path = self.change("03-ranking/recommendations/batch-alerts.md", "claim 1", "claim 9")
        page = self.load()
        [lost] = links(self.item("ideas", "batch-alerts", page=page)["from"], "Claims")
        self.assertEqual((lost["to"], lost["note"]), (None, "leads nowhere"))
        self.assertEqual(page["broken"], [{"path": str(path), "target": f"{PAGE}, findings.md, claim 9"}])

    def test_a_link_leads_to_a_stored_file_only_when_it_names_that_files_place(self):
        idea_address = "#/subjects/programming/ideas/jobs-table"
        for target, leads in (("[x](../../03-ranking/recommendations/jobs-table.md)", True),
                              ("[x](../../04-research/recommendations/jobs-table.md)", False),
                              ("[x](../../../consulting/03-ranking/recommendations/jobs-table.md)", False),
                              ("[x](recommendations/jobs-table.md)", False),
                              ("recommendations/jobs-table.md", True),
                              ("03-ranking/recommendations/jobs-table.md", True),
                              ("04-research/recommendations/jobs-table.md", False),
                              ("../../03-ranking/recommendations/jobs-table.md", True),
                              ("../recommendations/jobs-table.md", False)):
            with self.subTest(target):
                self.write("04-research/answers/jobs-table.md", ANSWER.replace("Yes.", target))
                page = self.load()
                text = self.item("research", "jobs-table", page=page)["blocks"][0]["text"]
                self.assertEqual((idea_address in text, "leads nowhere" in text, len(page["broken"])), (leads, not leads, int(not leads)))

    def test_a_link_to_the_file_a_run_lacks_leads_nowhere_although_the_run_has_a_page(self):
        (self.subject / f"03-ranking/shortlists/{RUN}.md").unlink()
        for folder, run, leads in (("reasoning", EARLIER, False), ("shortlists", EARLIER, True),
                                   ("reasoning", RUN, True), ("shortlists", RUN, False)):
            with self.subTest(folder=folder, run=run):
                self.write("04-research/answers/jobs-table.md", ANSWER.replace("Yes.", f"[x](../../03-ranking/{folder}/{run}.md)"))
                page = self.load()
                text = self.item("research", "jobs-table", page=page)["blocks"][0]["text"]
                self.assertEqual((f"/runs/{run}" in text, len(page["broken"])), (leads, int(not leads)))

    # Findings files and subjects

    def test_a_claim_number_used_twice_is_named_and_neither_claim_is_shown(self):
        file = self.change(f"02-parsing/findings/{PAGE}/findings.md", "### 2.", "### 1.")
        page = self.load()
        self.assertIn({"path": str(file), "reason": "Claim 1: the number is used more than once, so none of them can be shown"},
                      page["problems"])
        self.assertIn(f"{PAGE}, findings.md, claim 1", [lost["target"] for lost in page["broken"]])
        self.assertNotIn(f"#/subjects/programming/claims/{PAGE}/findings.md/1", page["items"])

    def test_names_findings_the_index_lists_that_are_not_stored(self):
        file = self.subject / f"02-parsing/findings/{PAGE}/findings.md"
        file.unlink()
        self.assertEqual(self.load()["problems"], [
            {"path": str(file), "reason": "parsing's index names it, but there is no such findings file"}])

    def test_names_a_number_too_long_to_read_and_builds_the_rest(self):
        long = "1" * 5000
        for path, old, new in ((f"03-ranking/shortlists/{RUN}.md", "| 1 | Send", f"| {long} | Send"),
                               (f"03-ranking/shortlists/{RUN}.md", "not yet", f"not yet; left: {long}"),
                               (f"03-ranking/reasoning/{RUN}.md", f"{PAGE} 1 | {VIDEO} 2", f"{PAGE} {long} | {VIDEO} 2"),
                               ("03-ranking/recommendations/batch-alerts.md", "claim 1", f"claim {long}"),
                               ("03-ranking/recommendations/batch-alerts.md", "## History\n",
                                f"## History\n\n- {RUN}: suggested in shortlists/{RUN}-{long}.md\n"),
                               (f"02-parsing/findings/{PAGE}/findings.md", "### 2.", f"### {long}.")):
            with self.subTest(path=path, old=old):
                before = (self.subject / path).read_text(encoding="utf-8")
                file = self.change(path, old, new)
                page = self.load()
                if "left:" not in new:
                    self.assertIn(str(file), [each["path"] for each in page["problems"] + page["broken"]])
                self.assertEqual(self.item("claims", PAGE, "findings.md", 1, page=page)["quotes"][0]["text"], "Batch them.")
                self.assertEqual(len(self.item("claims", PAGE, "findings.md", 1, page=page)["quotes"]), 1)
                self.write(path, before)

    def test_a_claim_number_is_read_with_the_findings_file_that_was_named(self):
        again = "findings-2027-01-05.md"
        self.write(f"02-parsing/findings/{PAGE}/{again}", findings(PAGE, ("Alerts exist, again.", "Alerts exist.")))
        self.write("02-parsing/INDEX.md", self.index(**{PAGE: (again, "")}))
        page = self.load()
        self.assertEqual(links(self.item("ideas", "batch-alerts", page=page)["from"], "Claims")[0]["text"], "1. Batch alerts.")
        self.assertTrue(self.item("claims", PAGE, "findings.md", 1, page=page)["warnings"])
        newer = self.item("claims", PAGE, again, 1, page=page)
        self.assertEqual((newer["title"], newer["warnings"]), ("Alerts exist, again.", []))
        self.assertEqual(newer["to"], [{"label": "Ranking", "links": [], "text": "Not ranked yet"}])
        self.assertEqual([group["label"] for group in page["sources"][PAGE]],
                         [f"programming ({again})", "programming (findings.md, not in use)"])

    def test_rejected_findings_say_so(self):
        self.write("02-parsing/INDEX.md", self.index(**{PAGE: ("findings.md", " (rejected)")}))
        self.assertIn("rejected", self.item("claims", PAGE, "findings.md", 1)["warnings"][0])

    def test_a_source_in_two_subjects_leads_to_both_and_each_claim_only_to_its_own_ideas(self):
        self.write(f"02-parsing/findings/{PAGE}/findings.md", findings(PAGE, ("Something else.", "Batch them.")),
                   self.storage / "consulting")
        page = self.load()
        self.assertEqual([group["label"] for group in page["sources"][PAGE]], ["consulting (findings.md, not in use)", "programming"])
        other = page["items"][f"#/subjects/consulting/claims/{PAGE}/findings.md/1"]
        self.assertEqual((other["title"], other["to"][0]["text"]), ("Something else.", "Not ranked yet"))

    def test_finds_the_subjects_and_shows_one_with_nothing_in_it(self):
        self.write("subject.md", "# Sources", self.storage / "sources")
        self.write("notes.md", "not a subject", self.storage / "other")
        page = self.load()
        self.assertEqual([subject["name"] for subject in page["subjects"]], ["programming", "sources"])
        empty = page["subjects"][1]
        self.assertEqual((empty["parsing"], empty["ranking"], empty["research"], empty["waiting"]), ([], [], [], []))

    def test_ignores_folders_and_files_the_contracts_do_not_name(self):
        before = self.load()
        self.write(f"03-ranking/trial/shortlists/{RUN}.md", SHORTLIST)
        self.write("03-ranking/shortlists/notes.md", "# Notes")
        self.write("03-ranking/recommendations/old/another.md", "# Another")
        self.write(f"02-parsing/findings/{PAGE}/draft.md", "# A draft")
        self.assertEqual(self.load(), before)

    # Quotes

    def test_marks_a_quote_across_line_breaks_curly_quotes_and_wide_characters(self):
        content = "\U0001f600 She said \u201cbatch\nthem\u201d, twice."
        self.copies[1] = self.copy(PAGE, content)
        self.write(f"02-parsing/findings/{PAGE}/findings.md", findings(PAGE, ("Batch.", 'She said "batch them", twice.')))
        [quote] = self.item("claims", PAGE, "findings.md", 1)["quotes"]
        # JavaScript counts the emoji as two characters.
        self.assertEqual(quote["at"], [3, len(content) + 1])

    def test_marks_a_quote_in_a_plain_text_source(self):
        self.copies[1] = self.copy(PAGE, "One. Batch them.", "page.txt")
        self.write(f"02-parsing/findings/{PAGE}/findings.md", findings(PAGE, ("Batch.", "Batch them."), file="page.txt"))
        self.assertEqual(self.item("claims", PAGE, "findings.md", 1)["quotes"][0]["at"], [5, 16])

    def test_names_a_quote_that_is_not_in_the_stored_text(self):
        self.copies[1] = self.copy(PAGE, "Changed. Alerts exist.")
        page = self.load()
        claim = self.item("claims", PAGE, "findings.md", 1, page=page)
        self.assertIsNone(claim["quotes"][0]["at"])
        self.assertEqual(links(claim["from"], "Source")[0]["note"], "1 quote(s), 0 marked in the stored text")
        self.assertEqual(links(self.item("claims", PAGE, "findings.md", 2, page=page)["from"], "Source")[0]["note"],
                         "1 quote(s), marked in the stored text")
        self.assertEqual([lost["target"] for lost in page["broken"]], ["the quote of claim 1 in the stored text"])

    # Waiting for the owner

    def test_an_open_shortlist_waits_with_its_undecided_entries(self):
        note = f"Choose, decline or leave it: Explore 1 of {RUN}"
        self.assertEqual(self.waiting(), [("Send alerts in batches", note)])
        self.change("03-ranking/recommendations/batch-alerts.md", "Status: suggested", "Status: declined")
        self.assertEqual(self.waiting(), [])

    def test_an_entry_that_was_left_does_not_wait(self):
        for settled in ("not yet; left: 1", "2027-01-11"):
            with self.subTest(settled):
                self.write(f"03-ranking/shortlists/{RUN}.md", SHORTLIST.replace("Settled: not yet", f"Settled: {settled}"))
                self.assertEqual(self.waiting(), [])

    def test_an_idea_reopened_after_its_shortlist_was_settled_waits_until_a_later_choice(self):
        self.change(f"03-ranking/shortlists/{RUN}.md", "not yet", "2027-01-11")
        declined = [f"{RUN}: suggested in shortlists/{RUN}.md", "2027-01-11: declined: too early"]
        for history, waits in ((["2027-01-12: reopened: there is time now"], True),
                               (["2027-01-11: reopened: a mistake"], True),
                               (["2027-01-10: reopened: before it was settled"], False),
                               (["2027-01-11: reopened: a mistake", "2027-01-11: left"], False),
                               (["2027-01-12: reopened: there is time now", "2027-01-13: suggested in shortlists/2027-01-13.md"], False)):
            with self.subTest(history):
                self.write("03-ranking/recommendations/batch-alerts.md", idea(
                    "Send alerts in batches", (PAGE, "findings.md", 1), history=declined + history))
                self.assertEqual([text for text, _ in self.waiting()], ["Send alerts in batches"] if waits else [])

    def test_a_ready_answer_and_a_chosen_idea_without_research_wait(self):
        self.change(f"03-ranking/shortlists/{RUN}.md", "not yet", "2027-01-11")
        self.change("04-research/answers/jobs-table.md", "Status: decided", "Status: ready")
        self.change("03-ranking/recommendations/batch-alerts.md", "Status: suggested", "Status: chosen")
        self.assertEqual(self.waiting(), [
            ("Is a jobs table fast enough?", "Decide on this answer"),
            ("Send alerts in batches", "Optional: chosen, with no research yet")])

    def test_shows_each_ideas_position_in_each_run(self):
        subject = self.load()["subjects"][0]
        self.assertEqual([run["text"] for run in subject["runs"]], [EARLIER, RUN])
        self.assertEqual({each["text"]: each["positions"] for each in subject["ideas"]},
                         {"Send alerts in batches": [2, 1], "Use a jobs table": [1, None]})

    # Older, unfinished and damaged content

    def test_a_run_without_reasoning_says_so_and_never_calls_a_claim_unused(self):
        (self.subject / f"03-ranking/reasoning/{RUN}.md").unlink()
        page = self.load()
        self.assertIn("The reasoning was not recorded for this run.", self.item("runs", EARLIER, page=page)["warnings"])
        [cited] = [group for group in self.item("claims", VIDEO, "findings.md", 1, page=page)["to"] if group["label"].startswith("Read by")]
        [uncited] = self.item("claims", VIDEO, "findings.md", 2, page=page)["to"]
        self.assertEqual(cited["text"], "")
        self.assertEqual(uncited["text"], "What became of this claim was not recorded.")
        self.assertIn("Not known", self.item("claims", PAGE, "findings.md", 2, page=page)["to"][0]["text"])
        (self.subject / f"03-ranking/shortlists/{RUN}.md").unlink()
        self.assertEqual(self.item("claims", PAGE, "findings.md", 2)["to"][0]["text"], "Not ranked yet")

    def test_a_damaged_reasoning_file_is_not_taken_for_a_run_that_recorded_none_or_read_nothing(self):
        path = f"03-ranking/reasoning/{RUN}.md"
        self.change(path, "## Sources read", "## Sources")
        self.assertIn("Not known", self.item("claims", PAGE, "findings.md", 2)["to"][0]["text"])
        file = self.write(path, REASONING)
        file.chmod(0)
        try:
            if os.access(file, os.R_OK):
                self.skipTest("this user can read every file")
            page = self.load()
        finally:
            file.chmod(0o644)
        self.assertEqual(self.item("runs", RUN, page=page)["warnings"], ["The reasoning for this run could not be read."])
        self.assertIn("Not known", self.item("claims", PAGE, "findings.md", 2, page=page)["to"][0]["text"])

    def test_names_a_claim_line_it_cannot_read_and_findings_the_index_leaves_out(self):
        idea_path = self.change("03-ranking/recommendations/batch-alerts.md", ", findings.md, claim 1", " findings.md claim 1")
        (self.subject / "02-parsing/INDEX.md").write_text(self.index().replace(f"| {PAGE} |", "| web-invented-other |"), encoding="utf-8")
        problems = {problem["path"]: problem["reason"] for problem in self.load()["problems"]}
        self.assertIn("Cannot read this line under Claims", problems[str(idea_path)])
        self.assertEqual(problems[str(self.subject / "02-parsing/findings" / PAGE)], "parsing's index has no row for it")

    def test_only_the_owners_decisions_are_shown_as_theirs(self):
        self.write("03-ranking/recommendations/batch-alerts.md", idea("Send alerts in batches", (PAGE, "findings.md", 1), history=[
            f"{EARLIER}: suggested in shortlists/{EARLIER}.md", f"{RUN}: not suggested: every source it cites was rejected"]))
        decision = next(group for group in self.item("ideas", "batch-alerts")["to"] if group["label"] == "Your decision")
        self.assertEqual((decision["links"], decision["text"]), ([], "Not made yet"))

    def test_a_run_without_a_shortlist_is_unfinished_and_nothing_waits_on_it(self):
        (self.subject / f"03-ranking/shortlists/{RUN}.md").unlink()
        page = self.load()
        self.assertIn("This run is unfinished: it has no shortlist.", self.item("runs", RUN, page=page)["warnings"])
        self.assertEqual([run["note"] for run in page["subjects"][0]["runs"]], ["", "unfinished"])
        self.assertEqual(page["subjects"][0]["waiting"], [])

    def test_shows_a_recommendation_with_the_earlier_headings(self):
        self.write("03-ranking/recommendations/batch-alerts.md", "# Old\n\n- Status: suggested\n\n## Why\n\nBecause.\n\n## Origin\n\nA page.\n")
        self.assertEqual([(block["heading"], block["text"]) for block in self.item("ideas", "batch-alerts")["blocks"]],
                         [("Why", "Because."), ("Origin", "A page.")])

    def test_names_a_malformed_file_in_each_stage_and_builds_the_rest(self):
        for path, reason in ((f"02-parsing/findings/{VIDEO}/findings.md", "it holds no claims"),
                             (f"03-ranking/reasoning/{RUN}.md", None), (f"03-ranking/shortlists/{RUN}.md", None),
                             ("03-ranking/recommendations/batch-alerts.md", "it has no heading"),
                             ("04-research/answers/jobs-table.md", "it has no heading")):
            with self.subTest(path):
                before = (self.subject / path).read_text()
                file = self.write(path, "\x00 | broken | \n- D1")
                page = self.load()
                named = [problem["reason"] for problem in page["problems"] if problem["path"] == str(file)]
                self.assertTrue(named)
                self.assertIn(reason or named[0], named)
                self.item("claims", PAGE, "findings.md", 1, page=page)
                self.write(path, before)

    def test_names_an_unreadable_file_or_folder_in_each_stage_and_builds_the_rest(self):
        for path in ("02-parsing/INDEX.md", f"02-parsing/findings/{VIDEO}/findings.md", f"02-parsing/findings/{VIDEO}",
                     f"03-ranking/reasoning/{RUN}.md", f"03-ranking/shortlists/{RUN}.md", "03-ranking/shortlists",
                     "03-ranking/recommendations/jobs-table.md", "04-research/answers/jobs-table.md"):
            with self.subTest(path):
                file = self.subject / path
                mode = file.stat().st_mode
                file.chmod(0)
                try:
                    if os.access(file, os.R_OK):
                        self.skipTest("this user can read every file")
                    page = self.load()
                finally:
                    file.chmod(mode)
                self.assertIn({"path": str(file), "reason": "Permission denied"}, page["problems"])
                self.item("claims", PAGE, "findings.md", 1, page=page)

    # Untrusted text

    def test_text_from_any_stage_cannot_close_the_script_element(self):
        attack = "</script><script>alert(1)</script>"
        self.write(f"02-parsing/findings/{VIDEO}/findings.md", findings(VIDEO, (attack, attack), (attack, attack)))
        self.change(f"03-ranking/reasoning/{RUN}.md", "Send alerts in batches", attack)
        self.change(f"03-ranking/shortlists/{RUN}.md", "Alert at once", attack)
        self.change("03-ranking/recommendations/batch-alerts.md", "Send alerts in batches", attack)
        self.change("04-research/answers/jobs-table.md", "Yes.", attack)
        page = self.load()
        self.assertGreaterEqual(json.dumps(page).count(attack), 5)
        self.assertNotIn(attack, render({"later": page}))

    def test_a_link_in_stored_text_leads_only_to_a_stored_item_or_is_left_as_text(self):
        self.write("04-research/answers/jobs-table.md", ANSWER.replace(
            "Yes.", "[a](javascript:alert(1)) [b](../../03-ranking/shortlists/2020-01-01.md) shortlists/2027-01-10.md"))
        [answer, _] = self.item("research", "jobs-table")["blocks"]
        self.assertNotIn("](javascript", answer["text"])
        self.assertIn("b (this link leads nowhere: ../../03-ranking/shortlists/2020-01-01.md)", answer["text"])
        self.assertIn(f"[shortlists/{RUN}.md](#/subjects/programming/runs/{RUN})", answer["text"])


if __name__ == "__main__":
    unittest.main()
