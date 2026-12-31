"""Run: python3 -m unittest discover -s stages/03-ranking/reasoning-check

Every source, claim and idea here is invented. The complete run below is the example in
stages/03-ranking/references/reasoning.md, and each test changes one thing in it.
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "check_reasoning.py"
RULES = HERE.parent / "references" / "reasoning.md"
RUN = "2027-01-10"
CLAIMS = {"yt-INVENTEDvid": 9, "web-invented-page": 7, "web-invented-two": 2}

SHORTLIST = """# Shortlist, 2027-01-10

- Settled: not yet

## Explore

| # | Recommendation | Project | Type | Disagreement | Origin | File |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Send delivery alerts in batches | Parcel tracker | practice to change | D1, depends | Two pages | [file](../recommendations/batch-alerts.md) |
| 2 | Cache courier replies | Parcel tracker | experiment to run | none | One video | [file](../recommendations/cache-courier-replies.md) |

- 1 is above 2 because more sources agree.

## Quick checks

- Parcel tracker: turn on compression for label images (T4). Confirmed: the setting exists.

## Already under way

- Use a jobs table instead of polling (Parcel tracker): [chosen](../recommendations/courier-jobs-table.md) (T1).

## Already decided

- Hosted queue (Parcel tracker): declined 2026-11-02, plan p7w2. No new evidence.

## Considered, not listed

- Nothing.

## No match

- Choosing a font for printed labels (T5): nothing in the project's goals.
"""

EARLIER = """# Shortlist, 2026-12-28

- Settled: 2026-12-28

## Explore

