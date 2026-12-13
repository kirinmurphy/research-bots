#!/usr/bin/env python3
"""Stand-in for yt-transcript-cli: writes a fixed transcript for the requested video.

Accepts the same shapes the real CLI does: a bare video ID or a video URL."""
import os
import re
import sys
from pathlib import Path

args = sys.argv[1:]
out_dir = Path(args[args.index("-o") + 1])
target = args[-1]
match = (re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", target)
         or re.fullmatch(r"([A-Za-z0-9_-]{11})", target))
if not match:
    sys.exit(f"not a video: {target}")
path = out_dir / f"transcript_{match.group(1)}.txt"
if os.environ.get("FAKE_TRANSCRIPT_FAIL_PARTWAY"):
    path.write_text("so today we look at", encoding="utf-8")
    sys.exit("connection reset")
path.write_text(
    "so today we look at durable workflows and honestly you do not need a job queue "
    "if your workflow engine persists every step the retries come for free\n",
    encoding="utf-8",
)
print(path)
