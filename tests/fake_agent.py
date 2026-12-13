"""Stand-in agent CLI for tests: prints a canned answer and records the prompt.

It ignores its arguments, so tests can check how a command was formed."""
import os
import sys
from pathlib import Path

prompt = sys.stdin.buffer.read().decode("utf-8")
log = os.environ.get("FAKE_AGENT_PROMPT_LOG")
if log:
    Path(log).write_text(prompt, encoding="utf-8")
sys.stdout.buffer.write(Path(os.environ["FAKE_AGENT_OUTPUT"]).read_text(encoding="utf-8").encode("utf-8"))