| # | Recommendation | Project | Origin | File |
| --- | --- | --- | --- | --- |
| 1 | Move courier polling to a jobs table | Parcel tracker | One video | [file](../recommendations/courier-jobs-table.md) |
| 2 | Send delivery alerts in batches | Parcel tracker | One page | [file](../recommendations/batch-alerts.md) |
"""

ON_YES = ("D1 in reasoning/2027-01-10.md, depends. Should delivery alerts be sent in batches? "
          "This idea is on Yes, for routine updates.")
NONE_FOUND = "none found in reasoning/2027-01-10.md"


def idea(*claims, status="suggested", kind="practice to change", disagree=(NONE_FOUND,)):
    lines = ["# An invented idea", "", "- Target: project: parcel-tracker"]
    lines += [f"- Type: {kind}"] if kind else []
    lines += [f"- Status: {status}", "", "## Where this comes from", "", "- **The sources say:** something."]
    lines += [f"- **Sources disagree:** {line}" for line in disagree]
    lines += ["", "## Claims", ""]
    for source, number in claims:
        lines += [f"- {source}, findings.md, claim {number}: An invented claim.", '  - Quote: "Words."']
    return "\n".join(lines) + "\n"


class ReasoningCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.subject = Path(temp.name)
        for source, count in CLAIMS.items():
            self.add_findings(source, count)
        self.write_index()
        example = re.search(r"```markdown\n(# How the shortlist.*?)```", RULES.read_text(encoding="utf-8"), re.DOTALL)
        self.write("reasoning", RUN, example.group(1))
        self.write("shortlists", "2026-12-28", EARLIER)
        self.write("recommendations", "batch-alerts",
                   idea(("web-invented-page", 6), ("web-invented-two", 1), disagree=(ON_YES,)))
        self.write("recommendations", "cache-courier-replies", idea(("yt-INVENTEDvid", 8), kind="experiment to run"))
        # Chosen in an earlier run: it cites a claim its topic does not hold, and names no run.
        self.write("recommendations", "courier-jobs-table",
                   idea(("yt-INVENTEDvid", 7), status="chosen", kind=None, disagree=()))

    def path(self, folder, name):
        return self.subject / "03-ranking" / folder / f"{name}.md"

    def write(self, folder, name, text):
        self.path(folder, name).parent.mkdir(parents=True, exist_ok=True)
        self.path(folder, name).write_text(text, encoding="utf-8")

    def change(self, folder, name, *changes):
        text = self.path(folder, name).read_text(encoding="utf-8")
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        self.write(folder, name, text)

    def reason(self, *changes):
        self.change("reasoning", RUN, *changes)

    def write_shortlist(self, *changes):
        self.write("shortlists", RUN, SHORTLIST)
        self.change("shortlists", RUN, *changes)

    def add_findings(self, source, count, file="findings.md"):
        folder = self.subject / "02-parsing" / "findings" / source
        folder.mkdir(parents=True, exist_ok=True)
        claims = "\n".join(f'### {n}. An invented claim.\n\n- Quote: "Words."\n- Kind: fact\n' for n in range(1, count + 1))
        (folder / file).write_text(f"# Findings: Invented\n\n- Source: {source}\n\n## Claims\n\n{claims}", encoding="utf-8")

    def write_index(self, rejected=(), **files):
        rows = [f"| {source} | Invented | findings/{source}/{files.get(source, 'findings.md')} | 1 | 2027-01-09"
                f"{' (rejected)' if source in rejected else ''} |" for source in [*CLAIMS, *files.keys() - CLAIMS.keys()]]
        (self.subject / "02-parsing" / "INDEX.md").write_text(
            "# Findings\n\n| Source | Title | Findings | Claims | Parsed |\n| --- | --- | --- | --- | --- |\n"
            + "\n".join(rows) + "\n", encoding="utf-8")

    def run_check(self, *args):
        command = [sys.executable, "-I", str(SCRIPT), *(args or (str(self.subject), RUN))]
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def assert_complete(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Complete: each of the 18 claims has a place", result.stdout)
        return result.stdout

    def assert_problems(self, *expected):
        """Exactly these problems, each given by a part of its line."""
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        problems = result.stdout.splitlines()[:-1]
        for text in expected:
            self.assertTrue(any(text in problem for problem in problems), f"{text!r} is not in {problems}")
        self.assertEqual(len(problems), len(expected), problems)

    # Complete files.

    def test_the_example_in_the_rules_is_complete_before_and_after_its_shortlist(self):
        self.assertIn("the shortlist can be written", self.assert_complete())
        self.write_shortlist()
        output = self.assert_complete()
        self.assertIn("batch-alerts: was 2, now 1\n", output)
        self.assertIn("cache-courier-replies: was not listed, now 2\n", output)
        self.assertIn("courier-jobs-table: was 1, now not listed\n", output)

    def test_changes_no_file(self):
        self.write_shortlist()
        before = {path: path.read_bytes() for path in self.subject.rglob("*") if path.is_file()}
        self.assert_complete()
        self.assertEqual({path: path.read_bytes() for path in self.subject.rglob("*") if path.is_file()}, before)

    def test_two_topics_may_share_an_idea_and_a_claim(self):
        self.reason(("| T4 |", ("| T6 | Group alerts by street | parcel-tracker | Explore: batch-alerts | "
                               "web-invented-page 6 | none | none |\n| T4 |")),
                    ("Affects: T2 (Yes)", "Affects: T2 (Yes), T6 (Yes)"))
        self.write_shortlist()
        self.assert_complete()

    def test_a_first_run_has_nothing_to_compare(self):
        self.path("shortlists", "2026-12-28").unlink()
        text = self.path("reasoning", RUN).read_text(encoding="utf-8")
        text = re.sub(r"(## What moved\n\n).*?\n\n", r"\1- Nothing to compare with.\n\n", text, flags=re.DOTALL)
        self.write("reasoning", RUN, text.replace("Compared with: 2026-12-28", "Compared with: none"))
        self.write_shortlist()
        self.assert_complete()

    def test_a_run_for_one_project_says_so_for_the_other_projects_ideas(self):
        self.change("shortlists", "2026-12-28", ("| 2 |", ("| 3 | Shorten the guide | Handbook | One page | "
                                                          "[file](../recommendations/shorten-guide.md) |\n| 2 |")))
        self.assert_problems("shorten-guide is missing from What moved")
        self.reason(("- courier-jobs-table:", "- shorten-guide: Not in this run\n- courier-jobs-table:"))
        self.assert_complete()

    def test_a_candidate_that_missed_the_limit_is_matched_to_its_file(self):
        self.write("recommendations", "print-smaller-labels", idea(("web-invented-page", 1)))
        self.reason(("| T5 | Choose a font for labels | none | No match |",
                     "| T5 | Choose a font for labels | parcel-tracker | Not listed: candidate: print-smaller-labels |"))
        self.assert_problems("print-smaller-labels is a candidate, but has no row")
        self.reason(("| cache-courier-replies | Unknown", ("| print-smaller-labels | Low | One source | Low |\n"
                                                          "| cache-courier-replies | Unknown")))
        self.assert_complete()

    # Fixed lists.

    def test_refuses_words_outside_the_fixed_lists(self):
        self.reason(("| Quick check |", "| Quick win |"), ("| Medium: alerts", "| Moderate: alerts"),
                    ("| One source |", "| A source |"), ("- cache-courier-replies: Judged again", "- cache-courier-replies: Seemed better"),
                    ("Label: depends.", "Label: maybe."))
        self.change("recommendations", "batch-alerts", (", depends.", ", maybe."))
        self.assert_problems('T4: "Quick win"', 'batch-alerts: Effect says "Moderate', 'cache-courier-replies: Evidence says',
                             '"Seemed better" is not a cause', 'D1: "maybe" is not a label')

    # Claims and sources.

    def test_a_claim_needs_exactly_one_kind_of_place(self):
        self.reason(("yt-INVENTEDvid 6, 7;", "yt-INVENTEDvid 6;"))
        self.assert_problems("No place for yt-INVENTEDvid 7")
        self.reason(("yt-INVENTEDvid 6;", "yt-INVENTEDvid 6, 7, 8;"))
        self.assert_problems("yt-INVENTEDvid 8 is both in a topic and under Claims in no topic")

    def test_refuses_a_claim_or_source_that_does_not_exist(self):
        self.reason(("| web-invented-page 7 |", "| web-invented-page 7, 70; web-unknown 1 |"))
        self.assert_problems("its findings hold no claim 70", "web-unknown is not under Sources read")

    def test_compares_the_sources_with_the_index_until_the_shortlist_exists(self):
        self.write_index(rejected=("web-invented-two",), **{"web-new": "findings.md", "yt-INVENTEDvid": "findings-2027-01-09.md"})
        self.assert_problems("web-new is in parsing's index, but not under", "its findings were rejected",
                             "yt-INVENTEDvid is under Sources read with findings.md")
        self.write_shortlist()
        self.assert_complete()

    def test_refuses_a_source_whose_findings_file_is_gone(self):
        self.reason(("- web-invented-two, findings.md", "- web-invented-two, findings-2027-01-01.md"))
        self.write_shortlist()
        self.assert_problems("there is no such findings file", "batch-alerts.md cites web-invented-two, findings.md, claim 1")

    # Topics, candidates and moves.

    def test_an_explore_topic_needs_a_file_and_a_comparison(self):
        self.reason(("| Quick check |", "| Explore: compress-labels |"))
        self.assert_problems("there is no recommendation file compress-labels.md", "compress-labels is a candidate, but has no row",
                             "compress-labels is missing from What moved")
        self.reason(("| Explore: compress-labels |", "| Not listed: candidate |"))
        self.assert_problems("T4 is a candidate, but has no row")

    def test_an_explore_file_may_cite_only_its_topics_claims(self):
        self.change("recommendations", "batch-alerts", ("web-invented-page, findings.md, claim 6", "web-invented-page, findings.md, claim 5"))
        self.assert_problems("batch-alerts.md cites web-invented-page, findings.md, claim 5")

    def test_every_idea_listed_now_or_before_needs_a_move(self):
        self.reason(("- courier-jobs-table: Your decision: chosen 2026-12-28\n", ""),
                    ("- batch-alerts: New source: web-invented-two agrees\n", ""))
        self.assert_problems("batch-alerts is missing", "courier-jobs-table is missing")

    def test_compared_with_names_the_run_before(self):
        self.reason(("Compared with: 2026-12-28", "Compared with: none"))
        self.assert_problems('says "none", but the newest earlier shortlist is 2026-12-28')
        self.reason(("Compared with: none", "Compared with: 2026-12-27"))
        self.assert_problems('says "2026-12-27", but the newest earlier shortlist is 2026-12-28')
        self.write("shortlists", "2026-12-27", EARLIER)
        self.write("shortlists", "2027-01-11", EARLIER)
        self.assert_problems('says "2026-12-27", but the newest earlier shortlist is 2026-12-28')
        self.write_shortlist()
        self.reason(("Compared with: 2026-12-27", f"Compared with: {RUN}"))
        self.assert_problems(f'says "{RUN}", but the newest earlier shortlist is 2026-12-28')

    def test_an_entry_of_the_run_before_that_cannot_be_read_is_named(self):
        self.write("shortlists", "2026-12-28", EARLIER + "| 3 | Shorten the guide | Handbook | One page | no file |\n")
        self.assert_problems("Shortlist 2026-12-28: Cannot read this row under Explore: 3 | Shorten the guide")

    def test_an_idea_listed_twice_is_named(self):
        self.reason(("- batch-alerts: New source", "- batch-alerts: Bogus cause\n- batch-alerts: New source"),
                    ("| batch-alerts | Medium", "| batch-alerts | Bogus | Bogus | Bogus |\n| batch-alerts | Medium"))
        self.assert_problems("batch-alerts is listed twice under What moved", '"Bogus cause" is not a cause',
                             "batch-alerts has more than one row under How the candidates compare")

    def test_a_row_of_the_index_that_cannot_be_read_is_named(self):
        index = self.subject / "02-parsing" / "INDEX.md"
        index.write_text(index.read_text(encoding="utf-8") + "| web-invented-three | Invented |\n", encoding="utf-8")
        self.assert_problems("a row that cannot be read: web-invented-three | Invented")

    def test_a_recommendation_needs_claims_that_can_be_read_and_a_known_status(self):
        self.change("recommendations", "batch-alerts", ("- web-invented-page, findings.md, claim 6:", "- web-invented-page findings.md claim 6:"))
        self.assert_problems("batch-alerts.md: Cannot read this line under Claims: - web-invented-page findings.md claim 6")
        self.write("recommendations", "batch-alerts", idea(disagree=(ON_YES,)))
        self.assert_problems("batch-alerts.md names no claim it rests on")
        self.write("recommendations", "batch-alerts", idea(("web-invented-page", 6), status="Suggested"))
        self.assert_problems('batch-alerts.md: its Status is "Suggested". Use suggested, chosen, declined or done')

    def test_a_disagreement_affects_only_topics_that_hold_its_claims(self):
        self.reason(("Affects: T2 (Yes)", "Affects: T2 (Yes), T4 (both)"))
        self.assert_problems("D1 says that it affects T4, which holds none of its claims for or against")

    def test_a_shortlist_that_repeats_a_position_or_a_disagreement_or_links_another_idea_is_named(self):
        self.write_shortlist(("| 2 | Cache", "| 1 | Cache"))
        self.assert_problems("Shortlist: Explore 1 is used for more than one entry")
        self.write_shortlist(("| D1, depends |", "| D1, unresolved / D1, depends |"))
        self.assert_problems("Shortlist: Explore 1 names D1 more than once")
        self.write_shortlist(("[chosen](../recommendations/courier-jobs-table.md)", "[chosen](../recommendations/batch-alerts.md)"))
        self.assert_problems("a line for T1 links batch-alerts, which is not its idea")

    # Disagreements in the reasoning file.

    def test_opposing_claims_need_a_disagreement_only_across_sources(self):
        # T1 has claims for and against it from one video, and the example is complete.
        self.reason(("| Quick check | web-invented-page 4 | none |", "| Quick check | web-invented-page 4 | web-invented-two 2 |"),
                    ("- Predicts something with nothing to decide yet: web-invented-two 2\n", ""))
        self.assert_problems("T4 has claims for and against it from different sources")
        self.reason(("## Topics", "- T4: no conflict: the second names a cost, and both can hold.\n\n## Topics"))
        self.assert_complete()

    def test_checks_the_sides_and_what_a_disagreement_affects(self):
        self.reason(("- No: yt-INVENTEDvid 9", "- No: none"))
        self.assert_problems("D1: side No has no claims")
        self.reason(("- No: none", "- No: yt-INVENTEDvid 9, 8"))
        self.assert_problems("D1 does not say that it affects T3")
        self.reason(("yt-INVENTEDvid 9, 8", "yt-INVENTEDvid 9"), ("T2 (Yes)", "T2 (No)"))
        self.change("recommendations", "batch-alerts", ("is on Yes", "is on No"))
        self.assert_problems("D1 puts T2 on side No, but its Claims for put it on Yes")

    def test_refuses_a_label_with_nothing_after_it(self):
        self.reason(("Label: depends. Yes for routine updates; no for a failed delivery, which the customer must act on", "Label: depends."))
        self.assert_problems('D1: "depends" needs')

    # Names that lead nowhere.

    def test_refuses_a_summary_that_names_no_topic_or_disagreement_of_the_run(self):
        self.reason(("in batches (T2).", "in batches (T2, T999)."), ("annoys customers (D1)", "annoys customers (D9; T2)"))
        expected = ("What the sources say together names T999, but there is no such topic", "names D9, but there is no such disagreement")
        self.assert_problems(*expected)
        self.write_shortlist()
        self.assert_problems(*expected)

    def test_refuses_a_move_of_an_idea_neither_run_has(self):
        self.reason(("- batch-alerts: New source", "- phantom: Judged again: no new facts\n- batch-alerts: New source"))
        self.assert_problems("phantom is under What moved, but is no idea of this run or the one before")

    def test_refuses_two_lines_for_one_disagreement(self):
        self.change("recommendations", "batch-alerts", (
            f"- **Sources disagree:** {ON_YES}",
            f"- **Sources disagree:** {ON_YES.replace('depends', 'unresolved')}\n- **Sources disagree:** {ON_YES}"))
        self.assert_problems("batch-alerts.md has more than one Sources disagree line for D1")

    def test_a_line_without_a_topic_may_link_only_an_idea_that_has_a_file(self):
        self.write_shortlist(("No new evidence.", "See [file](../recommendations/hosted-queue.md)."))
        self.assert_problems("a line under Already decided links hosted-queue, but there is no recommendation file hosted-queue.md")
        self.write("recommendations", "hosted-queue", idea(("yt-INVENTEDvid", 6), status="declined"))
        self.assert_complete()

    def test_names_a_number_too_long_to_read_and_a_claim_number_used_twice(self):
        long = "1" * 5000
        self.reason(("web-invented-page 7 |", f"web-invented-page {long} |"))
        self.assert_problems("T5: cannot read its Claims for", "No place for web-invented-page 7")
        self.reason((f"web-invented-page {long} |", "web-invented-page 7 |"))
        findings = self.subject / "02-parsing" / "findings" / "web-invented-page" / "findings.md"
        text = findings.read_text(encoding="utf-8")
        findings.write_text(text.replace("### 5. ", "### 4. "), encoding="utf-8")
        self.assert_problems("web-invented-page, findings.md: Claim 4: the number is used more than once",
                             "T4 names web-invented-page 4", "names web-invented-page 5")

    # The Explore entry's own file.

    def test_the_file_of_a_suggested_idea_names_this_runs_disagreements(self):
        for old, new, expected in (
            ("reasoning/2027-01-10.md", "reasoning/2026-12-28.md", "does not name reasoning/2027-01-10.md"),
            (", depends.", ", unresolved.", "says D1 is unresolved and the idea is on Yes"),
            ("is on Yes", "is on No", "the idea is on No"),
            ("D1 in", "D2 in", None),
            (ON_YES, NONE_FOUND, "does not name D1"),
            (f"- **Sources disagree:** {ON_YES}\n", "", 'has no "Sources disagree" line'),
        ):
            with self.subTest(new):
                before = self.path("recommendations", "batch-alerts").read_text(encoding="utf-8")
                self.change("recommendations", "batch-alerts", (old, new))
                self.assert_problems(*([expected] if expected else ["does not name D1", "names D2, which does not affect it"]))
                self.write("recommendations", "batch-alerts", before)

    def test_a_file_the_owner_decided_on_keeps_its_line(self):
        self.change("recommendations", "batch-alerts", (f"- **Sources disagree:** {ON_YES}\n", ""), ("suggested", "declined"))
        self.assert_complete()

    def test_an_explore_file_needs_a_known_type(self):
        self.change("recommendations", "batch-alerts", ("- Type: practice to change\n", ""))
        self.change("recommendations", "cache-courier-replies", ("experiment to run", "experiment"))
        self.assert_problems('batch-alerts.md: its Type is ""', 'cache-courier-replies.md: its Type is "experiment"')

    # The shortlist.

    def test_the_two_files_put_each_topic_in_the_same_group(self):
        self.write_shortlist(("- Choosing a font for printed labels (T5): nothing in the project's goals.", "- Nothing."),
                             ("## Considered, not listed\n\n- Nothing.", "## Considered, not listed\n\n- Labels (T4)."))
        self.assert_problems("T5 belongs under No match, but is not in it", "T4 is under Quick checks and Considered, not listed")
        self.write_shortlist(("batch-alerts.md", "courier-jobs-table.md"))
        self.assert_problems("Explore 1 is courier-jobs-table, which the reasoning file does not put under Explore",
                             "Explore 1 names D1, which does not affect it", "T2 belongs under Explore, but is not in it",
                             'Explore 1 has the type "practice to change"')

    def test_a_line_that_names_no_topic_still_puts_its_idea_in_a_group(self):
        self.write_shortlist(("No new evidence.", "See [this](../recommendations/courier-jobs-table.md)."))
        self.assert_problems("courier-jobs-table is under Already decided; the reasoning file puts it under Already under way")

    def test_a_shortlist_line_names_exactly_its_disagreements(self):
        for old, new, expected in (
            ("| D1, depends |", "| none |", "Explore 1 does not name D1"),
            ("| D1, depends |", "| D1, unresolved |", "Explore 1 says D1 is unresolved"),
            ("| experiment to run | none |", "| experiment to run | D1, depends |", "Explore 2 names D1, which does not affect it"),
            ("| D1, depends |", "| D1, depends; other side: T4 |", "Explore 1 names T4, which is not on the other side"),
            ("(T4)", "(T4; D1 depends)", 'cannot read "D1 depends"'),
        ):
            with self.subTest(new):
                self.write_shortlist((old, new))
                self.assert_problems(expected)

    def put_quick_check_on_the_other_side(self):
        self.reason(("| Quick check | web-invented-page 4 |", "| Quick check | web-invented-page 4; yt-INVENTEDvid 9 |"),
                    ("Affects: T2 (Yes)", "Affects: T2 (Yes), T4 (No)"))

    def test_entries_on_opposite_sides_name_each_other(self):
        self.put_quick_check_on_the_other_side()
        self.write_shortlist()
        self.assert_problems("Explore 1 does not name T4", "T4 does not name D1")
        self.write_shortlist(("(T4)", "(T4; D1, depends)"))
        self.assert_problems("Explore 1 does not name T4", "T4 does not name Explore 1")
        self.write_shortlist(("(T4)", "(T4; D1, depends; other side: Explore 1)"),
                             ("| D1, depends |", "| D1, depends; other side: T4 |"))
        self.assert_complete()

    def test_an_entry_on_both_sides_names_no_other_and_no_other_names_it(self):
        self.put_quick_check_on_the_other_side()
        self.reason(("| Explore: batch-alerts | web-invented-page 6; web-invented-two 1 | yt-INVENTEDvid 9 |",
                     "| Explore: batch-alerts | web-invented-page 6; web-invented-two 1; yt-INVENTEDvid 9 | none |"),
                    ("T2 (Yes)", "T2 (both)"))
        self.change("recommendations", "batch-alerts", ("is on Yes, for", "is on both, for"))
        self.write_shortlist(("(T4)", "(T4; D1, depends)"))
        self.assert_complete()

    def test_entries_on_the_same_side_do_not_name_each_other(self):
        self.reason(("| Quick check | web-invented-page 4 | none |", "| Quick check | web-invented-page 4, 6 | yt-INVENTEDvid 9 |"),
                    ("Affects: T2 (Yes)", "Affects: T2 (Yes), T4 (Yes)"))
        self.write_shortlist(("(T4)", "(T4; D1, depends)"))
        self.assert_complete()

    def test_an_entry_in_two_disagreements_names_both(self):
        self.reason(("## Topics", ("### D2. Is a batch worth its delay?\n\n- Worth it: web-invented-two 1\n- Not worth it: web-invented-page 7\n"
                                  "- Label: unresolved. A week of measurements would settle it\n- Based on: the agent's reading\n"
                                  "- Affects: T2 (Worth it), T5 (Not worth it)\n\n## Topics")))
        self.change("recommendations", "batch-alerts", (
            ON_YES, ON_YES + "\n- **Sources disagree:** D2 in reasoning/2027-01-10.md, unresolved. Is a batch worth its delay? "
                             "This idea is on Worth it."))
        font = ("(T5)", "(T5; D2, unresolved; other side: Explore 1)")
        self.write_shortlist(font)
        self.assert_problems("Explore 1 does not name D2")
        self.write_shortlist(font, ("| D1, depends |", "| D1, depends / D2, unresolved; other side: T5 |"))
        self.assert_complete()

    def test_the_type_is_the_same_in_both_places(self):
        self.write_shortlist(("| practice to change |", "| tool to try |"))
        self.assert_problems('Explore 1 has the type "tool to try"; batch-alerts.md says "practice to change"')

    # Lines nothing can be read from.

    def test_names_lines_it_cannot_read_instead_of_passing_over_them(self):
        self.reason(("- Predicts something with nothing to decide yet: web-invented-two 2", "- Predicts something: web-invented-two two"),
                    ("## What the sources say together", "## Summary"))
        self.assert_problems("Cannot read this line under Claims in no topic", "No place for web-invented-two 2",
                             'There is no "## What the sources say together" section')

    # When it cannot run.

    def test_does_not_run_without_its_files(self):
        for args, expected in (((str(self.subject),), "Usage"), ((str(self.subject), "2027-02-02"), "2027-02-02.md cannot be read")):
            with self.subTest(expected):
                result = self.run_check(*args)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn(expected, result.stderr)
        (self.subject / "02-parsing" / "INDEX.md").unlink()
        self.assertEqual(self.run_check().returncode, 2)


if __name__ == "__main__":
    unittest.main()
