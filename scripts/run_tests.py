"""Run every test in the repository, each test class in its own process, a few at a time.

Usage: python3 scripts/run_tests.py [folder ...]   (from anywhere in the repository)

With folders, runs only those, such as `_tools/viewer`. A folder counts when it holds a
test_*.py file that Git tracks or that is new, so a new one needs no change here. Exit codes:
0 every test passed; 1 a test failed, and its output is shown; 2 nothing could be run.
"""
import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
# Most of a test's time is waiting for the scripts it starts; more would crowd the computer for little gain.
MAX_PROCESSES = 4


def main(argv):
    folders = test_folders()
    wanted = [name.rstrip("/") for name in argv] or folders
    unknown = [name for name in wanted if name not in folders]
    if unknown or not wanted:
        print(f"No tests in {', '.join(unknown) or ROOT}. Folders with tests: {', '.join(folders)}", file=sys.stderr)
        return 2
    classes = [(folder, name) for folder in wanted for name in test_classes(folder)]
    failed = False
    with ThreadPoolExecutor(max_workers=min(MAX_PROCESSES, os.cpu_count() or 1)) as pool:
        for (folder, name), result in zip(classes, pool.map(run_class, classes)):
            if result.returncode == 0:
                print(f"passed  {folder} {name}: {summary(result.stderr)}")
            else:
                failed = True
                print(f"FAILED  {folder} {name}\n{result.stdout}{result.stderr}")
    with_tests = {folder for folder, _ in classes}
    empty = [folder for folder in wanted if folder not in with_tests]
    if empty:
        print(f"FAILED  no tests found in {', '.join(empty)}")
    return 1 if failed or empty else 0


def test_folders():
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],  # noqa: S607 - git is found on PATH like any developer tool
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\0")
    names = [PurePosixPath(name) for name in listed if name and (ROOT / name).is_file()]
    return sorted({str(name.parent) for name in names if name.match("test_*.py")})


def test_classes(folder):
    """The test classes unittest finds in folder, as module.Class. A file that cannot be imported gives its own name."""
    names = set()
    # A new loader each time, because a loader keeps its first folder as the top one.
    waiting = [unittest.TestLoader().discover(str(ROOT / folder))]
    while waiting:
        item = waiting.pop()
        if isinstance(item, unittest.TestSuite):
            waiting.extend(item)
        elif type(item).__module__ == "unittest.loader":
            names.add(item.id().split(".")[-1])  # Running the file then fails and shows why.
        else:
            names.add(f"{type(item).__module__}.{type(item).__qualname__}")
    return sorted(names)


def run_class(folder_and_class):
    folder, name = folder_and_class
    return subprocess.run(  # noqa: S603 - the names come from the repository's own tests
        [sys.executable, "-m", "unittest", name], cwd=ROOT / folder, capture_output=True, text=True, check=False)


def summary(output):
    """unittest's count line and its result, such as "Ran 31 tests in 2.1s, OK (skipped=1)"."""
    return ", ".join(line for line in output.splitlines() if line.startswith(("Ran ", "OK")))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
