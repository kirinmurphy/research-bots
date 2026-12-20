"""Run: python3 -m unittest discover -s stages/01-intake/viewer"""
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("build_viewer.py")
RECORD = "# A title\n\n- Kind: web page\n- Source: https://example.com\n- Taken in: 2026-12-15\n"
ROW = "| web-1 | web page | A title | 2026-12-15 |"


class BuildViewerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name).resolve() / "storage"

    def add(self, source, files, parent="sources"):
        folder = self.storage / "01-intake" / parent / source
        folder.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (folder / name).write_bytes(content.encode() if isinstance(content, str) else content)

    def run_script(self, storage=None):
        command = [sys.executable, "-I", str(SCRIPT), str(storage or self.storage)]
        return subprocess.run(command, capture_output=True, check=False, text=True)

    def build(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.storage / "viewer.html").read_text(encoding="utf-8")
        return html, json.loads(re.search(r"^const SOURCES = (.*);$", html, re.MULTILINE).group(1))

    def index(self, *rows):
        header = "# Sources\n\n| Id | Kind | Title | Taken in |\n| --- | --- | --- | --- |\n"
        (self.storage / "01-intake" / "INDEX.md").write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    def index_lines(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        return [line for line in result.stdout.splitlines() if line.startswith("INDEX.md: ")]

    def stored_files(self):
        return {p: p.read_bytes() for p in self.storage.rglob("*") if p.is_file()}

    def test_pairs_a_page_with_its_text_and_reads_the_record(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "# Hello", "page.html": "<h1>Hello</h1>"})
        _, [source] = self.build()
        self.assertEqual(source["title"], "A title")
        self.assertEqual(source["fields"]["Source"], "https://example.com")
        self.assertEqual(source["text"]["content"], "# Hello")
        self.assertIn("<h1>Hello</h1>", source["page"]["content"])

    def test_gives_each_copy_one_state(self):
        accepted = RECORD + "- Accepted: 2026-12-18, short but complete\n"
        self.add("a", {"source.md": RECORD, "page.md": "x", "check.md": "pass\n\n- File: page.md\n"})
        self.add("b", {"source.md": RECORD, "page.md": "x", "check.md": "pass\n\n- Note: 1 of 1 caption is missing\n"})
        self.add("c", {"source.md": accepted, "page.md": "x", "check.md": "fail: page.md has only 3 words\n"})
        self.add("d", {"source.md": RECORD, "page.md": "x"})
        self.add("e", {"source.md": RECORD, "page.md": "x", "check.md": "fail: page.md has only 3 words\n"}, "failed")
        _, sources = self.build()
        self.assertEqual({s["id"]: s["check"]["state"] for s in sources}, {
            "a": "passed", "b": "passed with notes", "c": "accepted", "d": "not checked", "e": "failed"})

    def test_shows_what_the_check_found_and_does_not_list_check_md_as_a_stored_text(self):
        attack = "</script><script>alert(1)</script>"
        self.add("web-1", {
            "source.md": RECORD, "page.html": "<p>x</p>",
            "check.md": "fail: one; two\n\n- File: page.md\n- Kept: 40% of words (4 of 10)\n"
                        f"- Note: 1 of 2 text blocks is missing\n\n## Missing\n\n- text: \"{attack}\"\n",
        }, "failed")
        html, [source] = self.build()
        self.assertEqual(source["check"], {
            "state": "failed", "reasons": ["one", "two"], "notes": ["1 of 2 text blocks is missing"],
            "other": ["Kept: 40% of words (4 of 10)"], "missing": [f'text: "{attack}"']})
        self.assertNotIn("alert(1)</script>", html)
        self.assertIsNone(source["text"])
        self.assertEqual([Path(f["path"]).name for f in source["files"]], ["page.html"])

    def test_shows_the_text_the_record_names_and_its_page(self):
        record = RECORD + "- File: page.md (backup: page.html)\n"
        self.add("web-1", {"source.md": record, "page.md": "right", "another.md": "wrong",
                           "page.html": "right page", "page 2.html": "wrong page"})
        _, [source] = self.build()
        self.assertEqual(source["text"]["content"], "right")
        self.assertIn("right page", source["page"]["content"])
        self.assertEqual(len(source["files"]), 4)

    def test_shows_the_text_the_record_names_when_its_accents_are_spelled_differently(self):
        for on_disk, recorded in (("NFD", "NFC"), ("NFC", "NFD")):
            with self.subTest(on_disk=on_disk):
                self.add(f"doc-{on_disk}", {
                    "source.md": RECORD + f"- File: {unicodedata.normalize(recorded, 'résumé.md')}\n",
                    unicodedata.normalize(on_disk, "résumé.md"): "right", "another.md": "wrong"})
                _, sources = self.build()
                source = next(s for s in sources if s["id"] == f"doc-{on_disk}")
                self.assertEqual(source["text"]["content"], "right")

    def test_links_copies_of_one_source_both_ways(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-1-2", {"source.md": RECORD + "- Earlier copy: web-1\n", "page.md": "x"}, "failed")
        self.add("web-1-3", {"source.md": RECORD + "- Earlier copy: web-1-2\n", "page.md": "x"})
        self.add("web-9", {"source.md": RECORD, "page.md": "x"})
        _, sources = self.build()
        self.assertEqual({s["id"]: s["copies"] for s in sources}, {
            "web-1": [{"label": "Later copy", "id": "web-1-2", "stored": True}],
            "web-1-2": [{"label": "Earlier copy", "id": "web-1", "stored": True},
                        {"label": "Later copy", "id": "web-1-3", "stored": True}],
            "web-1-3": [{"label": "Earlier copy", "id": "web-1-2", "stored": True}],
            "web-9": [],
        })

    def test_says_when_the_earlier_copy_is_no_longer_stored(self):
        self.add("web-1-2", {"source.md": RECORD + "- Earlier copy: web-1\n", "page.md": "x"})
        _, [source] = self.build()
        self.assertEqual(source["copies"], [{"label": "Earlier copy", "id": "web-1", "stored": False}])

    def test_reports_nothing_when_the_index_matches(self):
        self.add("web-1", {"source.md": RECORD.replace("A title", "Queues | workers"), "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"}, "failed")
        self.index(r"| web-1 | web page | Queues \| workers | 2026-12-15 |")
        self.assertEqual(self.index_lines(), [])

    def test_reports_each_difference_between_the_index_and_the_sources(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        self.index("| web-1 | document file | Another title | 2026-12-16 |", "| web-3 | web page | Gone | 2026-12-15 |")
        self.assertEqual(self.index_lines(), [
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
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b'web-1 has the title "A title"', result.stdout)

    def test_reports_a_source_with_two_rows(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW, ROW)
        self.assertEqual(self.index_lines(), ["INDEX.md: web-1 has 2 rows"])

    def test_reports_every_source_when_there_is_no_index(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.assertEqual(self.index_lines(), ["INDEX.md: web-1 has no row"])
        self.index(ROW)
        self.assertEqual(self.index_lines(), [])

    def test_stored_text_cannot_break_out_of_the_script(self):
        attack = "</script><script>alert(1)</script>"
        self.add("paste-1", {"source.md": RECORD, "pasted.md": attack})
        html, [source] = self.build()
        self.assertNotIn("alert(1)</script>", html)
        self.assertEqual(source["text"]["content"], attack)

    def test_stored_page_comes_after_the_policy_that_blocks_its_network_access(self):
        self.add("web-1", {"source.md": RECORD, "page.html": "<img src='https://example.com/x.png'>"})
        _, [source] = self.build()
        content = source["page"]["content"]
        self.assertLess(content.index("default-src 'none'"), content.index("<img"))

    def test_lists_binary_files_and_sources_without_a_record(self):
        self.add("doc-1", {"spec.pdf": b"%PDF-\xff\xfe"})
        _, [source] = self.build()
        self.assertFalse(source["hasRecord"])
        self.assertIsNone(source["text"]["content"])

    def make_unreadable(self, path):
        path = self.storage / "01-intake" / path
        mode = path.stat().st_mode
        path.chmod(0)
        self.addCleanup(path.chmod, mode)
        if os.access(path, os.R_OK):
            self.skipTest("this user can read every file")
        return path

    def test_builds_the_page_and_names_a_file_it_cannot_read(self):
        files = {"source.md": RECORD + "- File: page.md\n", "page.md": "text", "another.md": "wrong",
                 "page.html": "page", "check.md": "pass\n"}
        self.add("web-readable", files)
        for name in ("source.md", "page.md", "page.html", "check.md"):
            with self.subTest(name):
                self.add(f"web-{name}", files)
                path = self.make_unreadable(f"sources/web-{name}/{name}")
                self.assertIn(f"Could not read {path}: Permission denied\n", self.run_script().stdout)
                _, sources = self.build()
                by_id = {s["id"]: s for s in sources}
                self.assertEqual(by_id["web-readable"]["text"]["content"], "text")
                self.assertEqual(by_id["web-readable"]["unreadable"], [])
                source = by_id[f"web-{name}"]
                self.assertEqual(source["unreadable"], [{"path": str(path), "reason": "Permission denied"}])
                self.assertTrue(source["hasRecord"])
                if name == "page.md":
                    self.assertIsNone(source["text"])
                if name == "page.html":
                    self.assertIsNone(source["page"])
                if name == "check.md":
                    self.assertEqual(source["check"]["state"], "unknown")

    def test_builds_the_page_and_names_a_folder_it_cannot_read(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        folder = self.make_unreadable("sources/web-1")
        self.assertIn(f"Could not read {folder}: Permission denied\n", self.run_script().stdout)
        _, sources = self.build()
        self.assertEqual({s["id"] for s in sources}, {"web-1", "web-2"})

    def test_does_not_compare_the_index_with_a_record_it_cannot_read(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW)
        self.make_unreadable("sources/web-1/source.md")
        self.assertEqual(self.index_lines(), [])

    def test_builds_the_page_without_comparing_an_index_it_cannot_read(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW)
        path = self.make_unreadable("INDEX.md")
        self.assertEqual(self.index_lines(), [])
        self.assertIn(f"Could not read {path}: Permission denied\n", self.run_script().stdout)
        html, [source] = self.build()
        self.assertEqual(source["id"], "web-1")
        problems = json.loads(re.search(r"^const PROBLEMS = (.*);$", html, re.MULTILINE).group(1))
        self.assertEqual(problems, [{"path": str(path), "reason": "Permission denied"}])

    def test_keeps_the_earlier_page_when_writing_fails(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.build()
        before = self.stored_files()
        # A file size limit stands in for a full disk.
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.storage)], capture_output=True,
                                check=False, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (100, 100)))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.stored_files(), before)

    def build_with_umask(self, umask):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.storage)], capture_output=True,
                                check=False, text=True, preexec_fn=lambda: os.umask(umask))
        self.assertEqual(result.returncode, 0, result.stderr)
        return (self.storage / "viewer.html").stat().st_mode & 0o777

    def test_keeps_the_earlier_page_private(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.build()
        (self.storage / "viewer.html").chmod(0o600)
        self.assertEqual(self.build_with_umask(0o022), 0o600)

    def test_gives_a_new_page_the_usual_permissions(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.assertEqual(self.build_with_umask(0o027), 0o640)

    def test_leaves_another_build_its_own_staging_file(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.storage.joinpath(".viewer.html.partial").write_text("another build")
        self.build()
        self.assertEqual(self.storage.joinpath(".viewer.html.partial").read_text(), "another build")

    def test_changes_nothing_but_the_viewer(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        before = self.stored_files()
        self.build()
        first = self.stored_files()
        self.build()
        self.assertEqual(first, self.stored_files())
        self.assertEqual(first.keys() - before.keys(), {self.storage / "viewer.html"})
        self.assertEqual(before, {path: first[path] for path in before})

    def test_refuses_a_storage_folder_inside_the_repository(self):
        repo = self.storage.parent / "repo"
        (repo / "stages" / "01-intake").mkdir(parents=True)
        (repo / "stages" / "01-intake" / "AGENTS.md").write_text("procedure")
        (repo / "content" / "01-intake").mkdir(parents=True)
        result = self.run_script(repo / "content")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inside a copy of the research-bots repository", result.stderr)
        self.assertFalse((repo / "content" / "viewer.html").exists())

    def test_refuses_a_folder_without_intake_content(self):
        self.storage.mkdir()
        result = self.run_script()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.storage / "viewer.html").exists())


if __name__ == "__main__":
    unittest.main()
