"""Run: python3 -m unittest discover -s stages/01-intake/check

Every page and transcript here is invented.
"""
import importlib.util
import os
import resource
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_source.py")


def sentence(topic, count=12):
    """Words that appear in no other sentence, so a lost one cannot match by accident."""
    return " ".join(f"{topic}{n}" for n in range(count))


def paragraphs(topic, count, size=12):
    return [sentence(f"{topic}x{n}y", size) for n in range(count)]


def page(*blocks, title="An invented page"):
    return f"<html><head><title>{title}</title></head><body>{''.join(blocks)}</body></html>"


def p(text):
    return f"<p>{text}</p>"


def table(words, header="th"):
    cells = "".join(f"<td>{word}</td>" for word in words.split())
    return f"<table><tr><{header}>Name</{header}></tr><tr>{cells}</tr></table>"


def lines_run(html_path):
    """How many lines of the check run to parse a page: its cost, without the noise of a clock."""
    spec = importlib.util.spec_from_file_location("check_source", SCRIPT)
    check_source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check_source)
    count = 0

    def trace(frame, event, _):
        nonlocal count
        if frame.f_code.co_filename != str(SCRIPT):
            return None
        count += event == "line"
        return trace

    earlier = sys.gettrace()
    sys.settrace(trace)
    try:
        check_source.parse_page(html_path)
    finally:
        sys.settrace(earlier)
    return count


class CheckSourceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name).resolve()
        self.folder = self.temp / "copy"
        self.folder.mkdir()

    def record(self, kind, file, source="https://example.com",
               dated="- Published: 2026-11-06\n- Publisher: Small Team Talks\n"):
        self.write("source.md", f"# A title\n\n- Kind: {kind}\n- Source: {source}\n{dated}- File: {file}\n")

    def write(self, name, content):
        (self.folder / name).write_bytes(content.encode() if isinstance(content, str) else content)

    def web_page(self, html, text, file="page.md (backup: page.html)"):
        self.record("web page", file)
        self.write("page.html", html)
        self.write("page.md", text)

    def document(self, name, content, copy=None):
        original = self.temp / name
        original.write_bytes(content)
        self.record("document file", name, source=str(original))
        self.write(name, content if copy is None else copy)
        return original

    def run_script(self, folder=None):
        command = [sys.executable, "-I", str(SCRIPT), str(folder or self.folder)]
        return subprocess.run(command, capture_output=True, check=False, text=True, encoding="utf-8")

    def check(self, exit_code):
        result = self.run_script()
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return (self.folder / "check.md").read_text(encoding="utf-8")

    def assert_passes(self):
        text = self.check(0)
        self.assertEqual(text.splitlines()[0], "pass")
        return text

    def assert_fails(self, *reasons):
        text = self.check(1)
        first = text.splitlines()[0]
        self.assertTrue(first.startswith("fail: "), first)
        for reason in reasons:
            self.assertIn(reason, first)
        return text

    def assert_does_not_run(self, message, folder=None):
        before = self.files()
        result = self.run_script(folder)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(message, result.stderr)
        self.assertEqual(self.files(), before)

    def files(self):
        return {f: f.read_bytes() for f in self.temp.rglob("*") if f.is_file()}

    # The record

    def test_does_not_run_on_a_wrong_path(self):
        self.assert_does_not_run("there is no folder", self.temp / "nowhere")

    def test_does_not_run_without_a_record(self):
        self.write("pasted.md", "text")
        self.assert_does_not_run("no source.md")

    def test_does_not_run_on_an_unknown_kind(self):
        self.record("podcast", "pasted.md")
        self.write("pasted.md", "text")
        self.assert_does_not_run("Kind")

    def test_every_allowed_form_of_published_passes(self):
        self.write("pasted.md", "text")
        for value in ("2026-11-06", "2026-11", "2026", "2026-11-06 (updated)", "2026 (updated)", "unknown"):
            with self.subTest(value):
                self.record("pasted text", "pasted.md", dated=f"- Published: {value}\n- Publisher: unknown\n")
                self.assert_passes()

    def test_does_not_run_without_a_usable_published_line(self):
        self.write("pasted.md", "text")
        for line in ("", "- Published:\n", *(f"- Published: {value}\n" for value in (
                "Nov 6, 2026", "06.11.2026", "2026-13-01", "2026-02-30", "2026-11-06 (guess)", "unknown (updated)"))):
            with self.subTest(line):
                self.record("pasted text", "pasted.md", dated=f"{line}- Publisher: Small Team Talks\n")
                self.assert_does_not_run("Published line")

    def test_does_not_run_without_a_publisher(self):
        self.write("pasted.md", "text")
        for line in ("", "- Publisher:\n", "- Publisher:  \n"):
            with self.subTest(line):
                self.record("pasted text", "pasted.md", dated=f"- Published: 2026-11-06\n{line}")
                self.assert_does_not_run("Publisher line")

    def test_does_not_run_when_the_file_line_names_another_file(self):
        self.record("pasted text", "other.md")
        self.write("pasted.md", "text")
        self.assert_does_not_run("pasted.md")

    def test_does_not_run_when_a_web_page_names_its_backup_as_the_file(self):
        text = paragraphs("word", 10)
        self.web_page(page(*map(p, text)), "\n\n".join(text), file="page.html")
        self.assert_does_not_run("page.md")

    def test_does_not_run_on_the_home_folder_of_an_unknown_user(self):
        self.assert_does_not_run("home directory", "~no-such-user-here/copy")

    # Content that is missing or empty

    def test_fails_without_content(self):
        for kind in ("YouTube video", "document file", "pasted text"):
            with self.subTest(kind):
                self.record(kind, "anything.txt")
                self.assert_fails("there is no content file")

    def test_fails_on_empty_content(self):
        self.record("pasted text", "pasted.md")
        for content in ("", " \n\n"):
            self.write("pasted.md", content)
            self.assert_fails("pasted.md is empty")

    def test_fails_an_empty_backup_beside_a_stray_page(self):
        text = paragraphs("word", 10)
        self.web_page("", "\n\n".join(text))
        self.write("page 2.html", page(*map(p, text)))
        self.assert_fails("page.html is empty")

    def test_fails_when_either_web_page_file_is_missing_or_empty(self):
        text = paragraphs("word", 10)
        html, markdown = page(*map(p, text)), "\n\n".join(text)
        for lost, reason in (("page.html", "no saved page"), ("page.md", "no extracted text")):
            with self.subTest(missing=lost):
                self.web_page(html, markdown)
                (self.folder / lost).unlink()
                self.assert_fails(reason)
            with self.subTest(empty=lost):
                self.web_page(html, markdown)
                self.write(lost, "")
                self.assert_fails(f"{lost} is empty")

    def test_does_not_count_hidden_files_or_its_own_as_content(self):
        self.record("pasted text", "pasted.md")
        self.write(".DS_Store", "x")
        self.write("check.md", "pass\n")
        self.assert_fails("there is no content file")

    # Web pages

    def test_passes_a_page_that_kept_everything(self):
        text = paragraphs("word", 10)
        self.web_page(page(*map(p, text)), "\n\n".join(text))
        self.assertEqual(
            self.assert_passes(), "pass\n\n- File: page.md\n- Kept: 100% of words (120 of 120)\n")

    def test_reads_the_file_name_before_the_backup_note(self):
        text = paragraphs("word", 10)
        self.web_page(page(*map(p, text)), "\n\n".join(text),
                      file="page.md (backup: page.html, downloaded again (twice); same text)")
        self.assert_passes()

    def test_fails_a_page_with_few_words(self):
        self.web_page(page(p(sentence("word", 49))), sentence("word", 49))
        self.assert_fails("page.md has only 49 words")
        self.web_page(page(p(sentence("word", 50))), sentence("word", 50))
        self.assert_passes()

    def test_fails_a_short_page_with_an_error_phrase(self):
        text = sentence("word", 100)
        for phrase in ("Sign in", "log in", "Not Found", "access denied", "Are you a robot", "enable JavaScript"):
            with self.subTest(phrase):
                self.web_page(page(p(text), p(phrase)), f"{text}\n\n**{phrase.upper()}**.")
                self.assertIn(f'a short page that says "{phrase}"'.lower(), self.assert_fails().lower())
        with self.subTest("in the title"):
            self.web_page(page(p(text), title="Page not found | Example"), text)
            self.assert_fails('a short page that says "not found"')

    def test_passes_a_long_article_that_mentions_signing_in(self):
        text = [*paragraphs("word", 30), "Choose sign in when you are ready to start the worker"]
        self.web_page(page(*map(p, text), title="How to sign in"), "\n\n".join(text))
        self.assert_passes()

    def test_does_not_read_a_phrase_inside_other_words(self):
        text = f"{sentence('word', 60)} good design in practice and a blog in print"
        self.web_page(page(p(text)), text)
        self.assert_passes()

    def test_fails_a_page_that_kept_under_75_percent(self):
        kept, lost = paragraphs("kept", 74, 10), paragraphs("lost", 26, 10)
        self.web_page(page(*map(p, kept + lost)), "\n\n".join(kept))
        result = self.assert_fails("only 74% of the page's words were kept")
        self.assertIn("- Kept: 74% of words (740 of 1,000)", result)
        kept.append(lost.pop())
        self.web_page(page(*map(p, kept + lost)), "\n\n".join(kept))
        self.assertIn("- Note: 25 of 100 text blocks are missing", self.assert_passes())

    def test_rounds_the_kept_share_down(self):
        kept, lost = paragraphs("kept", 749, 10), paragraphs("lost", 251, 10)
        self.web_page(page(*map(p, kept + lost)), "\n\n".join(kept))
        self.assertIn("- Kept: 74% of words", self.assert_fails("only 74%"))

    def test_fails_lost_code_on_a_page_that_kept_most_words(self):
        text, code = paragraphs("word", 40), sentence("code", 50)
        html = page(*map(p, text), f"<pre><code><div>{code}</div></code></pre>")
        self.web_page(html, "\n\n".join(text))
        result = self.assert_fails("only 0% of the words in code blocks were kept")
        self.assertIn("- Note: 1 of 1 code block is missing", result)
        self.assertNotIn("page's words", result)
        self.web_page(html, "\n\n".join([*text, f"```\n{code}\n```"]))
        self.assert_passes()

    def test_notes_lost_code_too_short_to_fail_a_page(self):
        text = paragraphs("word", 40)
        self.web_page(page(*map(p, text), f"<pre>{sentence('code', 49)}</pre>"), "\n\n".join(text))
        self.assertIn('- code: "code0 code1', self.assert_passes())

    def test_fails_a_lost_data_table(self):
        text, cells = paragraphs("word", 40), sentence("cell", 60)
        html = page(*map(p, text), table(cells))
        self.web_page(html, "\n\n".join(text))
        self.assert_fails("only 0% of the words in data tables were kept")
        self.web_page(html, "\n\n".join([*text, f"| Name |\n| {' | '.join(cells.split())} |"]))
        self.assert_passes()

    def test_ignores_a_lost_menu_table_and_a_lost_notice(self):
        text = paragraphs("word", 40)
        links = "".join(f"<td><a href='/'>{word}</a></td>" for word in sentence("menu", 60).split())
        menu = f"<table><tr><th>Menu</th></tr><tr>{links}</tr></table>"
        notice = table(sentence("notice", 60), header="td")
        items = sentence("item", 60).split()
        link_shapes = {
            "one link per item": "".join(f"<li><a href='/'>{item}</a></li>" for item in items),
            "blocks in one link": f"<a href='/'>{''.join(f'<div>{item}</div>' for item in items)}</a>",
            "lines in one link": f"<a href='/'>{'<br>'.join(items)}</a>",
        }
        for shape, links in link_shapes.items():
            with self.subTest(shape):
                list_menu = f"<table><tr><th>{sentence('heading', 20)}</th></tr><tr><td>{links}</td></tr></table>"
                self.web_page(page(*map(p, text), menu, notice, list_menu), "\n\n".join(text))
                self.assertNotIn("Note", self.assert_passes())

    def test_notes_lost_captions(self):
        text = paragraphs("word", 40)
        captions = "".join(f"<figure><figcaption>{c}</figcaption></figure>" for c in paragraphs("caption", 3, 8))
        self.web_page(page(*map(p, text), captions), "\n\n".join(text))
        result = self.assert_passes()
        self.assertIn("- Note: 3 of 3 captions are missing", result)
        self.assertIn('## Missing\n\n- caption: "captionx0y0 captionx0y1', result)

    def test_passes_a_page_with_nothing_to_compare(self):
        text = sentence("word", 60)
        self.web_page(page(table(text, header="td")), text)
        result = self.assert_passes()
        self.assertIn("- Note: the saved page has no blocks to compare", result)
        self.assertNotIn("Kept", result)

    def test_leaves_out_menus_scripts_and_short_blocks(self):
        text = paragraphs("word", 10)
        left_out = "".join(
            f"<{tag}><div>{sentence(tag)}</div></{tag}>"
            for tag in ("script", "style", "noscript", "template", "nav", "header", "footer", "form", "button"))
        self.web_page(page(left_out, *map(p, text), p("Only five words are here")), "\n\n".join(text))
        self.assertIn("100% of words (120 of 120)", self.assert_passes())

    def test_counts_nested_text_once_in_its_innermost_block(self):
        outer, inner = sentence("outer"), paragraphs("inner", 10)
        items = "".join(f"<li><b>{text}</b></li>" for text in inner)
        self.web_page(page(f"<article>{outer}<ul>{items}</ul></article>"), "\n".join([outer, *inner]))
        self.assertIn("100% of words (132 of 132)", self.assert_passes())

    def test_reads_a_page_with_unclosed_stray_and_malformed_tags(self):
        text = paragraphs("word", 10)
        html = page("<![bogus[ x ]>", "<ul>", *(f"<li>{t}</span>" for t in text), "</ul>", "<br/>")
        self.web_page(html, "\n".join(text))
        self.assertIn("100% of words (120 of 120)", self.assert_passes())

    def test_a_tag_opened_around_a_block_and_closed_inside_it_does_not_end_the_block(self):
        text = sentence("word", 60)
        self.web_page(page(f"<span><p>{text}</span> and four more words</p>"), f"{text} and four more words")
        self.assertIn("100% of words (64 of 64)", self.assert_passes())

    def test_the_work_for_unclosed_and_stray_tags_grows_with_the_page_not_its_square(self):
        shapes = {
            "stray block end tags": ("", "<li>", "</h1>"),
            "stray inline end tags": ("<li>", "<b>", "</i>"),
            "end tags of a tag opened around the block": ("<i><li>", "<b>", "</i>"),
        }
        path = self.temp / "page.html"
        for name, (start, unclosed, stray) in shapes.items():
            with self.subTest(name):
                cost = []
                for count in (100, 200):
                    path.write_text(start + unclosed * count + stray * count, encoding="utf-8")
                    cost.append(lines_run(path))
                # Twice the page costs twice as much when the work is linear, nearly four times when it is not.
                self.assertLess(cost[1], cost[0] * 2.5)

    def test_does_not_count_the_marks_trafilatura_adds_as_lost_text(self):
        # Each pair is a page's HTML and what trafilatura 2.4.0 writes for it.
        shapes = {
            "escaped underscore": ("max_retry{0}_count", r"max\_retry{0}\_count"),
            "soft hyphen": ("inter&shy;mediate{0}", "intermediate{0}"),
            "direction mark": ("left&#8206;right{0}", "leftright{0}"),
            "raised and lowered": ("word{0}<sup>1</sup> H<sub>2</sub>O", "word{0}<sup>1</sup> H<sub>2</sub>O"),
            "bold and code inside a word": ("<b>N</b>ote{0} <code>job{0}</code>s", "**N**ote{0} `job{0}`s"),
            "underlined": ("<u>under{0}</u>line __init{0}__", r"<u>under{0}</u>line \_\_init{0}\_\_"),
            "struck and starred": ("{0}<del>gone</del> a*b{0}", r"{0}~~gone~~ a\*b{0}"),
        }
        for name, (html, markdown) in shapes.items():
            with self.subTest(name):
                lines = [[shape.format(f"{n}x{m}") for m in range(12)] for n in range(10) for shape in (html, markdown)]
                self.web_page(page(*(p(" ".join(line)) for line in lines[::2])),
                              "\n\n".join(" ".join(line) for line in lines[1::2]))
                self.assertIn("- Kept: 100%", self.assert_passes())

    def test_reads_a_page_in_the_encoding_it_declares(self):
        text = [t.replace("word", "été") for t in paragraphs("word", 10)]
        html = page("<meta charset='iso-8859-1'>", *map(p, text)).encode("iso-8859-1")
        self.web_page(html, "\n\n".join(text))
        self.assertIn("100% of words", self.assert_passes())

    def test_reads_curly_quotes_on_a_page_that_declares_latin_1(self):
        text = [f"It’s late and we don’t think worker{i}’s queue isn’t full" for i in range(20)]
        html = page("<meta charset='iso-8859-1'>", *map(p, text)).encode("windows-1252")
        self.web_page(html, "\n\n".join(text))
        self.assertIn("100% of words", self.assert_passes())

    def test_writes_a_result_when_the_page_holds_an_invalid_character(self):
        text = paragraphs("word", 40)
        html = page("<meta charset='utf-7'>", *map(p, text), p("+2AA- " + sentence("lost"))).encode() + b"\xff"
        self.web_page(html, "\n\n".join(text))
        self.assertIn("- Note: 1 of 41 text blocks is missing", self.assert_passes())

    def test_lists_at_most_20_missing_blocks(self):
        text = paragraphs("word", 200)
        self.web_page(page(*map(p, text)), "\n\n".join(text[23:]))
        listed = self.assert_passes().split("## Missing\n\n")[1].splitlines()
        self.assertEqual(len(listed), 21)
        self.assertEqual(listed[0], f'- text: "{text[0]}"')
        self.assertEqual(listed[-1], "- and 3 more")

    def test_lists_a_missing_block_on_one_shortened_line(self):
        text = paragraphs("word", 40)
        lost = sentence("lost", 30).replace(" ", "\n\n## ")
        self.web_page(page(*map(p, text), p(lost)), "\n\n".join(text))
        self.assertRegex(self.assert_passes(), r'## Missing\n\n- text: "lost0 ## lost1 .*…"\n$')

    def test_gives_every_reason(self):
        self.web_page(page(p(sentence("lost", 100)), p("Sign in")), "Sign in")
        self.assert_fails('page.md has only 2 words; a short page that says "sign in"; only 0%')

    # Documents, videos and pasted text

    def test_passes_an_identical_document(self):
        self.document("Spec (final) [v2] (backup: no).pdf", b"%PDF-\xff\xfe")
        self.assertEqual(self.assert_passes(), "pass\n\n- File: Spec (final) [v2] (backup: no).pdf\n")

    def test_fails_a_document_that_differs_from_its_original(self):
        self.document("spec.pdf", b"one", copy=b"two")
        self.assert_fails("the copy differs from")

    def test_notes_that_the_original_document_is_gone(self):
        self.document("spec.pdf", b"one").unlink()
        self.assertIn("- Note: the original is no longer at", self.assert_passes())

    def test_does_not_run_on_a_document_without_a_source_path(self):
        self.write("spec.pdf", "one")
        for source in ("", "spec.pdf"):
            with self.subTest(source):
                self.record("document file", "spec.pdf", source=source)
                self.assert_does_not_run("full path")

    def test_notes_a_short_transcript(self):
        self.record("YouTube video", "transcript_INVENTEDvid.txt")
        self.write("transcript_INVENTEDvid.txt", sentence("word", 49))
        result = self.assert_passes()
        self.assertIn("- Note: the transcript has only 49 words", result)
        self.assertIn("- Not checked: whether the transcript covers the whole video", result)
        self.write("transcript_INVENTEDvid.txt", sentence("word", 50))
        self.assertNotIn("Note", self.assert_passes())

    def test_says_what_it_cannot_know_about_pasted_text(self):
        self.record("pasted text", "pasted.md")
        self.write("pasted.md", "short")
        self.assertEqual(
            self.assert_passes(),
            "pass\n\n- File: pasted.md\n- Not checked: whether the text matches the original\n")

    # What it writes

    def test_keeps_the_earlier_result_when_writing_fails(self):
        self.record("pasted text", "pasted.md")
        self.write("pasted.md", "short")
        self.write("check.md", "fail: an earlier result\n")
        before = self.files()
        # A file size limit stands in for a full disk.
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.folder)], capture_output=True,
                                check=False, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (10, 10)))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(self.files(), before)

    def test_passes_in_a_folder_the_terminal_cannot_show(self):
        self.folder = self.temp / "日本"
        self.folder.mkdir()
        self.record("pasted text", "pasted.md")
        self.write("pasted.md", "short")
        command = [sys.executable, str(SCRIPT), str(self.folder)]
        result = subprocess.run(command, capture_output=True, check=False,
                                env={**os.environ, "PYTHONIOENCODING": "ascii"})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_an_output_that_cannot_be_written_does_not_change_the_result(self):
        self.record("pasted text", "pasted.md")
        self.write("pasted.md", "short")
        failing = self.temp / "failing"
        failing.mkdir()
        (failing / "source.md").write_bytes((self.folder / "source.md").read_bytes())
        reader, broken_pipe = os.pipe()
        os.close(reader)
        self.addCleanup(os.close, broken_pipe)
        outputs = {
            "closed output": {"preexec_fn": lambda: os.close(1)},
            "closed output and errors": {"preexec_fn": lambda: os.closerange(1, 3)},
            "broken output and errors": {"stdout": broken_pipe, "stderr": broken_pipe},
        }
        for folder, exit_code in ((self.folder, 0), (failing, 1), (self.temp / "nowhere", 2)):
            for name, options in outputs.items():
                with self.subTest(name, exit_code=exit_code):
                    result_file = folder / "check.md"
                    if result_file.exists():
                        result_file.unlink()
                    command = [sys.executable, "-I", str(SCRIPT), str(folder)]
                    result = subprocess.run(command, check=False, **options)
                    self.assertEqual(result.returncode, exit_code)
                    self.assertEqual(result_file.exists(), exit_code != 2)

    def test_changes_nothing_but_check_md_and_gives_the_same_result_twice(self):
        text = paragraphs("word", 10)
        self.web_page(page(*map(p, text), p(sentence("lost"))), "\n\n".join(text))
        before = self.files()
        self.assert_passes()
        first = self.files()
        self.assert_passes()
        self.assertEqual(self.files(), first)
        self.assertEqual(first.keys() - before.keys(), {self.folder / "check.md"})
        self.assertEqual({path: first[path] for path in before}, before)


if __name__ == "__main__":
    unittest.main()
