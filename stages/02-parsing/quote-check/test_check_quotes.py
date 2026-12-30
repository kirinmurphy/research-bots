"""Run: python3 -m unittest discover -s stages/02-parsing/quote-check

Every source and findings file here is invented.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_quotes.py")

SOURCE_ID = "yt-INVENTEDvid"
SOURCE_FILE = "transcript_INVENTEDvid.txt"
SOURCE_TEXT = (
    "Welcome back to the channel. If you already run Postgres, a jobs table with row locks "
    "will carry you a long way. Past a few hundred jobs a second, polling the table starts "
    "to hurt the database. We concatenate the logs every night. The cat sat down. "
    "Retries are cheap. Retries are cheap. He said \"use a queue\" and left.\n"
)


SPEAKERS = "- Speakers: Ana Example (works at QueueCo)"
STAKE = "- Stake: Ana's employer sells a hosted queue"
QUOTE = "The cat sat down."


def claim(number, *quotes, text="An invented claim.", support=("- Basis: asserted",)):
    lines = [f"### {number}. {text}", ""]
    lines += [f'- Quote: "{quote}"' for quote in quotes]
    lines += ["- Kind: fact", *support, "- Status: unverified", ""]
    return "\n".join(lines)


def older_findings(*claims):
    return findings(*claims, about=())


def findings(*claims, source=SOURCE_ID, file=SOURCE_FILE, about=(SPEAKERS, STAKE)):
    header = ["# Findings: An invented video", ""]
    if source is not None:
        header.append(f"- Source: {source}")
    if file is not None:
        header.append(f"- File: {file}")
    header += [*about, "- Parsed: 2026-12-18, by an invented model", "- Procedure: research-bots@abc1234"]
    body = "\n".join(header) + "\n\n## Summary\n\nAn invented summary.\n\n## Claims\n\n"
    body += "\n".join(claims)
    return body + "\n## Open questions\n\n- An invented question?\n"


class QuoteCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.source = root / SOURCE_ID / SOURCE_FILE
        self.source.parent.mkdir()
        self.source.write_text(SOURCE_TEXT, encoding="utf-8")
        self.findings = root / "findings.md"

    def run_check(self, findings_text, *args):
        if findings_text is not None:
            self.findings.write_text(findings_text, encoding="utf-8")
        argv = args or (str(self.findings), str(self.source))
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *argv], capture_output=True, text=True, check=False
        )

    def assert_fails(self, result, *expected):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        output = result.stdout + result.stderr
        for text in expected:
            self.assertIn(text, output)

    def assert_did_not_run(self, result, expected):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(expected, result.stderr)

    # Every quote found once.

    def test_every_quote_found_once_passes(self):
        result = self.run_check(findings(
            claim(1, "If you already run Postgres, a jobs table with row locks will carry you a long way."),
            claim(2, "Past a few hundred jobs a second, polling the table starts to hurt the database."),
        ))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "2 of 2 quotes found once")

    # Quote not in the file.

    def test_missing_quote_is_listed_with_its_claim(self):
        result = self.run_check(findings(claim(3, "Kafka is always the answer.")))
        self.assert_fails(result, "Claim 3", "not found", "Kafka is always the answer.", "0 of 1 quotes found once")

    def test_only_the_failing_quote_of_several_is_listed(self):
        result = self.run_check(findings(claim(
            1, "The cat sat down.", "The dog sat down.", "We concatenate the logs every night.",
        )))
        self.assert_fails(result, "The dog sat down.", "2 of 3 quotes found once")
        self.assertNotIn("The cat sat down.", result.stdout)
        self.assertNotIn("We concatenate", result.stdout)

    def test_a_changed_word_is_refused(self):
        result = self.run_check(findings(claim(1, "Past a few thousand jobs a second, polling the table starts to hurt the database.")))
        self.assert_fails(result, "Claim 1", "not found")

    def test_changed_capital_letters_are_refused(self):
        result = self.run_check(findings(claim(1, "past a few hundred jobs a second, polling the table starts to hurt the database.")))
        self.assert_fails(result, "Claim 1", "not found")

    def test_a_quote_inside_a_longer_word_is_refused(self):
        result = self.run_check(findings(claim(1, "cat")))
        # "cat" stands alone once ("The cat sat") and inside "concatenate" once.
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.run_check(findings(claim(1, "concat")))
        self.assert_fails(result, "Claim 1", "not found")
        result = self.run_check(findings(claim(1, "atenate the logs")))
        self.assert_fails(result, "Claim 1", "not found")

    # Quote in the file more than once.

    def test_repeated_quote_is_listed_with_its_count(self):
        result = self.run_check(findings(claim(4, "Retries are cheap.")))
        self.assert_fails(result, "Claim 4", "found 2 times", "Retries are cheap.")

    # Claim with no quote, or a Quote line with no quote marks or no words.

    def test_claim_without_quote_fails(self):
        result = self.run_check(findings(
            claim(1, "The cat sat down."),
            "### 2. A claim with nothing behind it.\n\n- Kind: opinion\n- Basis: asserted\n- Status: unverified\n",
        ))
        self.assert_fails(result, "Claim 2", "no quote")

    def test_quote_line_without_quote_marks_fails(self):
        text = findings(claim(1, "The cat sat down.")).replace('- Quote: "The cat sat down."', "- Quote: The cat sat down.")
        result = self.run_check(text)
        self.assert_fails(result, "Claim 1", "quote mark at each end")
        self.assertNotIn("no quote.", result.stdout)

    def test_quote_line_with_no_words_fails(self):
        result = self.run_check(findings(claim(1, "  ")))
        self.assert_fails(result, "Claim 1", "no words")

    def test_malformed_quote_line_beside_valid_ones_fails(self):
        text = findings(claim(1, "The cat sat down.", "Retries are cheap. He said"))
        text = text.replace('- Quote: "Retries are cheap. He said"', '- Quote: "Retries are cheap. He said')
        result = self.run_check(text)
        self.assert_fails(result, "Claim 1", "quote mark at each end", "1 of 2 quotes found once")

    # Any other line under ## Claims.

    def test_unknown_line_under_claims_fails(self):
        text = findings(claim(1, "The cat sat down.")).replace("- Kind: fact", "- Kinds: fact")
        result = self.run_check(text)
        self.assert_fails(result, "- Kinds: fact")

    def test_misspelled_quote_field_cannot_hide_a_quote(self):
        text = findings(claim(1, "The cat sat down.", "Kafka is always the answer."))
        text = text.replace('- Quote: "Kafka', '- Qoute: "Kafka')
        result = self.run_check(text)
        self.assert_fails(result, '- Qoute: "Kafka is always the answer."')

    def test_malformed_claim_heading_beside_valid_ones_fails(self):
        text = findings(
            claim(1, "The cat sat down."),
            claim(2, "Kafka is always the answer.").replace("### 2.", "### Two."),
        )
        result = self.run_check(text)
        self.assert_fails(result, "### Two. An invented claim.")

    def test_a_repeated_claim_number_fails(self):
        result = self.run_check(findings(claim(2, "The cat sat down."), claim(2, "We concatenate the logs every night.")))
        self.assert_fails(result, "Claim 2", "more than once")

    def test_field_before_any_claim_heading_fails(self):
        text = findings(claim(1, "The cat sat down.")).replace("## Claims\n\n", '## Claims\n\n- Quote: "Kafka is always the answer."\n')
        result = self.run_check(text)
        self.assert_fails(result, "Kafka is always the answer.")

    def test_section_field_is_allowed(self):
        text = findings(claim(1, "The cat sat down.")).replace(
            '- Quote: "The cat sat down."', '- Quote: "The cat sat down."\n- Section: Evenings'
        )
        result = self.run_check(text)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # No claims in the findings file.

    def test_no_claims_fails(self):
        result = self.run_check(findings())
        self.assert_fails(result, "no claims")

    def test_no_claims_section_fails(self):
        result = self.run_check("# Findings\n\n- Source: yt-INVENTEDvid\n- File: transcript_INVENTEDvid.txt\n")
        self.assert_fails(result, "no claims")

    # Source or File missing, or naming another file.

    def test_missing_source_line_fails(self):
        result = self.run_check(findings(claim(1, "The cat sat down."), source=None))
        self.assert_fails(result, "Source")

    def test_missing_file_line_fails(self):
        result = self.run_check(findings(claim(1, "The cat sat down."), file=None))
        self.assert_fails(result, "File")

    def test_source_naming_another_copy_fails(self):
        result = self.run_check(findings(claim(1, "The cat sat down."), source="yt-INVENTEDvid-2026-12-19"))
        self.assert_fails(result, "Source", "yt-INVENTEDvid-2026-12-19", SOURCE_ID)

    def test_file_naming_another_file_fails(self):
        result = self.run_check(findings(claim(1, "The cat sat down."), file="page.md"))
        self.assert_fails(result, "File", "page.md", SOURCE_FILE)

    # Who speaks, what they gain, and how each claim is supported.

    def assert_passes(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def run_older(self, text):
        self.findings.write_text(text, encoding="utf-8")
        return self.run_check(None, "--older", str(self.findings), str(self.source))

    def test_a_complete_file_passes(self):
        self.assert_passes(self.run_check(findings(
            claim(1, QUOTE, support=("- Basis: measured; the speaker's own logs", "- Goes stale with: QueueCo's price list")),
            claim(2, QUOTE, support=("- Basis: first-hand; runs it",)),
            claim(3, QUOTE, support=("- Basis: repeated; credits a survey",)),
            claim(4, QUOTE, support=("- Basis: asserted; builds it",)),
            claim(5, QUOTE, support=("- Basis: asserted",)),
        )))

    def test_speakers_and_stake_must_be_there_and_not_empty(self):
        for field, about in (
            ("Speakers", (STAKE,)), ("Speakers", ("- Speakers:", STAKE)),
            ("Stake", (SPEAKERS,)), ("Stake", (SPEAKERS, "- Stake:  ")),
        ):
            with self.subTest(about):
                self.assert_fails(self.run_check(findings(claim(1, QUOTE), about=about)), f"no {field} line")

    def test_speakers_and_stake_are_written_once(self):
        for field, line in (("Speakers", SPEAKERS), ("Stake", STAKE)):
            with self.subTest(field):
                result = self.run_check(findings(claim(1, QUOTE), about=(SPEAKERS, STAKE, line)))
                self.assert_fails(result, f"more than one {field} line")

    def test_each_claim_needs_one_basis_in_the_allowed_form(self):
        for support, expected in (
            ((), "no Basis line"),
            (("- Basis: asserted", "- Basis: asserted"), "more than one Basis line"),
            (("- Basis:",), "Basis must be one of"),
            (("- Basis: none",), "Basis must be one of"),
            (("- Basis: Measured; in logs",), "Basis must be one of"),
            (("- Basis: measured",), "Basis must be one of"),
            (("- Basis: first-hand;",), "Basis must be one of"),
            (("- Basis: asserted;",), "Basis must be one of"),
            (("- Basis: repeated, credits a survey",), "Basis must be one of"),
        ):
            with self.subTest(support):
                result = self.run_check(findings(claim(1, QUOTE), claim(2, QUOTE, support=support)))
                self.assert_fails(result, "Claim 2", expected)
                self.assertNotIn("Claim 1", result.stdout)

    def test_goes_stale_with_is_written_once_and_not_empty(self):
        stale = "- Goes stale with: QueueCo's price list"
        for lines, expected in (((stale, stale), "more than one Goes stale with"), (("- Goes stale with:",), "is empty")):
            with self.subTest(lines):
                result = self.run_check(findings(claim(1, QUOTE, support=("- Basis: asserted", *lines))))
                self.assert_fails(result, "Claim 1", expected)

    def test_an_older_file_passes_only_with_the_option(self):
        text = older_findings(claim(1, QUOTE, support=("- Evidence offered: none",)))
        self.assert_passes(self.run_older(text))
        self.assert_fails(self.run_check(text), "Evidence offered", "--older", "before this run")

    def test_the_option_still_checks_quotes(self):
        text = older_findings(claim(1, "Kafka is always the answer.", support=("- Evidence offered: none",)))
        self.assert_fails(self.run_older(text), "Claim 1", "not found")

    def test_a_file_that_mixes_both_shapes_fails_either_way(self):
        older = "- Evidence offered: none"
        for text, expected in (
            (findings(claim(1, QUOTE), claim(2, QUOTE, support=(older,))), "Claim 1: Basis"),
            (findings(claim(1, QUOTE, support=(older,))), "Speakers is not"),
            (older_findings(claim(1, QUOTE, support=(older, "- Goes stale with: a price"))), "Claim 1: Goes stale with"),
            (findings(claim(1, QUOTE, support=("- Basis: asserted", older))), "Stake is not"),
        ):
            with self.subTest(expected):
                self.assert_fails(self.run_check(text), "Write Basis instead", "--older refuses")
                self.assert_fails(self.run_older(text), expected)

    # Wrong arguments, or a file that cannot be read as text.

    def test_wrong_arguments_fail(self):
        result = self.run_check(None, str(self.source))
        self.assert_did_not_run(result, "Usage")

    def test_missing_file_fails(self):
        result = self.run_check(None, str(self.findings), str(self.source))
        self.assert_did_not_run(result, str(self.findings))

    def test_binary_source_fails(self):
        self.source.write_bytes(b"\xff\xfe\x00binary")
        result = self.run_check(findings(claim(1, "The cat sat down.")))
        self.assert_did_not_run(result, "text")

    # How it compares.

    def test_quote_across_a_line_break_or_non_breaking_space_is_found(self):
        self.source.write_text("Before.\nThe queue\n  drains\u00a0slowly at night. After.\n", encoding="utf-8")
        result = self.run_check(findings(claim(1, "The queue drains slowly at night.")))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_curly_marks_in_the_source_match_straight_marks_in_the_quote(self):
        self.source.write_text("He said \u201cdon\u2019t shard yet\u201d and left.\n", encoding="utf-8")
        result = self.run_check(findings(claim(1, "He said \"don't shard yet\" and left.")))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_a_quote_that_contains_quote_marks_is_read_whole(self):
        result = self.run_check(findings(claim(1, 'He said "use a queue" and left.')))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 of 1 quotes found once", result.stdout)

    def test_markdown_marks_are_compared_as_written(self):
        self.source.write_text("Keep **one** queue per team.\n", encoding="utf-8")
        result = self.run_check(findings(claim(1, "Keep **one** queue per team.")))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.run_check(findings(claim(1, "Keep one queue per team.")))
        self.assert_fails(result, "not found")

    # Read only.

    def test_both_files_are_left_unchanged(self):
        text = findings(claim(1, "The cat sat down."), claim(2, "Kafka is always the answer."))
        self.findings.write_text(text, encoding="utf-8")
        before = (self.findings.read_bytes(), self.source.read_bytes())
        self.run_check(None)
        self.assertEqual((self.findings.read_bytes(), self.source.read_bytes()), before)
        self.assertEqual(sorted(p.name for p in Path(self.tmp.name).rglob("*")),
                         sorted(["findings.md", SOURCE_ID, SOURCE_FILE]))


if __name__ == "__main__":
    unittest.main()
