"""Run: python3 -m unittest discover -s stages/01-intake/viewer"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("build_viewer.py")
RECORD = "# A title\n\n- Kind: web page\n- Source: https://example.com\n- Taken in: 2026-12-15\n"


class BuildViewerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name).resolve() / "storage"

    def add(self, source, files):
        folder = self.storage / "01-intake" / "sources" / source
        folder.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (folder / name).write_bytes(content.encode() if isinstance(content, str) else content)

    def run_script(self, storage=None):
        command = [sys.executable, "-I", str(SCRIPT), str(storage or self.storage)]
        return subprocess.run(command, capture_output=True, text=True)

    def build(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.storage / "viewer.html").read_text(encoding="utf-8")
        return html, json.loads(re.search(r"^const SOURCES = (.*);$", html, re.M).group(1))

    def stored_files(self):
        return {p: p.read_bytes() for p in self.storage.rglob("*") if p.is_file()}

    def test_pairs_a_page_with_its_text_and_reads_the_record(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "# Hello", "page.html": "<h1>Hello</h1>"})
        _, [source] = self.build()
        self.assertEqual(source["title"], "A title")
        self.assertEqual(source["fields"]["Source"], "https://example.com")
        [version] = source["versions"]
        self.assertEqual(version["text"]["content"], "# Hello")
        self.assertIn("<h1>Hello</h1>", version["page"]["content"])

    def test_keeps_each_copy_of_a_source_taken_in_twice(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "old", "page.html": "old"})
        self.add("web-1", {"page-2026-12-16.md": "new", "page-2026-12-16.html": "new"})
        _, [source] = self.build()
        self.assertEqual({v["text"]["content"] for v in source["versions"]}, {"old", "new"})
        self.assertTrue(all(v["page"] for v in source["versions"]))

    def test_stored_text_cannot_break_out_of_the_script(self):
        attack = "</script><script>alert(1)</script>"
        self.add("paste-1", {"source.md": RECORD, "pasted.md": attack})
        html, [source] = self.build()
        self.assertNotIn("alert(1)</script>", html)
        self.assertEqual(source["versions"][0]["text"]["content"], attack)

    def test_stored_page_comes_after_the_policy_that_blocks_its_network_access(self):
        self.add("web-1", {"source.md": RECORD, "page.html": "<img src='https://example.com/x.png'>"})
        _, [source] = self.build()
        content = source["versions"][0]["page"]["content"]
        self.assertLess(content.index("default-src 'none'"), content.index("<img"))

    def test_lists_binary_files_and_sources_without_a_record(self):
        self.add("doc-1", {"spec.pdf": b"%PDF-\xff\xfe"})
        _, [source] = self.build()
        self.assertFalse(source["hasRecord"])
        self.assertIsNone(source["versions"][0]["text"]["content"])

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
