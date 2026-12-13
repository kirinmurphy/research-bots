"""Offline tests for bin/research. No model or network is called."""
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "tests"
TEMPLATE = REPO / "templates" / "workspace"
EXAMPLE = REPO / "examples" / "workspace"


def load_research():
    loader = importlib.machinery.SourceFileLoader("research", str(REPO / "bin" / "research"))
    spec = importlib.util.spec_from_loader("research", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


research = load_research()


def read(path):
    return Path(path).read_text(encoding="utf-8")


def write(path, text):
    Path(path).write_text(text, encoding="utf-8")


EXTRACTOR_ANSWER = """## Summary

The video argues durable workflow engines replace job queues.

## Claims

- **Claim:** A persistent workflow engine removes the need for a job queue.
  Quote: "You do not need a job queue, if your workflow engine persists every step."
  Kind: opinion
  Status: unverified
- **Claim:** Workflow engines guarantee exactly-once delivery.
  Quote: "exactly once delivery is guaranteed"
  Kind: fact
  Status: unverified

## Open questions

- What happens to in-flight steps during a deploy?

## Candidate topics

- Durable workflow engines — When does a workflow engine replace a job queue?
- Retry semantics - How do automatic retries interact with side effects?
"""

# Folders the map names that Git does not track, because the tool creates them.
GENERATED_PATHS = {"sources/"}


class UnitTests(unittest.TestCase):
    def test_resolve_command_substitutes_model_and_output_file(self):
        config = {"runners": {"x": {"command": ["x", "--model", "{model}", "-o", "{output_file}"],
                                    "models": {"default": "small", "prioritizer": "big"}}}}
        self.assertEqual(research.resolve_command(config, "x", "extractor", "/f")[0],
                         ["x", "--model", "small", "-o", "/f"])
        self.assertEqual(research.resolve_command(config, "x", "prioritizer", "/f")[0],
                         ["x", "--model", "big", "-o", "/f"])

    def test_resolve_command_drops_model_flag_when_model_empty(self):
        config = {"runners": {"x": {"command": ["x", "--model", "{model}", "-"], "models": {"default": ""}}}}
        argv, model = research.resolve_command(config, "x", "extractor", "/f")
        self.assertEqual(argv, ["x", "-"])
        self.assertEqual(model, "default")

    def test_resolve_command_rejects_unknown_runner(self):
        with self.assertRaises(research.ResearchError):
            research.resolve_command({"runners": {}}, "nope", "extractor", "/f")

    def test_place_add_dirs_follows_the_template_marker(self):
        self.assertEqual(research.place_add_dirs(["claude", "-p"], "--add-dir", ["/a"]),
                         ["claude", "--add-dir", "/a", "-p"])
        self.assertEqual(research.place_add_dirs(["py", "wrap.py", "{add_dirs}", "-q"], "--dir", ["/a", "/b"]),
                         ["py", "wrap.py", "--dir", "/a", "--dir", "/b", "-q"])
        self.assertEqual(research.place_add_dirs(["py", "wrap.py", "{add_dirs}"], None, ()), ["py", "wrap.py"])

    def test_video_id_accepts_common_url_shapes(self):
        for url in ["https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10",
                    "https://youtu.be/dQw4w9WgXcQ",
                    "https://www.youtube.com/shorts/dQw4w9WgXcQ",
                    "https://www.youtube.com/live/dQw4w9WgXcQ",
                    "dQw4w9WgXcQ"]:
            self.assertEqual(research.video_id(url), "dQw4w9WgXcQ")
        with self.assertRaises(research.ResearchError):
            research.video_id("https://example.com/video")

    def test_check_quotes_ignores_punctuation_and_catches_fabrication(self):
        transcript = "so you do not need a job queue if your workflow engine persists every step"
        results = research.check_quotes(EXTRACTOR_ANSWER, transcript)
        self.assertEqual([ok for _, ok in results], [True, False])

    def test_check_quotes_matches_whole_words_and_keeps_non_ascii(self):
        transcript = "we concatenate strings\nand say 日本語 is fine"
        results = dict(research.check_quotes(
            'Quote: "cat"\nQuote: "日本語 is"\nQuote: "中文"\nQuote: "..."\nQuote: "strings and say"', transcript))
        self.assertEqual(results, {"cat": False, "日本語 is": True, "中文": False, "...": False,
                                   "strings and say": True})

    def test_unchecked_claims_reports_claims_without_a_quote(self):
        answer = EXTRACTOR_ANSWER.replace('  Quote: "exactly once delivery is guaranteed"\n',
                                          "  Quote: exactly once\n")
        self.assertEqual(research.unchecked_claims(answer), ["Workflow engines guarantee exactly-once delivery."])
        self.assertEqual(research.unchecked_claims(EXTRACTOR_ANSWER), [])
        self.assertEqual(research.unchecked_claims("## Claims\n\nNone.\n"), [])
        numbered = '## Claims\n\n1. **Claim:** A claim.\n   Quote: words\n2) **Claim:** B.\n   Quote: "b"\n'
        self.assertEqual(research.unchecked_claims(numbered), ["A claim."])

    def test_parse_candidate_topics_accepts_dash_variants(self):
        self.assertEqual(research.parse_candidate_topics(EXTRACTOR_ANSWER), [
            ("Durable workflow engines", "When does a workflow engine replace a job queue?"),
            ("Retry semantics", "How do automatic retries interact with side effects?"),
        ])

    def test_add_to_inbox_appends_once_and_keeps_done(self):
        topics = "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n\n- Old topic — done\n"
        once = research.add_to_inbox(topics, ["- A — q", "- A — q"])
        self.assertEqual(once.count("- A — q"), 1)
        twice = research.add_to_inbox(once, ["- A — q", "- B — q"])
        self.assertEqual(twice.count("- A — q"), 1)
        self.assertLess(twice.index("- B"), twice.index("## Done"))
        self.assertIn("- Old topic — done", twice)

    def test_listed_names_includes_also_aliases(self):
        proposal = "## Ranked\n\n1. **Caching metrics** — q\n   Also: Cache hit rates, Caching\n\n## Inbox\n"
        self.assertEqual(research.listed_names(proposal), {"caching metrics", "cache hit rates", "caching"})
        self.assertNotIn("caching", research.listed_names("## Ranked\n\n1. **Caching metrics** — q\n"))

    def test_one_sentence_per_line_keeps_quotes_checkable(self):
        text = "First point here. Second one? Yes! [music] Third. version 1.5 stays"
        split = research.one_sentence_per_line(text)
        self.assertEqual(split.splitlines(), ["First point here.", "Second one?", "Yes!", "[music] Third. version 1.5 stays"])
        self.assertTrue(research.check_quotes('Quote: "here. Second one"', split)[0][1])

    def assert_map_points_only_to_files_that_exist(self, map_path, roots, generated=GENERATED_PATHS):
        text = read(map_path)
        self.assertLessEqual(len(text.splitlines()), 40, f"keep the {map_path.name} map short")
        for path in re.findall(r"`([A-Za-z][\w./-]*)`", text):
            if "<" in path or not re.search(r"[./]", path) or path in generated:
                continue
            self.assertTrue(roots.resolve(path)[0].exists(), f"{map_path} points to a missing file: {path}")

    def test_map_points_only_to_files_that_exist(self):
        self.assert_map_points_only_to_files_that_exist(REPO / "AGENTS.md", research.Roots(REPO, REPO))

    def test_template_map_points_only_to_files_a_new_workspace_resolves(self):
        # Procedure paths resolve to the engine in a new workspace, as `research where` shows.
        with tempfile.TemporaryDirectory() as work:
            with redirect_stdout(io.StringIO()):
                research.init_workspace(work, TEMPLATE)
            self.assert_map_points_only_to_files_that_exist(
                Path(work) / "AGENTS.md", research.Roots(REPO, Path(work)), GENERATED_PATHS | {"findings/"})

    def test_example_workspace_matches_the_template_and_its_quotes_check_out(self):
        for name in ("AGENTS.md", "CLAUDE.md", "research.json"):
            self.assertEqual(read(EXAMPLE / name), read(TEMPLATE / name), f"examples/workspace/{name} drifted")
        findings = read(EXAMPLE / "findings/videos/EXAMPLEvid1.md")
        found, total, _ = research.quote_report(findings, read(EXAMPLE / "sources/transcript_EXAMPLEvid1.txt"))
        self.assertEqual((found, total), (3, 3))
        self.assertIn(f"{found} of {total} quotes found", findings)

    def test_strip_outer_fence(self):
        self.assertEqual(research.strip_outer_fence("```markdown\n# Topics\n```"), "# Topics")
        self.assertEqual(research.strip_outer_fence("# Topics\n\n```x\ny\n```"), "# Topics\n\n```x\ny\n```")

    def test_write_atomic_leaves_old_file_when_write_fails(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "f.md"
            write(path, "old")
            with self.assertRaises(TypeError):  # the write itself fails, after the temp file exists
                research.write_atomic(path, object())
            self.assertEqual(read(path), "old")
            self.assertEqual(sorted(p.name for p in Path(work).iterdir()), ["f.md"])


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copy(TEMPLATE / "TOPICS.md", self.tmp / "TOPICS.md")
        self.roots = research.Roots(REPO, self.tmp)
        self.answer = self.tmp / "answer.md"
        self.prompt_log = self.tmp / "prompt.txt"
        os.environ["FAKE_AGENT_OUTPUT"] = str(self.answer)
        os.environ["FAKE_AGENT_PROMPT_LOG"] = str(self.prompt_log)
        self.config = {"runners": {"fake": {
            "command": [sys.executable, str(TESTS / "fake_agent.py")], "models": {"default": "m1"}}}}
        research.TRANSCRIPT_CLI = str(TESTS / "fake_transcript_cli.py")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cmd(self, func, **kwargs):
        args = types.SimpleNamespace(runner="fake", **kwargs)
        out = io.StringIO()
        with redirect_stdout(out):
            func(args, self.roots, self.config)
        return out.getvalue()

    def test_ingest_writes_findings_checks_quotes_and_fills_inbox(self):
        write(self.answer, EXTRACTOR_ANSWER)
        url = "https://www.youtube.com/watch?v=abcdefghijk"
        self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)

        findings = read(self.tmp / "findings/videos/abcdefghijk.md")
        self.assertIn("Extracted: ", findings)
        self.assertIn("via fake (m1)", findings)
        self.assertIn("1 of 2 quotes found", findings)
        self.assertIn('not found: "exactly once delivery is guaranteed"', findings)
        self.assertNotIn("no checkable quote", findings)
        self.assertIn("\nInbox: added\n", findings)

        prompt = read(self.prompt_log)
        self.assertIn("# Shared research rules", prompt)
        self.assertIn("# Extractor", prompt)
        self.assertIn("persists every step the retries", prompt)

        topics = read(self.tmp / "TOPICS.md")
        self.assertIn("- Durable workflow engines — When does", topics)
        self.assertIn("([abcdefghijk](findings/videos/abcdefghijk.md))", topics)

        out = self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)
        self.assertIn("skip abcdefghijk", out)
        self.assertEqual(read(self.tmp / "TOPICS.md"), topics)

    def test_ingest_downloads_by_bare_id_and_reports_unquoted_claims(self):
        write(self.answer, EXTRACTOR_ANSWER.replace('"exactly once delivery is guaranteed"', "exactly once"))
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertTrue((self.tmp / "sources/transcript_abcdefghijk.txt").exists())
        self.assertEqual([p.name for p in (self.tmp / "sources").iterdir()], ["transcript_abcdefghijk.txt"])
        findings = read(self.tmp / "findings/videos/abcdefghijk.md")
        self.assertIn("1 of 1 quotes found", findings)
        self.assertIn("1 claims have no checkable quote", findings)

    def test_failed_download_leaves_no_cached_transcript(self):
        os.environ["FAKE_TRANSCRIPT_FAIL_PARTWAY"] = "1"  # writes part of the file, then exits 1
        try:
            with self.assertRaises(research.ResearchError) as caught:
                research.fetch_transcript(self.tmp, "abcdefghijk")
        finally:
            del os.environ["FAKE_TRANSCRIPT_FAIL_PARTWAY"]
        self.assertIn("connection reset", str(caught.exception))
        self.assertEqual(list((self.tmp / "sources").iterdir()), [])
        vid, _, text = research.fetch_transcript(self.tmp, "abcdefghijk")
        self.assertIn("persists every step", text)

    def test_ingest_checks_the_inbox_before_calling_the_agent(self):
        write(self.tmp / "TOPICS.md", "# Topics\n\n## Ranked\n")
        with self.assertRaises(research.ResearchError):
            self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertFalse(self.prompt_log.exists())
        self.assertFalse((self.tmp / "findings/videos/abcdefghijk.md").exists())

    def test_ingest_retry_finishes_a_missing_inbox_update_without_the_agent(self):
        (self.tmp / "findings/videos").mkdir(parents=True)
        write(self.tmp / "findings/videos/abcdefghijk.md", "# Video abcdefghijk\n\n" + EXTRACTOR_ANSWER)
        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("added 2 pending topics", out)
        self.assertFalse(self.prompt_log.exists())
        self.assertIn("- Retry semantics — How do", read(self.tmp / "TOPICS.md"))

    def test_retry_after_a_failed_inbox_update_on_refresh_adds_the_new_topics(self):
        write(self.answer, EXTRACTOR_ANSWER)
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        write(self.answer, EXTRACTOR_ANSWER.replace("Retry semantics", "Idempotency keys"))
        real_update = research.update_inbox

        def failing_update(root, lines):
            raise OSError("disk full")

        research.update_inbox = failing_update
        try:
            with self.assertRaises(OSError):
                self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=True)
        finally:
            research.update_inbox = real_update
        self.assertIn("\nInbox: pending\n", read(self.tmp / "findings/videos/abcdefghijk.md"))
        self.prompt_log.unlink()

        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("added 2 pending topics", out)
        self.assertFalse(self.prompt_log.exists())
        self.assertIn("- Idempotency keys — How do", read(self.tmp / "TOPICS.md"))
        self.assertIn("\nInbox: added\n", read(self.tmp / "findings/videos/abcdefghijk.md"))
        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("use --refresh to redo", out)

    def test_concurrent_inbox_update_waits_for_the_lock_and_keeps_both_topics(self):
        # Runs the platform's own lock: flock on Unix, msvcrt on Windows.
        child = (
            "import importlib.machinery, importlib.util, sys\n"
            "loader = importlib.machinery.SourceFileLoader('research', sys.argv[1])\n"
            "spec = importlib.util.spec_from_loader('research', loader)\n"
            "research = importlib.util.module_from_spec(spec); loader.exec_module(research)\n"
            "from pathlib import Path\n"
            "print('ready', flush=True)\n"
            "research.update_inbox(Path(sys.argv[2]), ['- Child topic — q'])\n"
        )
        with research.topics_lock(self.tmp):
            proc = subprocess.Popen([sys.executable, "-c", child, str(REPO / "bin" / "research"), str(self.tmp)],
                                    stdout=subprocess.PIPE, text=True)
            # Wait until the child is about to update, so a slow start cannot
            # make an unlocked update look like one that waited.
            self.assertEqual(proc.stdout.readline().strip(), "ready")
            time.sleep(0.5)
            self.assertIsNone(proc.poll(), "the second run must wait while the lock is held")
            topics = self.tmp / "TOPICS.md"
            write(topics, research.add_to_inbox(read(topics), ["- Parent topic — q"]))
        self.assertEqual(proc.wait(timeout=10), 0)
        proc.stdout.close()
        final = read(self.tmp / "TOPICS.md")
        self.assertIn("- Parent topic — q", final)
        self.assertIn("- Child topic — q", final)

    def test_rank_writes_proposal_and_warns_on_dropped_topics_and_bad_links(self):
        (self.tmp / "findings/videos").mkdir(parents=True)
        write(self.tmp / "findings/videos/abcdefghijk.md", "# Video abcdefghijk\n")
        write(self.tmp / "TOPICS.md",
              "# Topics\n\n## Ranked\n\n## Inbox\n\n"
              "- Durable workflow engines — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n"
              "- Retry semantics — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n"
              "- Retry — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n\n## Done\n")
        write(self.answer,
              "```markdown\n# Topics\n\n## Ranked\n\n1. **Durable workflow engines** — q\n"
              "   Sources: [abcdefghijk](findings/videos/abcdefghijk.md), [zzz](findings/videos/zzz.md)\n"
              "2. **Retry semantics** — q\n\n"
              "## Inbox\n\n## Done\n```")
        out = self.run_cmd(research.cmd_rank)
        proposed = read(self.tmp / "TOPICS.proposed.md")
        self.assertTrue(proposed.startswith("<!-- research rank: based on TOPICS.md sha256 "))
        self.assertIn("warning: topic dropped: Retry\n", out)
        self.assertNotIn("topic dropped: Retry semantics", out)
        self.assertIn("warning: link to a missing file: findings/videos/zzz.md", out)
        self.assertIn("## findings/videos/abcdefghijk.md", read(self.prompt_log))

        self.run_cmd(research.cmd_accept)
        accepted = read(self.tmp / "TOPICS.md")
        self.assertTrue(accepted.startswith("# Topics"))
        self.assertEqual(accepted, proposed.split("\n", 1)[1])
        self.assertFalse((self.tmp / "TOPICS.proposed.md").exists())

    def test_accept_refuses_a_proposal_when_topics_changed(self):
        write(self.answer, "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.run_cmd(research.cmd_rank)
        research.update_inbox(self.tmp, ["- New topic — q"])
        with self.assertRaises(research.ResearchError) as caught:
            self.run_cmd(research.cmd_accept)
        self.assertIn("changed after this proposal", str(caught.exception))
        self.assertTrue((self.tmp / "TOPICS.proposed.md").exists())
        self.assertIn("- New topic — q", read(self.tmp / "TOPICS.md"))

    def test_rank_sends_goals_first(self):
        write(self.tmp / "GOALS.md", "# Goals\n\nShip the thing.\n")
        write(self.answer, "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.run_cmd(research.cmd_rank)
        prompt = read(self.prompt_log)
        self.assertLess(prompt.index("Ship the thing."), prompt.index("## TOPICS.md"))

    def test_ask_runs_in_repo_with_extra_dirs_after_a_wrapper_script_and_saves(self):
        other = self.tmp / "other-project"
        other.mkdir()
        fake = self.config["runners"]["fake"]
        fake["navigate"] = fake["command"] + ["{add_dirs}", "--model", "{model}"]
        fake["add_dir_flag"] = "--add-dir"
        write(self.answer, "# Applied\n\nDo less.\n")
        seen = {}
        real_execute = research.execute

        def spy(argv, prompt, cwd, output_file, label, runner):
            seen.update(argv=argv, cwd=cwd)
            return real_execute(argv, prompt, cwd, output_file, label, runner)

        research.execute = spy
        try:
            self.run_cmd(research.cmd_ask, question="What applies?", dir=[str(other)],
                         save="findings/applied/x.md")
        finally:
            research.execute = real_execute
        self.assertEqual(seen["cwd"], self.tmp)
        self.assertEqual(seen["argv"], [sys.executable, str(TESTS / "fake_agent.py"),
                                        "--add-dir", str(REPO / "agents"),
                                        "--add-dir", str(other.resolve()), "--model", "m1"])
        prompt = read(self.prompt_log)
        self.assertTrue(prompt.startswith("Procedure files for this workspace: "))
        self.assertIn(f"agents/apply/AGENTS.md is {REPO / 'agents/apply/AGENTS.md'}", prompt.splitlines()[0])
        self.assertIn("You may also read these folders", prompt)
        saved = read(self.tmp / "findings/applied/x.md")
        self.assertIn("via fake (m1): What applies?", saved)
        self.assertIn("Do less.", saved)

    def test_navigate_names_overrides_and_skips_the_engine_folder_when_nothing_comes_from_it(self):
        fake = self.config["runners"]["fake"]
        fake["navigate"] = fake["command"] + ["{add_dirs}"]
        fake["add_dir_flag"] = "--add-dir"
        write(self.answer, "ok")
        override = self.tmp / "agents/apply/AGENTS.md"
        override.parent.mkdir(parents=True)
        write(override, "# My apply\n")
        research.run_navigate(self.roots, self.config, "fake", "q")
        self.assertIn(f"agents/apply/AGENTS.md is {override}", read(self.prompt_log).splitlines()[0])

        seen = {}
        real_execute = research.execute

        def spy(argv, *rest):
            seen["argv"] = argv
            return "ok"

        research.execute = spy
        try:
            research.run_navigate(research.Roots(REPO, REPO), self.config, "fake", "q")
        finally:
            research.execute = real_execute
        self.assertNotIn("--add-dir", seen["argv"])

    def test_procedure_override_reaches_the_prompt_instead_of_the_default(self):
        write(self.answer, EXTRACTOR_ANSWER)
        override = self.tmp / "agents/extractor/AGENTS.md"
        override.parent.mkdir(parents=True)
        write(override, "# My own extractor\n")
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        prompt = read(self.prompt_log)
        self.assertIn("# My own extractor", prompt)
        self.assertNotIn("# Extractor", prompt)
        self.assertIn("# Shared research rules", prompt)  # RULES.md still comes from the engine

    def test_where_marks_each_file_as_override_or_default(self):
        override = self.tmp / "agents/RULES.md"
        override.parent.mkdir(parents=True)
        write(override, "# Rules\n")
        out = io.StringIO()
        with redirect_stdout(out):
            research.cmd_where(self.roots)
        lines = {line.split()[0]: line.split()[1:] for line in out.getvalue().splitlines()}
        self.assertEqual(lines["agents/RULES.md"], ["override", str(override)])
        self.assertEqual(lines["runners.json"], ["default", str(REPO / "runners.json")])
        self.assertEqual(lines["agents/extractor/AGENTS.md"][0], "default")
        self.assertEqual(lines["workspace:"], [str(self.tmp)])

    def test_init_creates_a_workspace_once_and_ingest_works_in_it(self):
        target = self.tmp / "new" / "ws"
        out = io.StringIO()
        with redirect_stdout(out):
            research.init_workspace(target, TEMPLATE)
        created = sorted(str(p.relative_to(target)) for p in target.rglob("*") if p.is_file())
        self.assertEqual(created, [".gitignore", "AGENTS.md", "CLAUDE.md", "GOALS.md", "TOPICS.md", "research.json"])
        self.assertIn("research ingest <video url>", out.getvalue())

        write(target / "GOALS.md", "# Goals\n\nMine.\n")
        again = io.StringIO()
        with redirect_stdout(again):
            research.init_workspace(target, TEMPLATE)
        self.assertIn("already a workspace; nothing changed", again.getvalue())
        self.assertEqual(read(target / "GOALS.md"), "# Goals\n\nMine.\n")

        write(self.answer, EXTRACTOR_ANSWER)
        self.roots = research.Roots(REPO, target)
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("- Durable workflow engines", read(target / "TOPICS.md"))

    def test_init_keeps_existing_files_and_writes_the_marker_last(self):
        target = self.tmp / "half"
        target.mkdir()
        write(target / "GOALS.md", "# Mine\n")
        out = io.StringIO()
        with redirect_stdout(out):
            research.init_workspace(target, TEMPLATE)
        self.assertEqual(read(target / "GOALS.md"), "# Mine\n")
        self.assertIn("kept   GOALS.md", out.getvalue())
        self.assertTrue(out.getvalue().split("\n\n")[0].splitlines()[-1].endswith("research.json"))

    def test_ask_requires_a_navigate_command(self):
        with self.assertRaises(research.ResearchError) as caught:
            research.run_navigate(self.roots, self.config, "fake", "q")
        self.assertIn("no 'navigate' command", str(caught.exception))

    def test_failing_runner_reports_its_error(self):
        self.config["runners"]["fake"]["command"] = [sys.executable, "-c", "import sys; sys.exit('boom')"]
        with self.assertRaises(research.ResearchError) as caught:
            research.run_agent(self.roots, self.config, "fake", "extractor", "x")
        self.assertIn("boom", str(caught.exception))

    def test_runner_timeout_is_a_research_error(self):
        self.config["runners"]["fake"]["command"] = [sys.executable, "-c", "import time; time.sleep(5)"]
        original = research.AGENT_TIMEOUT_SECONDS
        research.AGENT_TIMEOUT_SECONDS = 0.2
        try:
            with self.assertRaises(research.ResearchError) as caught:
                research.run_agent(self.roots, self.config, "fake", "extractor", "x")
        finally:
            research.AGENT_TIMEOUT_SECONDS = original
        self.assertIn("timed out", str(caught.exception))


class WorkspaceLookupTests(unittest.TestCase):
    """Run the real script, as a user would, to check which folder it uses."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.answer = self.tmp / "answer.md"
        write(self.answer, "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.outside = self.tmp / "outside"
        self.outside.mkdir()
        self.engine_proposal = (REPO / "TOPICS.proposed.md").exists()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        self.assertEqual((REPO / "TOPICS.proposed.md").exists(), self.engine_proposal,
                         "a workspace run wrote into the engine folder")

    def make_workspace(self, name):
        folder = self.tmp / name
        with redirect_stdout(io.StringIO()):
            research.init_workspace(folder, TEMPLATE)
        # A runner the engine's runners.json does not have, made the default.
        write(folder / "runners.json", json.dumps({"default_runner": "fake", "runners": {"fake": {
            "command": [sys.executable, str(TESTS / "fake_agent.py")], "models": {"default": "m1"}}}}))
        return folder

    def research(self, *args, cwd, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ("RESEARCH_WORKSPACE", "RESEARCH_ROOT", "RUNNER")}
        clean.update(FAKE_AGENT_OUTPUT=str(self.answer), **env)
        clean.pop("FAKE_AGENT_PROMPT_LOG", None)
        return subprocess.run([sys.executable, str(REPO / "bin" / "research"), *args],
                              cwd=cwd, env=clean, capture_output=True, text=True)

    def assert_ranked_in(self, workspace, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((workspace / "TOPICS.proposed.md").exists())

    def test_workspace_by_flag_uses_its_runners_json(self):
        ws = self.make_workspace("ws")
        self.assert_ranked_in(ws, self.research("--workspace", str(ws), "rank", cwd=self.outside))

    def test_workspace_by_environment(self):
        ws = self.make_workspace("ws")
        self.assert_ranked_in(ws, self.research("rank", cwd=self.outside, RESEARCH_WORKSPACE=str(ws)))

    def test_workspace_by_walking_up_from_a_subfolder(self):
        ws = self.make_workspace("ws")
        sub = ws / "findings" / "videos"
        sub.mkdir(parents=True)
        self.assert_ranked_in(ws, self.research("rank", cwd=sub))

    def test_flag_wins_over_environment(self):
        flagged, env = self.make_workspace("flagged"), self.make_workspace("env")
        self.assert_ranked_in(flagged, self.research("--workspace", str(flagged), "rank", cwd=self.outside,
                                                     RESEARCH_WORKSPACE=str(env)))
        self.assertFalse((env / "TOPICS.proposed.md").exists())

    def test_no_workspace_stops_with_the_init_hint_and_writes_nothing(self):
        result = self.research("rank", cwd=self.outside)
        self.assertEqual(result.returncode, 1)
        self.assertIn("error: no workspace found; run bin/research init <folder> or pass --workspace", result.stderr)
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_a_folder_without_research_json_is_refused(self):
        result = self.research("--workspace", str(self.outside), "rank", cwd=self.outside)
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not a workspace (no research.json)", result.stderr)
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_research_root_no_longer_chooses_the_folder(self):
        ignored, ws = self.make_workspace("ignored"), self.make_workspace("ws")
        self.assert_ranked_in(ws, self.research("rank", cwd=ws, RESEARCH_ROOT=str(ignored)))
        self.assertFalse((ignored / "TOPICS.proposed.md").exists())

    def test_init_and_where_through_the_script(self):
        target = self.tmp / "fresh"
        self.assertEqual(self.research("init", str(target), cwd=self.outside).returncode, 0)
        where = self.research("where", cwd=target)
        self.assertEqual(where.returncode, 0, where.stderr)
        self.assertIn(f"workspace: {target}", where.stdout)
        self.assertNotIn("override", where.stdout)


if __name__ == "__main__":
    unittest.main()
