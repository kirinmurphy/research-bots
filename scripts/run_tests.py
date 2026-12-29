"""Run every test in the repository, each test class in its own process, a few at a time.

Usage: python3 scripts/run_tests.py [folder ...]   (from anywhere in the repository)

With folders, runs only those, such as `_tools/viewer`. A folder counts when it holds a
test_*.py file that Git tracks or that is new, so a new one needs no change here. Exit codes:
0 every test passed; 1 a test failed, and its output is shown; 2 nothing could be run.
"""
import json
import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
# Most of a test's time is waiting for the scripts it starts; more would crowd the computer for little gain.
MAX_PROCESSES = 4
LIST = "--list"  # How this script starts itself to look for one folder's tests.


def main(argv):
    if argv[:1] == [LIST]:
        print("\n" + json.dumps(find_runs(argv[1])))
        return 0
    folders = test_folders()
    wanted = [name.rstrip("/") for name in argv] or folders
    unknown = [name for name in wanted if name not in folders]
    if unknown or not wanted:
        print(f"No tests in {', '.join(unknown) or ROOT}. Folders with tests: {', '.join(folders)}", file=sys.stderr)
        return 2
    failed = False
    with ThreadPoolExecutor(max_workers=min(MAX_PROCESSES, os.cpu_count() or 1)) as pool:
        runs = []
        for folder, (found, output) in zip(wanted, pool.map(list_runs, wanted)):
            runs += [(folder, *run) for run in found]
            if not found:
                failed = True
                print(f"FAILED  no tests found in {folder}\n{output}")
        for (folder, name, _), result in zip(runs, pool.map(run_tests, runs)):
            if result.returncode == 0:
                print(f"passed  {folder} {name}: {summary(result.stderr)}")
            else:
                failed = True
                print(f"FAILED  {folder} {name}\n{result.stdout}{result.stderr}")
    return 1 if failed else 0


def test_folders():
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],  # noqa: S607 - git is found on PATH like any developer tool
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\0")
    names = [PurePosixPath(name) for name in listed if name and (ROOT / name).is_file()]
    return sorted({str(name.parent) for name in names if name.match("test_*.py")})


def list_runs(folder):
    """What find_runs says about folder, and what was printed. Its own process keeps two folders' same-named files apart."""
    result = subprocess.run(  # noqa: S603 - the folder comes from the repository's own files
        [sys.executable, str(Path(__file__).resolve()), LIST, folder], capture_output=True, text=True, check=False)
    # A test file may print, or end the process, as it is imported. The list is the last line of a process that finished.
    try:
        return json.loads(result.stdout.splitlines()[-1]) if result.returncode == 0 else [], result.stdout + result.stderr
    except (IndexError, ValueError):
        return [], result.stdout + result.stderr


def find_runs(folder):
    """Each run the folder's tests need: its name, and unittest's arguments for it."""
    runs = []
    for path in sorted((ROOT / folder).glob("test_*.py")):
        # A new loader each time, because a loader keeps its first folder as the top one.
        tests = list(flatten(unittest.TestLoader().discover(str(ROOT / folder), pattern=path.name)))
        plain = not hasattr(sys.modules.get(path.stem), "load_tests")
        if plain and all(type(test).__module__ == path.stem for test in tests):
            names = sorted({f"{path.stem}.{type(test).__qualname__}" for test in tests})
            runs += [(name, [name]) for name in names]
        else:
            # Naming its classes would lose what the file does as it loads: failing, skipping itself or choosing its tests.
            runs.append((path.name, ["discover", "-p", path.name]))
    return runs


def flatten(tests):
    for test in tests:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def run_tests(run):
    folder, _, arguments = run
    return subprocess.run(  # noqa: S603 - the names come from the repository's own tests
        [sys.executable, "-m", "unittest", *arguments], cwd=ROOT / folder, capture_output=True, text=True, check=False)


def summary(output):
    """unittest's count line and its result, such as "Ran 31 tests in 2.1s, OK (skipped=1)"."""
    return ", ".join(line for line in output.splitlines() if line.startswith(("Ran ", "OK")))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
