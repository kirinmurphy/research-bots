"""Run: python3 scripts/run_tests.py stages/01-intake/index

Every source here is invented.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("build_index.py")
RECORD = "# A title\n\n- Kind: web page\n- Source: https://example.com\n- Taken in: 2026-12-15\n"
HEAD = "# Sources\n\n| Id | Kind | Title | Taken in |\n| --- | --- | --- | --- |\n"
ROW = "| web-1 | web page | A title | 2026-12-15 |\n"


class BuildIndexTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.subject = Path(temp.name).resolve() / "programming"
        self.index = self.subject / "01-intake" / "INDEX.md"

    def add(self, source, record=RECORD, check="pass\n", parent="sources"):
        folder = self.subject / "01-intake" / parent / source
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in (("source.md", record), ("check.md", check)):
            if text is not None:
                (folder / name).write_text(text, encoding="utf-8")

    def run_script(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *(args or [str(self.subject)])],
                              capture_output=True, check=False, text=True)

    def build(self, returncode=0):
        """The index and what was printed, without the closing count."""
        result = self.run_script()
        self.assertEqual(result.returncode, returncode, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        return self.index.read_text(encoding="utf-8"), result.stdout.splitlines()[:-1]

    def make_unreadable(self, path, mode=0):
        before = path.stat().st_mode
        path.chmod(mode)
        self.addCleanup(path.chmod, before)
        if os.access(path / "x" if path.is_dir() else path, os.R_OK):
            self.skipTest("this user can read every file")

    def test_starts_an_index_from_the_sources_and_leaves_failed_copies_out(self):
        self.add("web-1")
        self.add("web-2", RECORD.replace("A title", "Queues | workers"))
        self.add("web-3", parent="failed")
        text, lines = self.build()
        self.assertEqual(text, HEAD + ROW + "| web-2 | web page | Queues \\| workers | 2026-12-15 |\n")
        self.assertEqual(lines, ["Added web-1", "Added web-2"])
        self.assertEqual(self.build(), (text, []))

    def test_corrects_adds_and_drops_rows_and_keeps_their_order_and_other_text(self):
        for name in ("web-1", "web-2", "web-3"):
            self.add(name)
        self.index.write_text(
            HEAD.replace("\n\n|", "\n\nA note.\n\n|") + ROW.replace("web-1", "web-3") + ROW.replace("A title", "Old title")
            + ROW.replace("web-1", "web-3") + "\nA line below.\n", encoding="utf-8")
        text, lines = self.build()
        self.assertEqual(text, HEAD.replace("\n\n|", "\n\nA note.\n\n|") + ROW.replace("web-1", "web-3") + ROW
                         + ROW.replace("web-1", "web-2") + "\nA line below.\n")
        self.assertEqual(lines, ["Corrected the row for web-1", "Removed a second row for web-3", "Added web-2"])

    def test_keeps_a_row_whose_folder_is_gone(self):
        self.add("web-1")
        gone = ROW.replace("web-1", "web-9")
        self.index.write_text(HEAD + gone + ROW, encoding="utf-8")
        text, lines = self.build(1)
        self.assertEqual(text, HEAD + gone + ROW)
        self.assertEqual(lines, ["Ask the owner: web-9 has a row but no folder in sources/"])

    def test_gives_no_row_to_a_source_that_is_not_ready(self):
        self.add("web-1", check=None)
        self.add("web-2", check="fail: page.md is empty\n")
        self.add("web-3", RECORD + "- Accepted: 2026-12-16, good enough\n", check="fail: page.md is empty\n")
        text, lines = self.build(1)
        self.assertEqual(text, HEAD + ROW.replace("web-1", "web-3"))
        self.assertEqual(lines, [
            "Added web-3",
            "Ask the owner: web-1 has no row: it has no check.md, so it was never checked",
            "Ask the owner: web-2 has no row: its check.md says fail, and its record has no Accepted line",
        ])

    def test_keeps_correcting_the_row_a_source_already_has_whatever_its_check_says(self):
        self.add("web-1", check=None)
        self.add("web-2", check="fail: page.md is empty\n")
        second = ROW.replace("web-1", "web-2")
        self.index.write_text(HEAD + ROW.replace("A title", "Old title") + second, encoding="utf-8")
        self.assertEqual(self.build(), (HEAD + ROW + second, ["Corrected the row for web-1"]))

    def test_leaves_the_row_of_a_record_it_cannot_read(self):
        self.add("web-1", record=None)
        self.add("web-2")
        old = "| web-1 | web page | What it said | 2026-12-15 |\n"
        self.index.write_text(HEAD + old, encoding="utf-8")
        text, lines = self.build(1)
        self.assertEqual(text, HEAD + old + ROW.replace("web-1", "web-2"))
        self.assertEqual(lines[0], "Added web-2")
        self.assertIn("web-1 keeps its row unchecked: could not read", lines[1])

    def assert_cannot_run(self, result, message):
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)

    def test_cannot_run_without_exactly_one_subject_folder_that_holds_intake(self):
        self.assert_cannot_run(self.run_script("one", "two"), "Usage: build_index.py <subject folder>")
        self.assert_cannot_run(self.run_script(), f"No 01-intake folder in {self.subject}")
        self.assert_cannot_run(self.run_script("~no-such-user-for-this-test/storage"), "The index was not built")

    def test_cannot_run_when_the_index_or_sources_cannot_be_read(self):
        self.add("web-1")
        self.index.write_text(HEAD + ROW, encoding="utf-8")
        for path, mode in ((self.index, 0), (self.index.parent / "sources", 0), (self.index.parent / "sources", 0o444)):
            with self.subTest(path=path.name, mode=mode):
                before = path.stat().st_mode
                self.make_unreadable(path, mode)
                self.assert_cannot_run(self.run_script(), "The index was not built")
                path.chmod(before)
        self.assertEqual(self.index.read_text(encoding="utf-8"), HEAD + ROW)

    def test_cannot_run_when_sources_is_a_file(self):
        self.index.parent.mkdir(parents=True)
        (self.index.parent / "sources").write_text("x", encoding="utf-8")
        self.assert_cannot_run(self.run_script(), "sources is not a folder")

    def test_prints_a_title_or_name_the_terminal_cannot_show(self):
        self.add("日本")
        # Without -I, which makes Python ignore PYTHONIOENCODING.
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.subject)], capture_output=True, check=False,
                                env={**os.environ, "PYTHONIOENCODING": "ascii"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"Added ", result.stdout)


if __name__ == "__main__":
    unittest.main()
