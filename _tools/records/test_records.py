"""Run: python3 scripts/run_tests.py _tools/records

The scripts that use records.py test the rest of it through their own files.
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import make_row, read_fields, read_index, read_title, split_row

PROCEDURE_LINE = Path(__file__).with_name("procedure_line.py")


class RecordsTest(unittest.TestCase):
    def test_reads_a_title_and_fields(self):
        text = "Before.\n# A title \n\n- Taken in: 2026-12-15 \n- Notes:\n- not a field\n"
        self.assertEqual(read_title(text), "A title")
        self.assertEqual(read_title("## Lower"), "")
        self.assertEqual(read_fields(text), {"Taken in": "2026-12-15", "Notes": ""})

    def test_a_row_survives_bars_and_empty_cells(self):
        for cells in (["a | b", "c"], ["a", ""], ["", "b"], ["ends with a bar |", "x"]):
            with self.subTest(cells):
                self.assertEqual(split_row(make_row(cells)), cells)

    def test_a_table_without_a_rule_keeps_every_row(self):
        self.assertEqual(read_index("| a | b |\n| c | d |\n").rows, [["a", "b"], ["c", "d"]])


class ProcedureLineTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        self.root = Path(folder)
        for name in ("_tools/records", "stages/01-intake", "stages/02-parsing", "stages/_shared"):
            (self.root / name).mkdir(parents=True)
            (self.root / name / "rules.md").write_text("Rules.\n", encoding="utf-8")
        shutil.copy(PROCEDURE_LINE, self.root / "_tools" / "records")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "Start")
        self.line = f"- Procedure: research-bots@{self.git('rev-parse', '--short', 'HEAD')}"

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S607 - fixed commands; git is found on PATH like any developer tool

    def run_script(self, *args):
        return subprocess.run([sys.executable, "-I", str(self.root / "_tools" / "records" / PROCEDURE_LINE.name), *args],
                              capture_output=True, text=True, check=False)

    def test_names_the_commit_and_any_change_to_the_rules_that_apply(self):
        self.assertEqual(self.run_script("02-parsing").stdout.strip(), self.line)
        (self.root / "stages" / "01-intake" / "rules.md").write_text("Changed.\n", encoding="utf-8")
        self.assertEqual(self.run_script("02-parsing").stdout.strip(), self.line)
        self.assertEqual(self.run_script("01-intake").stdout.strip(), f"{self.line} (with uncommitted changes)")
        (self.root / "stages" / "_shared" / "rules.md").write_text("Changed.\n", encoding="utf-8")
        self.assertEqual(self.run_script("02-parsing").stdout.strip(), f"{self.line} (with uncommitted changes)")

    def test_refuses_a_stage_that_does_not_exist(self):
        for args in ((), ("09-gone",)):
            with self.subTest(args):
                self.assertEqual(self.run_script(*args).returncode, 2)


if __name__ == "__main__":
    unittest.main()
