"""Run: python3 scripts/run_tests.py scripts

Each test copies the runner into a small throwaway repository.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_tests.py")
PASSING = "import unittest\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        pass\n"


class RunTestsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)  # noqa: S607 - git is found on PATH like any developer tool
        self.write("scripts/run_tests.py", SCRIPT.read_text(encoding="utf-8"))
        self.write("one/test_one.py", PASSING)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_script(self, *folders):
        return subprocess.run([sys.executable, str(self.root / "scripts" / "run_tests.py"), *folders],
                              capture_output=True, text=True, check=False)

    def test_every_class_in_every_folder_with_tests_runs(self):
        self.write("two/deep/test_two.py", PASSING + "\nclass Child(T):\n    pass\n")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for expected in ("one test_one.T: Ran 1 test", "two/deep test_two.T: Ran 1 test", "two/deep test_two.Child: Ran 1 test"):
            self.assertIn(f"passed  {expected}", result.stdout)

    def test_one_failure_fails_the_run_and_shows_its_output(self):
        self.write("two/test_two.py", PASSING.replace("pass\n", "self.fail('broken on purpose')\n"))
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAILED  two", result.stdout)
        self.assertIn("broken on purpose", result.stdout)
        self.assertIn("passed  one", result.stdout)

    def test_a_file_without_tests_or_that_cannot_be_imported_fails(self):
        for text, shown in (("", "no tests found in two"), ("import no_such_module\n", "No module named 'no_such_module'")):
            with self.subTest(shown):
                self.write("two/test_two.py", text)
                result = self.run_script("two")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(shown, result.stdout)

    def test_two_folders_may_use_the_same_file_name(self):
        self.write("two/test_one.py", PASSING)
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("passed  two test_one.T: Ran 1 test", result.stdout)

    def test_what_a_file_does_as_it_loads_is_kept(self):
        load_tests = ("import unittest\n\nclass T(unittest.TestCase):\n    bad = False\n    def runTest(self):\n"
                      "        self.assertFalse(self.bad, 'chosen by load_tests')\n\n"
                      "def load_tests(*_):\n    test = T()\n    test.bad = True\n    return unittest.TestSuite([test])\n")
        cases = (
            ("raise SystemExit(0)\n", 1, "SystemExit"),
            ("import os\nos._exit(0)\n", 1, "no tests found in two"),
            ("import unittest\nraise unittest.SkipTest('not here')\n", 0, "OK (skipped=1)"),
            (load_tests, 1, "chosen by load_tests"),
        )
        for text, returncode, shown in cases:
            with self.subTest(shown):
                self.write("two/test_two.py", text)
                result = self.run_script("two")
                self.assertEqual(result.returncode, returncode, result.stdout + result.stderr)
                self.assertIn(shown, result.stdout)

    def test_a_folder_without_tests_is_refused(self):
        result = self.run_script("one", "gone")
        self.assertEqual(result.returncode, 2)
        self.assertIn("No tests in gone", result.stderr)


if __name__ == "__main__":
    unittest.main()
