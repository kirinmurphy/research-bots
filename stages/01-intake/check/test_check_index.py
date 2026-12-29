"""Run: python3 -m unittest discover -s stages/01-intake/check

Every source here is invented.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_index.py")
RECORD = "# A title\n\n- Kind: web page\n- Source: https://example.com\n- Taken in: 2026-12-15\n"
ROW = "| web-1 | web page | A title | 2026-12-15 |"


class CheckIndexTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name).resolve() / "storage"

    def add(self, source, files, parent="sources"):
        folder = self.storage / "01-intake" / parent / source
        folder.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (folder / name).write_text(content, encoding="utf-8")

    def index(self, *rows):
        header = "# Sources\n\n| Id | Kind | Title | Taken in |\n| --- | --- | --- | --- |\n"
        (self.storage / "01-intake" / "INDEX.md").write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    def run_script(self, *args):
        command = [sys.executable, "-I", str(SCRIPT), *(args or [str(self.storage)])]
        return subprocess.run(command, capture_output=True, check=False, text=True)

    def lines(self, returncode):
        result = self.run_script()
        self.assertEqual(result.returncode, returncode, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout.splitlines()

    def make_unreadable(self, path):
        path = self.storage / "01-intake" / path
        mode = path.stat().st_mode
        path.chmod(0)
        self.addCleanup(path.chmod, mode)
        if os.access(path, os.R_OK):
            self.skipTest("this user can read every file")
        return path

    def test_reports_nothing_when_the_index_matches(self):
        self.add("web-1", {"source.md": RECORD.replace("A title", "Queues | workers"), "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"}, "failed")
        self.index(r"| web-1 | web page | Queues \| workers | 2026-12-15 |")
        self.assertEqual(self.lines(0), ["INDEX.md matches sources/"])

    def test_reports_each_difference_between_the_index_and_the_sources(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        self.index("| web-1 | document file | Another title | 2026-12-16 |", "| web-3 | web page | Gone | 2026-12-15 |")
        self.assertEqual(self.lines(1), [
            "INDEX.md: web-2 has no row",
            'INDEX.md: web-1 has the kind "document file", but its record says "web page"',
            'INDEX.md: web-1 has the title "Another title", but its record says "A title"',
            'INDEX.md: web-1 has the date "2026-12-16", but its record says "2026-12-15"',
            "INDEX.md: web-3 has a row but no folder in sources/",
        ])

    def test_reports_a_difference_the_terminal_cannot_show(self):
        self.add("web-1", {"source.md": RECORD.replace("A title", "日本"), "page.md": "x"})
        self.index(ROW)
        # Without -I, which makes Python ignore PYTHONIOENCODING.
        command = [sys.executable, str(SCRIPT), str(self.storage)]
        result = subprocess.run(command, capture_output=True, check=False,
                                env={**os.environ, "PYTHONIOENCODING": "ascii"})
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(b'web-1 has the title "A title"', result.stdout)

    def test_reports_a_source_with_two_rows(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW, ROW)
        self.assertEqual(self.lines(1), ["INDEX.md: web-1 has 2 rows"])

    def test_reports_every_source_when_there_is_no_index(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.assertEqual(self.lines(1), ["INDEX.md: web-1 has no row"])
        self.index(ROW)
        self.assertEqual(self.lines(0), ["INDEX.md matches sources/"])

    def test_names_a_record_it_cannot_read_and_still_compares_the_others(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW)
        path = self.make_unreadable("sources/web-1/source.md")
        self.assertEqual(self.lines(1), [f"Could not read {path}: Permission denied", "INDEX.md: web-2 has no row"])

    def test_names_a_folder_with_no_record_as_unreadable(self):
        self.add("web-1", {"page.md": "x"})
        self.index("| web-1 |  | web-1 |  |")
        path = self.storage / "01-intake" / "sources" / "web-1" / "source.md"
        self.assertEqual(self.lines(1), [f"Could not read {path}: No such file or directory"])

    def assert_cannot_run(self, result, message):
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)

    def test_cannot_run_without_exactly_one_subject_folder(self):
        self.add("web-1", {"source.md": RECORD})
        command = [sys.executable, "-I", str(SCRIPT)]
        result = subprocess.run(command, capture_output=True, check=False, text=True)
        self.assert_cannot_run(result, "Usage: check_index.py <subject folder>")
        self.assert_cannot_run(self.run_script(str(self.storage), str(self.storage)), "Usage:")

    def test_cannot_run_without_an_intake_folder(self):
        self.storage.mkdir()
        self.assert_cannot_run(self.run_script(), f"No 01-intake folder in {self.storage}. Check the subject folder path")

    def test_cannot_run_when_the_index_cannot_be_read(self):
        self.add("web-1", {"source.md": RECORD})
        self.index(ROW)
        path = self.make_unreadable("INDEX.md")
        self.assert_cannot_run(self.run_script(), f"Could not read {path}: Permission denied")

    def test_cannot_run_when_the_sources_folder_cannot_be_read(self):
        self.add("web-1", {"source.md": RECORD})
        self.index(ROW)
        self.make_unreadable("sources")
        self.assert_cannot_run(self.run_script(), "The check did not run")

    def test_cannot_run_when_the_sources_folder_can_be_listed_but_not_entered(self):
        # Without this, a source folder the check cannot look inside would be skipped, and a
        # source with no row yet would pass as a match.
        self.add("web-1", {"source.md": RECORD})
        self.index()
        sources = self.storage / "01-intake" / "sources"
        mode = sources.stat().st_mode
        sources.chmod(0o444)
        self.addCleanup(sources.chmod, mode)
        if os.access(sources / "web-1", os.R_OK):
            self.skipTest("this user can enter every folder")
        self.assert_cannot_run(self.run_script(), "The check did not run")

    def test_cannot_run_when_sources_is_a_file(self):
        (self.storage / "01-intake").mkdir(parents=True)
        (self.storage / "01-intake" / "sources").write_text("x", encoding="utf-8")
        self.assert_cannot_run(self.run_script(), "sources is not a folder")

    def test_cannot_run_for_a_path_that_cannot_be_resolved(self):
        self.assert_cannot_run(self.run_script("~no-such-user-for-this-test/storage"), "The check did not run")


if __name__ == "__main__":
    unittest.main()
