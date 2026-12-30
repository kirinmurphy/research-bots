"""Run: python3 scripts/run_tests.py stages/02-parsing/coverage-check

Every source and findings file here is invented.
"""
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).with_name("update_check.py")
MISSED = '- Retries need a count. Quote: "Keep an attempts column."'
UNSUPPORTED = '- Claim 1 says "any team"; its quote says "if you run Postgres".'


def findings(*claims):
    body = "".join(f'### {n}. A claim.\n\n- Quote: "Words."\n\n' for n in claims)
    return f"# Findings: Queues\n\n- Source: web-1\n\n## Claims\n\n{body}## Open questions\n\n### 99. Not a claim.\n"


class CheckFileCase(unittest.TestCase):
    """What every class here uses. Several classes, because the runner runs classes side by side."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve() / "home-energy" / "02-parsing" / "findings" / "web-1"
        self.folder.mkdir(parents=True)
        self.findings = self.folder / "findings.md"
        self.findings.write_text(findings(1, 2), encoding="utf-8")
        self.check = self.folder / "check.md"

    def run_script(self, *args, returncode=0):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, check=False, text=True)
        self.assertEqual(result.returncode, returncode, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def read_pass(self, number, *suggestions):
        """Add what a fresh reader writes."""
        body = "### Missed\n\n" + "\n".join(suggestions) if suggestions else "Nothing to add."
        with self.check.open("a", encoding="utf-8") as file:
            file.write(f"\n## Pass {number}, by a model, as a subagent\n\n{body}\n")

    def verdict(self):
        return self.check.read_text(encoding="utf-8").splitlines()[0]

    def refuses(self, *args, saying, returncode=1):
        before = self.check.read_text(encoding="utf-8") if self.check.exists() else None
        self.assertIn(saying, self.run_script(*args, returncode=returncode))
        self.assertEqual(before, self.check.read_text(encoding="utf-8") if self.check.exists() else None)

    def reach_pass_3(self):
        self.run_script("start", self.findings)
        for number in (1, 2):
            self.read_pass(number, UNSUPPORTED)
            self.run_script("answer", self.check, "Narrowed claim 1.")
            self.run_script("next", self.check)


class StartTest(CheckFileCase):
    def test_start_writes_the_file_and_the_readers_prompt(self):
        output = self.run_script("start", self.findings)
        self.assertIn("for subject home-energy, source web-1, findings file findings.md, check file check.md, pass 1.", output)
        text = self.check.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("fail: pass 1 not yet answered\n\n# Coverage check: Queues\n\n- Findings: findings.md\n- Procedure: research-bots@"))
        self.assertTrue(text.endswith("\n- Passes: 1 of at most 3\n"))

    def test_names_a_linked_subject_folder_as_storage_does(self):
        subject = self.folder.parents[2]
        link = subject.with_name("garden")
        link.symlink_to(subject, target_is_directory=True)
        output = self.run_script("start", link / self.findings.relative_to(subject))
        self.assertIn("for subject garden, source web-1", output)

    def test_refuses_findings_outside_a_subject_folder(self):
        misplaced = self.folder.parents[2] / "findings.md"
        misplaced.write_text(findings(1), encoding="utf-8")
        self.refuses("start", misplaced, saying="is not in <subject folder>", returncode=2)
        self.assertFalse(misplaced.with_name("check.md").exists())


class VerdictTest(CheckFileCase):
    def test_a_pass_that_changes_nothing_ends_the_check(self):
        self.run_script("start", self.findings)
        self.read_pass(1, MISSED)
        self.run_script("answer", self.check, "Turned down: the source gives no figure.")
        self.run_script("next", self.check)
        self.assertEqual(self.verdict(), "pass")
        self.refuses("next", self.check, saying="has no open pass")

    def test_nothing_to_add_ends_the_check(self):
        self.run_script("start", self.findings)
        self.read_pass(1)
        self.run_script("next", self.check)
        self.assertEqual(self.verdict(), "pass")

    def test_a_change_opens_the_next_pass(self):
        self.run_script("start", self.findings)
        self.read_pass(1, MISSED, UNSUPPORTED)
        self.findings.write_text(findings(1, 2, 3), encoding="utf-8")
        self.run_script("answer", self.check, "Added as claim 3.", "Narrowed claim 1. Added a quote to claim 1.")
        self.assertIn("check file check.md, pass 2.", self.run_script("next", self.check))
        self.assertEqual(self.verdict(), "fail: pass 2 not yet answered")
        text = self.check.read_text(encoding="utf-8")
        self.assertIn(f"{MISSED} Added as claim 3.\n{UNSUPPORTED} Narrowed claim 1. Added a quote to claim 1.\n", text)
        self.assertIn("- Passes: 2 of at most 3\n", text)


class LastPassTest(CheckFileCase):
    def test_the_last_pass_fails_only_when_it_adds_or_drops_a_claim(self):
        for outcome, claims, verdict in (
            ("Added as claim 3.", (1, 2, 3), "fail: the last allowed pass still added or dropped a claim"),
            ("Dropped claim 2.", (1,), "fail: the last allowed pass still added or dropped a claim"),
            ("Narrowed claim 2. Added a quote to claim 2.", (1, 2), "pass: no reader has read pass 3's corrections to claims 2"),
            ("Turned down: too small.", (1, 2), "pass"),
        ):
            with self.subTest(outcome):
                self.check.unlink(missing_ok=True)
                self.findings.write_text(findings(1, 2), encoding="utf-8")
                self.reach_pass_3()
                self.read_pass(3, MISSED)
                self.findings.write_text(findings(*claims), encoding="utf-8")
                self.run_script("answer", self.check, outcome)
                self.run_script("next", self.check)
                self.assertEqual(self.verdict(), verdict)


class AnswerTest(CheckFileCase):
    def test_waits_for_a_whole_pass_and_every_answer(self):
        self.run_script("start", self.findings)
        self.refuses("next", self.check, saying="has not written")
        self.read_pass(1, MISSED, UNSUPPORTED)
        self.refuses("next", self.check, saying="2 suggestions without an outcome")
        self.refuses("answer", self.check, "Narrowed claim 1.", saying="1 outcomes were given")
        self.refuses("answer", self.check, "Narrowed claim 1.", "Declined.", saying="is not an outcome")

    def test_a_reason_cannot_pass_for_a_change(self):
        self.run_script("start", self.findings)
        self.read_pass(1, MISSED)
        self.refuses("answer", self.check, "Turned down: pass 1 already has it as Added as claim 1.", saying="reads as a change too")

    def test_counts_a_change_after_a_suggestion_that_quotes_a_rejection(self):
        self.run_script("start", self.findings)
        self.read_pass(1, "- Pass 1 wrote Turned down: too small, but the source stresses it.")
        text = self.check.read_text(encoding="utf-8")
        self.check.write_text(text.replace("stresses it.", "stresses it. Narrowed claim 1."), encoding="utf-8")
        self.assertIn("pass 2.", self.run_script("next", self.check))

    def test_answers_only_what_an_interrupted_run_left(self):
        self.run_script("start", self.findings)
        self.read_pass(1, f"{MISSED} Turned down: too small.", UNSUPPORTED)
        self.run_script("answer", self.check, "Narrowed claim 1.")
        self.assertIn(f"{UNSUPPORTED} Narrowed claim 1.", self.check.read_text(encoding="utf-8"))

    def test_a_suggestion_that_mentions_an_earlier_outcome_is_not_answered(self):
        self.run_script("start", self.findings)
        self.read_pass(1, '- Pass 1 wrote "Turned down: too small." but the source stresses it. Quote: "It matters."')
        self.refuses("next", self.check, saying="without an outcome")

    def test_refuses_an_unfinished_or_misshapen_pass(self):
        for body in ("", "- One suggestion\nthat runs on.\n", f"Nothing to add.\n\n{MISSED}\n"):
            with self.subTest(body):
                self.check.unlink(missing_ok=True)
                self.run_script("start", self.findings)
                with self.check.open("a", encoding="utf-8") as file:
                    file.write(f"\n## Pass 1, by a model, as a subagent\n\n{body}")
                self.refuses("next", self.check, saying="pass 1")

    def test_refuses_an_outcome_the_findings_do_not_show(self):
        self.run_script("start", self.findings)
        self.read_pass(1, MISSED)
        self.run_script("answer", self.check, "Added as claim 3.")
        self.refuses("next", self.check, saying="has no claim 3")


class AgainAndUnusualTest(CheckFileCase):
    def test_starts_another_check_only_when_told_and_the_first_has_ended(self):
        self.refuses("start", self.findings, "--again", saying="no check yet")
        self.run_script("start", self.findings)
        self.refuses("start", self.findings, saying="has not ended")
        self.refuses("start", self.findings, "--again", saying="has not ended")
        self.read_pass(1)
        self.run_script("next", self.check)
        self.refuses("start", self.findings, saying="already there")
        self.run_script("start", self.findings, "--again")
        self.assertTrue((self.folder / f"recheck-{date.today().isoformat()}.md").is_file())

    def test_names_the_check_of_dated_findings(self):
        dated = self.folder / "findings-2026-12-18-2.md"
        dated.write_text(findings(1), encoding="utf-8")
        self.run_script("start", dated)
        self.assertTrue((self.folder / "check-2026-12-18-2.md").is_file())

    def test_no_reader_ends_the_check_and_takes_the_pass_off(self):
        self.run_script("start", self.findings)
        self.run_script("no-reader", self.check)
        self.assertEqual(self.verdict(), "fail: no fresh reader could be run")
        self.assertIn("- Passes: 0 of at most 3\n", self.check.read_text(encoding="utf-8"))

    def test_reports_what_it_cannot_read(self):
        self.refuses("next", self.check, saying="FileNotFoundError", returncode=2)
        self.refuses("start", self.folder / "notes.md", saying="is not named", returncode=2)


if __name__ == "__main__":
    unittest.main()
