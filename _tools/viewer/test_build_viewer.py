"""Run: python3 -m unittest discover -s _tools/viewer"""
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

NODE = shutil.which("node")
SCRIPT = Path(__file__).with_name("build_viewer.py")
RECORD = "# A title\n\n- Kind: web page\n- Source: https://example.com\n- Taken in: 2026-12-15\n"
ROW = "| web-1 | web page | A title | 2026-12-15 |"


class BuildViewerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name).resolve() / "storage"
        self.intake = self.storage / "01-intake"

    def add(self, source, files, parent="sources"):
        folder = self.storage / "01-intake" / parent / source
        folder.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (folder / name).write_bytes(content.encode() if isinstance(content, str) else content)

    def run_script(self, storage=None):
        command = [sys.executable, "-I", str(SCRIPT), str(storage or self.storage)]
        return subprocess.run(command, capture_output=True, check=False, text=True)

    def build_stored(self):
        """The page and all the data in it."""
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.storage / "viewer.html").read_text(encoding="utf-8")
        return html, json.loads(re.search(r"^const STORED = (.*);$", html, re.MULTILINE).group(1))

    def build(self):
        """The page and its copies."""
        html, stored = self.build_stored()
        return html, stored["copies"]

    def add_subject(self, name, *files):
        for file in ("subject.md", *files):
            path = self.storage / name / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x")
        return self.storage / name

    def assert_refused(self, message, storage=None):
        """The script stops with message and changes no file."""
        before = self.stored_files()
        result = self.run_script(storage)
        self.assertEqual(result.returncode, 1)
        self.assertIn(message, result.stderr)
        self.assertEqual(self.stored_files(), before)

    def index(self, *rows):
        header = "# Sources\n\n| Id | Kind | Title | Taken in |\n| --- | --- | --- | --- |\n"
        (self.intake / "INDEX.md").write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    def output_lines(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.splitlines()

    def stored_files(self):
        return {p: p.read_bytes() for p in self.storage.rglob("*") if p.is_file()}

    @unittest.skipUnless(NODE, "needs Node to run the page's script")
    def test_each_mark_starts_where_its_own_text_does_when_quotes_overlap(self):
        template = SCRIPT.with_name("template.html").read_text(encoding="utf-8")
        marked_text = re.search(r"^function markedText.*?^}", template, re.MULTILINE | re.DOTALL).group()
        script = """
const el = (tag, props) => ({tag, dataset: {}, kids: [], ...props, append(kid) { this.kids.push(kid); this.lastChild = kid; }});
""" + marked_text + """
const box = markedText("Batch them. Retry failures. End.", [{at: [0, 11]}, {at: [0, 27]}, {at: [28, 32]}]);
console.log(JSON.stringify(box.kids.filter(kid => kid.tag === "mark").map(mark => [mark.dataset.start, mark.textContent])));
"""
        result = subprocess.run([NODE, "-e", script], capture_output=True, check=True, text=True)
        self.assertEqual(json.loads(result.stdout), [[0, "Batch them."], [11, " Retry failures."], [28, "End."]])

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

    def test_leaves_comparing_the_index_to_intakes_check(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index("| web-1 | document file | Another title | 2026-12-16 |", "| web-3 | web page | Gone | 2026-12-15 |")
        self.assertEqual(self.output_lines(), [
            "1 source(s) and 0 copy(ies) in failed/", f"Built {self.storage / 'viewer.html'}"])

    def test_builds_in_a_storage_folder_whose_name_the_terminal_cannot_show(self):
        self.storage = self.storage.with_name("日本")
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        # Without -I, which makes Python ignore PYTHONIOENCODING.
        command = [sys.executable, str(SCRIPT), str(self.storage)]
        result = subprocess.run(command, capture_output=True, check=False,
                                env={**os.environ, "PYTHONIOENCODING": "ascii"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"\\u65e5\\u672c", result.stdout)
        self.assertTrue((self.storage / "viewer.html").is_file())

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

    def make_unreadable(self, path, left=0):
        """Take away every permission on path but those in left."""
        mode = path.stat().st_mode
        path.chmod(left)
        self.addCleanup(path.chmod, mode)
        if os.access(path, os.X_OK if path.is_dir() else os.R_OK):
            self.skipTest("this user can read every file")
        return path

    def test_builds_the_page_and_names_a_file_it_cannot_read(self):
        files = {"source.md": RECORD + "- File: page.md\n", "page.md": "text", "another.md": "wrong",
                 "page.html": "page", "check.md": "pass\n"}
        self.add("web-readable", files)
        for name in ("source.md", "page.md", "page.html", "check.md"):
            with self.subTest(name):
                self.add(f"web-{name}", files)
                path = self.make_unreadable(self.intake / "sources" / f"web-{name}" / name)
                self.assertIn(f"Could not read {path}: Permission denied\n", self.run_script().stdout)
                _, stored = self.build_stored()
                self.assertEqual(stored["problems"], [])
                by_id = {s["id"]: s for s in stored["copies"]}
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
        folder = self.make_unreadable(self.intake / "sources" / "web-1")
        self.assertIn(f"Could not read {folder}: Permission denied\n", self.run_script().stdout)
        _, sources = self.build()
        self.assertEqual({s["id"] for s in sources}, {"web-1", "web-2"})

    def test_names_a_copy_it_cannot_look_at_when_sources_can_be_listed_but_not_entered(self):
        # Without this, newer Pythons leave such a copy off the page without a word.
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        sources = self.make_unreadable(self.intake / "sources", left=0o444)
        copies = [sources / "web-1", sources / "web-2"]
        self.assertEqual(self.output_lines(), [
            "sources not read and 0 copy(ies) in failed/", f"Built {self.storage / 'viewer.html'}",
            *(f"Could not read {copy}: Permission denied" for copy in copies)])
        _, stored = self.build_stored()
        self.assertEqual((stored["filed"], stored["failed"], stored["copies"]), (None, 0, []))
        self.assertEqual(stored["problems"], [{"path": str(copy), "reason": "Permission denied"} for copy in copies])

    def test_names_an_index_it_cannot_read_on_the_page_and_in_the_output(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.index(ROW)
        path = self.make_unreadable(self.intake / "INDEX.md")
        self.assertEqual(self.output_lines(), [
            "1 source(s) and 0 copy(ies) in failed/",
            f"Built {self.storage / 'viewer.html'}",
            f"Could not read {path}: Permission denied",
        ])
        _, stored = self.build_stored()
        self.assertEqual([copy["id"] for copy in stored["copies"]], ["web-1"])
        self.assertEqual(stored["problems"], [{"path": str(path), "reason": "Permission denied"}])

    def test_lists_every_copy_once_whatever_subjects_there_are(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"}, "failed")
        subjects = []
        for subject in (None, "programming", "cooking"):
            with self.subTest(added_subject=subject):
                if subject:
                    self.add_subject(subject)
                    subjects.append(subject)
                self.assertEqual(self.output_lines(), [
                    "1 source(s) and 1 copy(ies) in failed/", *(f"{name}: nothing yet" for name in sorted(subjects)),
                    f"Built {self.storage / 'viewer.html'}"])
                _, stored = self.build_stored()
                self.assertEqual([copy["id"] for copy in stored["copies"]], ["web-1", "web-2"])
                self.assertEqual((stored["filed"], stored["failed"], stored["problems"]), (1, 1, []))
        self.assertEqual(list(self.storage.rglob("viewer.html")), [self.storage / "viewer.html"])

    def test_builds_an_empty_page_when_intake_holds_nothing(self):
        self.intake.mkdir(parents=True)
        _, stored = self.build_stored()
        nothing = {"subjects": [], "items": {}, "sources": {}, "problems": [], "broken": []}
        self.assertEqual(stored, {"filed": 0, "failed": 0, "copies": [], "problems": [], "later": nothing})

    def test_names_an_intake_folder_it_cannot_read_once_and_builds_the_rest(self):
        cases = {
            "": (None, None, [], "sources not read and failed/ not read"),
            "sources": (None, 1, ["web-2"], "sources not read and 1 copy(ies) in failed/"),
            "failed": (1, None, ["web-1"], "1 source(s) and failed/ not read"),
        }
        for number, (folder, (filed, failed, ids, line)) in enumerate(cases.items()):
            with self.subTest(folder or "01-intake"):
                self.storage = self.storage.with_name(f"storage-{number}")
                self.add("web-1", {"source.md": RECORD, "page.md": "x"})
                self.add("web-2", {"source.md": RECORD, "page.md": "x"}, "failed")
                path = self.make_unreadable(self.storage / "01-intake" / folder)
                self.assertEqual(self.output_lines(), [
                    line, f"Built {self.storage / 'viewer.html'}", f"Could not read {path}: Permission denied"])
                _, stored = self.build_stored()
                self.assertEqual((stored["filed"], stored["failed"]), (filed, failed))
                self.assertEqual([copy["id"] for copy in stored["copies"]], ids)
                self.assertEqual(stored["problems"], [{"path": str(path), "reason": "Permission denied"}])

    def test_names_a_subject_folder_it_cannot_read_and_builds_the_rest(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add_subject("cooking")
        for left in (0, 0o444):
            with self.subTest(oct(left)):
                path = self.make_unreadable(self.add_subject(f"programming-{left}"), left)
                self.assertIn(f"Could not read {path}: Permission denied", self.output_lines())
                _, stored = self.build_stored()
                self.assertEqual([subject["name"] for subject in stored["later"]["subjects"]], ["cooking"])
                self.assertIn({"path": str(path), "reason": "Permission denied"}, stored["later"]["problems"])

    def test_says_which_copies_are_ready_to_use(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        self.add("web-2", {"source.md": RECORD, "page.md": "x"}, "failed")
        _, sources = self.build()
        self.assertEqual({source["id"]: source["ready"] for source in sources}, {"web-1": True, "web-2": False})

    def test_prints_what_each_subject_holds_and_each_link_that_leads_nowhere(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        subject = self.add_subject("programming")
        idea = subject / "03-ranking" / "recommendations" / "an-idea.md"
        idea.parent.mkdir(parents=True)
        idea.write_text("# An idea\n\n- Status: suggested\n\n## Claims\n\n- web-1, findings.md, claim 9: Gone.\n")
        lines = self.output_lines()
        self.assertIn("programming: 0 runs, 1 idea, 1 suggested", lines)
        self.assertIn(f"Leads nowhere, in {idea}: web-1, findings.md, claim 9", lines)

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

    def test_makes_a_new_page_private(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.assertEqual(self.build_with_umask(0o022), 0o600)

    def test_keeps_the_permissions_the_owner_gave_the_page(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "text"})
        self.build()
        # Each umask would give a new file the opposite of what the owner chose.
        for mode, umask in ((0o600, 0o022), (0o644, 0o077)):
            with self.subTest(oct(mode)):
                (self.storage / "viewer.html").chmod(mode)
                self.assertEqual(self.build_with_umask(umask), mode)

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
        # AGENTS.md is the contract's name in copies made before ADR 0022.
        for contract in ("CONTEXT.md", "AGENTS.md"):
            with self.subTest(contract=contract):
                repo = self.storage.parent / f"repo-{contract}"
                (repo / "stages" / "01-intake").mkdir(parents=True)
                (repo / "stages" / "01-intake" / contract).write_text("procedure")
                (repo / "content" / "01-intake").mkdir(parents=True)
                result = self.run_script(repo / "content")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("inside a copy of the research-bots repository", result.stderr)
                self.assertFalse((repo / "content" / "viewer.html").exists())

    def test_refuses_storage_whose_sources_are_still_in_a_subject_folder(self):
        self.add_subject("programming", "01-intake/sources/web-1/source.md")
        (self.storage / "viewer.html").write_text("the earlier page")
        message = f"{self.storage / 'programming'} holds its own 01-intake/"
        self.assert_refused(message)
        self.add("web-2", {"source.md": RECORD, "page.md": "x"})
        self.assert_refused(message)

    def test_refuses_storage_whose_intake_folder_was_moved_into_another(self):
        self.add("web-1", {"source.md": RECORD, "page.md": "x"})
        (self.intake / "01-intake").mkdir()
        self.assert_refused(f"{self.intake} holds its own 01-intake/")

    def test_refuses_storage_without_an_intake_folder(self):
        self.add_subject("programming", "02-parsing/INDEX.md")
        (self.storage / "viewer.html").write_text("the earlier page")
        self.assert_refused(f"No 01-intake folder in {self.storage}")

    def test_refuses_a_subject_folder_and_asks_for_the_storage_folder(self):
        for number, mark in enumerate(("subject.md", "02-parsing/INDEX.md")):
            with self.subTest(mark):
                subject = self.storage / f"subject-{number}"
                (subject / "01-intake").mkdir(parents=True)
                (subject / mark).parent.mkdir(exist_ok=True)
                (subject / mark).write_text("x")
                self.assert_refused("Give the storage folder", subject)

    def test_refuses_a_folder_it_cannot_look_into(self):
        self.storage.mkdir()
        for path in (self.storage.with_name("missing"), self.make_unreadable(self.storage)):
            with self.subTest(path.name):
                result = self.run_script(path)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr.startswith(f"Could not look into {path}: "), result.stderr)
        self.storage.chmod(0o444)
        self.assertEqual(self.run_script().stderr, f"Could not look into {self.storage}: Permission denied\n")


if __name__ == "__main__":
    unittest.main()
