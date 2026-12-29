"""Print the Procedure line of a stored file: which version of the rules produced it.

Usage: python3 -I _tools/records/procedure_line.py <stage folder's name, such as 02-parsing>

Prints, for example, "- Procedure: research-bots@ffe2e63", and adds " (with uncommitted changes)"
when the stage's rules, or the ones every stage shares, differ from that commit. Reads only Git.
Exit codes: 0 printed; 2 it could not run, and the message says why.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main(argv):
    if len(argv) != 1 or not (ROOT / "stages" / argv[0]).is_dir():
        print("Usage: procedure_line.py <stage folder's name, such as 02-parsing>", file=sys.stderr)
        return 2
    try:
        commit = git("rev-parse", "--short", "HEAD")
        changed = git("status", "--short", "--", f"stages/{argv[0]}", "stages/_shared")
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Could not ask Git for the version: {getattr(error, 'stderr', None) or error}", file=sys.stderr)
        return 2
    print(f"- Procedure: research-bots@{commit}{' (with uncommitted changes)' if changed else ''}")
    return 0


def git(*args):
    return subprocess.run(  # noqa: S603 - the only outside value is a stage name, checked above
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S607 - git is found on PATH like any developer tool


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
