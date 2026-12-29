"""Run: python3 scripts/run_tests.py stages/02-parsing/index

Every source and findings file here is invented.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("update_index.py")
HEAD = "# Findings\n\n| Source | Title | Findings | Claims | Parsed |\n| --- | --- | --- | --- | --- |\n"


def findings(claims=2, title="Queues | workers", source="web-1", parsed="2026-12-18"):
    body = "".join(f'### {n}. A claim.\n\n- Quote: "Words."\n\n' for n in range(1, claims + 1))
    return (f"# Findings: {title}\n\n- Source: {source}\n- File: page.md\n- Parsed: {parsed}, by a model\n\n## Summary\n\nWords.\n\n"
            f"## Claims\n\n{body}## Open questions\n\n### 9. Not a claim.\n")


def row(claims=2, file="findings.md", parsed="2026-12-18"):
    return f"| web-1 | Queues \\| workers | findings/web-1/{file} | {claims} | {parsed} |\n"


class UpdateIndexTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parsing = Path(temp.name).resolve() / "programming" / "02-parsing"
        self.index = self.parsing / "INDEX.md"

    def write(self, text=None, name="findings.md", source="web-1"):
        path = self.parsing / "findings" / source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(findings() if text is None else text, encoding="utf-8")
        return path

    def run_script(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, check=False, text=True)

    def update(self, *args, returncode=0):
        result = self.run_script(*args)
        self.assertEqual(result.returncode, returncode, result.stdout + result.stderr)
        return self.index.read_text(encoding="utf-8")

    def test_starts_an_index_then_updates_the_count_in_place(self):
        path = self.write()
        self.assertEqual(self.update(path), HEAD + row())
        other = "| web-2 | Other | findings/web-2/findings.md | 4 | 2026-12-19 |\n"
        self.index.write_text(HEAD + row() + other, encoding="utf-8")
        self.write(findings(3))
        self.assertEqual(self.update(path), HEAD + row(3) + other)

    def test_reads_what_the_quote_check_accepts(self):
        path = self.write("\ufeff" + findings().replace("## Claims\n", "## Claims  \n"))
        self.assertEqual(self.update(path), HEAD + row())

    def test_leaves_a_row_that_names_another_file_unless_told_to_replace_it(self):
        self.update(self.write())
        later = self.write(findings(1, parsed="2026-12-20"), "findings-2026-12-20.md")
        self.assertEqual(self.update(later, returncode=1), HEAD + row())
        self.assertEqual(self.update(later, "--reject", returncode=1), HEAD + row())
        self.assertEqual(self.update(later, "--replace"), HEAD + row(1, later.name, "2026-12-20"))

    def test_a_rejected_mark_stays_with_its_file_until_accepted_or_replaced(self):
        path = self.write()
        self.update(path)
        rejected = HEAD + row(parsed="2026-12-18 (rejected)")
        self.assertEqual(self.update(path, "--reject"), rejected)
        self.assertEqual(self.update(path), rejected)
        self.assertEqual(self.update(path, "--reject"), rejected)
        self.assertEqual(self.update(path, "--accept"), HEAD + row())
        self.update(path, "--reject")
        later = self.write(name="findings-2026-12-20.md")
        self.assertEqual(self.update(later, "--replace"), HEAD + row(file=later.name))

    def test_changes_nothing_when_there_is_no_row_to_mark_or_there_are_two(self):
        path = self.write()
        self.index.write_text(HEAD, encoding="utf-8")
        self.assertEqual(self.update(path, "--reject", returncode=1), HEAD)
        self.index.write_text(HEAD + row() + row(), encoding="utf-8")
        self.assertEqual(self.update(path, returncode=1), HEAD + row() + row())

    def test_cannot_run_for_a_file_that_is_incomplete_or_not_findings(self):
        cases = {
            "Source line": self.write(findings(source="web-9")),
            "needs a": self.write(findings(0), source="web-1", name="findings-2.md"),
            "date on its Parsed": self.write(findings(parsed="today"), name="findings-3.md"),
            "not a findings file": self.write(name="check.md"),
            "No such file": self.parsing / "findings" / "web-1" / "findings-4.md",
        }
        for message, path in cases.items():
            with self.subTest(message):
                result = self.run_script(path)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn(message, result.stderr)
        self.assertEqual(self.run_script().returncode, 2)
        self.assertEqual(self.run_script(self.write(), "--replace", "--reject").returncode, 2)
        self.assertFalse(self.index.exists())


if __name__ == "__main__":
    unittest.main()
