"""Run: python3 -m unittest discover -s scripts

Each test builds a small repository in a temporary folder and runs the scripts there as a
contributor would. Every stage, record and changelog line here is invented.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
CHECK = SCRIPTS / "check_repo.py"
NEW_ADR = SCRIPTS / "new-adr.sh"
TEMPLATE = SCRIPTS.parent / "docs" / "adr" / "template.md"

ROOT_MAP = """\
# Map

| Request | Folder | Start with |
| --- | --- | --- |
| Take something in | `stages/01-intake/` | `stages/01-intake/CONTEXT.md` |
| Set up | `setup/` | `setup/AGENTS.md` |

Content lives in `<storage>/01-intake/`. Run `python3 scripts/check_repo.py`. See [the goals](GOALS.md).
"""

CONTRACT = """\
# Intake

## Inputs

Reads `stages/01-intake/references/rules.md`.

## Process

1. Store it.

## Outputs

Writes `<storage>/01-intake/`.

## Check

The owner looks.
"""

INDEX_HEAD = """\
# Architecture Decision Records

## Index

| # | Decision | Status | Date |
| --- | --- | --- | --- |
"""


def adr(number, title, status="Accepted", day="2026-12-14", extra=""):
    return f"# {number:04d}. {title}\n\n- Status: {status}\n- Date: {day}\n{extra}\n## Context\n\nIt was decided.\n"


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def row(number, title, status="Accepted", day="2026-12-14", folder=""):
    escaped = title.replace("|", "\\|")
    return f"| [{number:04d}]({folder}{number:04d}-{slug(title)}.md) | {escaped} | {status} | {day} |\n"


class Repo:
    """A throwaway repository with origin/main pointing at its first commit."""

    def __init__(self, folder, new=True):
        self.root = Path(folder)
        self.env = {
            key: value for key, value in os.environ.items() if not key.startswith(("GIT_", "GITHUB_"))
        }
        self.env.update({
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
        })
        if new:
            self.git("init", "-q", "-b", "main")

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.root,  # noqa: S607 - git is found on PATH like any developer tool
                                env=self.env, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {result.stderr}")
        return result.stdout

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, name):
        return (self.root / name).read_text(encoding="utf-8")

    def commit(self, message="Change"):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def publish_main(self):
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def run(self, *command, extra_env=None):
        env = dict(self.env, **(extra_env or {}))
        return subprocess.run(list(command), cwd=self.root, env=env, capture_output=True, text=True, check=False)

    def check(self, extra_env=None):
        return self.run(sys.executable, "-I", str(CHECK), extra_env=extra_env)


def valid_repo(folder):
    repo = Repo(folder)
    repo.write("AGENTS.md", ROOT_MAP)
    repo.write("GOALS.md", "# Goals\n")
    repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n")
    repo.write("setup/AGENTS.md", "# Setup\n\nRead `setup/AGENTS.md`.\n")
    repo.write("stages/01-intake/CONTEXT.md", CONTRACT)
    repo.write("stages/01-intake/references/rules.md", "# Rules\n\nBack to [the contract](../CONTEXT.md#check).\n")
    repo.write("docs/adr/template.md", TEMPLATE.read_text(encoding="utf-8"))
    repo.write("docs/adr/archive/0006-run-old-things.md", adr(6, "Run old things", "Superseded by [0007](../0007-start-again.md)"))
    repo.write("docs/adr/0007-start-again.md", adr(7, "Start again", extra="- Supersedes: [0006](archive/0006-run-old-things.md)\n"))
    repo.write("docs/adr/README.md", INDEX_HEAD + row(6, "Run old things", "Superseded by [0007](0007-start-again.md)", folder="archive/") + row(7, "Start again"))
    repo.write("scripts/check_repo.py", "")
    repo.write("scripts/new-adr.sh", NEW_ADR.read_text(encoding="utf-8"))
    (repo.root / "scripts" / "new-adr.sh").chmod(0o755)
    repo.write(".gitignore", "ignored/\n")
    repo.commit("Start")
    repo.publish_main()
    repo.git("checkout", "-q", "-b", "work")
    return repo


class RepoTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Built once and copied for each test, because starting Git many times is most of a test's time.
        cls.original = tempfile.mkdtemp()
        cls.addClassCleanup(shutil.rmtree, cls.original)
        valid_repo(cls.original)

    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        shutil.copytree(self.original, folder, dirs_exist_ok=True)
        self.repo = Repo(folder, new=False)

    def assertPasses(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def assertFails(self, result, *fragments):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)
        return result.stdout


class ValidRepository(RepoTestCase):
    def test_a_valid_repository_passes(self):
        self.assertIn("All repository checks passed.", self.assertPasses(self.repo.check()))

    def test_it_never_writes_a_file(self):
        before = self.repo.git("status", "--porcelain", "--ignored")
        self.repo.check()
        self.assertEqual(self.repo.git("status", "--porcelain", "--ignored"), before)

    def test_it_runs_from_a_subfolder(self):
        result = subprocess.run([sys.executable, "-I", str(CHECK)], cwd=self.repo.root / "stages", env=self.repo.env,
                                capture_output=True, text=True, check=False)
        self.assertPasses(result)


class StructureRules(RepoTestCase):
    def test_a_badly_named_stage_folder_fails(self):
        self.repo.write("stages/parsing/CONTEXT.md", CONTRACT)
        self.assertFails(self.repo.check(), "stages/parsing/: a stage folder is named NN-name")

    def test_the_shared_rules_are_not_judged_as_a_stage_but_their_paths_are_checked(self):
        self.repo.write("stages/_shared/reading.md", "# Reading\n")
        self.assertPasses(self.repo.check())
        self.repo.write("stages/_shared/reading.md", "See `stages/01-intake/gone.md`.\n")
        self.assertFails(self.repo.check(), "stages/_shared/reading.md:1: `stages/01-intake/gone.md` does not exist")

    def test_two_stages_with_one_number_fail(self):
        self.repo.write("stages/01-other/CONTEXT.md", CONTRACT)
        self.repo.write("AGENTS.md", ROOT_MAP + "\n| Other | `stages/01-other/` | x |\n")
        self.assertFails(self.repo.check(), "01-intake and 01-other share the number 01")

    def test_a_stage_without_a_contract_fails(self):
        self.repo.write("stages/02-parsing/references/x.md", "# X\n")
        self.repo.write("AGENTS.md", ROOT_MAP + "\n| Parse | `stages/02-parsing/` | x |\n")
        self.assertFails(self.repo.check(), "stages/02-parsing/CONTEXT.md: missing.")

    def test_a_contract_missing_a_section_fails(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT.replace("## Check", "## Review"))
        self.assertFails(self.repo.check(), "stages/01-intake/CONTEXT.md: missing ## Check.")

    def test_a_section_heading_inside_a_code_block_does_not_count(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT.replace("## Check", "```\n## Check\n```"))
        self.assertFails(self.repo.check(), "missing ## Check.")

    def test_sections_out_of_order_fail(self):
        text = CONTRACT.replace("## Inputs", "## TEMP").replace("## Process", "## Inputs").replace("## TEMP", "## Process")
        self.repo.write("stages/01-intake/CONTEXT.md", text)
        self.assertFails(self.repo.check(), "in that order")

    def test_a_stage_with_no_row_in_the_root_map_fails(self):
        self.repo.write("stages/02-parsing/CONTEXT.md", CONTRACT.replace("01-intake", "02-parsing"))
        self.assertFails(self.repo.check(), "AGENTS.md: no row in the Actions table names `stages/02-parsing/`")

    def test_a_broken_relative_link_fails(self):
        self.repo.write("docs/notes.md", "See [the plan](missing.md) and [setup](../setup/AGENTS.md).\n")
        out = self.assertFails(self.repo.check(), "docs/notes.md:1: the link to missing.md goes nowhere")
        self.assertNotIn("setup/AGENTS.md goes nowhere", out)

    def test_a_broken_link_in_an_archived_record_fails(self):
        self.repo.write("docs/adr/archive/0006-run-old-things.md",
                        adr(6, "Run old things", "Superseded by [0007](../0007-start-again.md)", extra="See [x](gone.md).\n"))
        self.assertFails(self.repo.check(), "docs/adr/archive/0006-run-old-things.md:5: the link to gone.md goes nowhere")

    def test_a_broken_reference_link_fails_but_a_footnote_does_not(self):
        self.repo.write("docs/notes.md", "See [the plan][p] and a note[^1].\n\n[p]: missing.md\n[^1]: A footnote about things.\n")
        out = self.assertFails(self.repo.check(), "docs/notes.md:3: the link to missing.md goes nowhere")
        self.assertNotIn("the link to A goes nowhere", out)

    def test_web_links_code_examples_and_anchors_are_not_flagged(self):
        self.repo.write("docs/notes.md", textwrap.dedent("""\
            [web](https://example.invalid/missing.md) [mail](mailto:x@example.invalid) [here](#top)
            Inline code: `[x](missing-one.md)`.

            ```markdown
            [x](missing-two.md)
            ```
            [heading](../GOALS.md#goals) [folder](../stages/01-intake/) [root](../) [here too](./)
            """))
        self.assertPasses(self.repo.check())

    def test_a_link_to_an_ignored_or_deleted_file_fails(self):
        self.repo.write("ignored/secret.md", "# Ignored\n")
        self.repo.write("docs/notes.md", "[x](../ignored/secret.md)\n")
        self.assertFails(self.repo.check(), "the link to ../ignored/secret.md goes nowhere")

    def test_a_fence_followed_by_text_does_not_close_a_code_block(self):
        self.repo.write("docs/notes.md", "```\n```example\n[x](missing-one.md)\n```\n[y](missing-two.md)\n")
        out = self.assertFails(self.repo.check(), "docs/notes.md:5: the link to missing-two.md goes nowhere")
        self.assertNotIn("missing-one.md", out)

    def test_only_spaces_or_tabs_may_follow_a_closing_fence(self):
        self.repo.write("docs/notes.md", "```\n[x](missing.md)\n```\u00a0\n[y](gone.md)\n```\n")
        self.assertPasses(self.repo.check())

    def test_a_tab_before_backticks_does_not_open_a_code_block(self):
        self.repo.write("docs/notes.md", "\t```\n[x](missing.md)\n\t```\n")
        self.assertFails(self.repo.check(), "docs/notes.md:2: the link to missing.md goes nowhere")

    def test_a_link_with_balanced_parentheses_resolves(self):
        self.repo.write("docs/plan(old).md", "# Old plan\n")
        self.repo.write("docs/notes.md", "See [the plan](plan(old).md) and [gone](gone(old).md).\n")
        out = self.assertFails(self.repo.check(), "the link to gone(old).md goes nowhere")
        self.assertNotIn("plan(old", out)

    def test_ignored_files_are_never_read(self):
        self.repo.write("ignored/broken.md", "[x](missing.md)\n")
        self.assertPasses(self.repo.check())

    def test_a_file_deleted_but_not_committed_is_skipped(self):
        self.repo.write("docs/notes.md", "[x](missing.md)\n")
        self.repo.commit("Add notes\n\nChangelog: none needed, because test")
        (self.repo.root / "docs" / "notes.md").unlink()
        self.assertPasses(self.repo.check())

    def test_a_missing_repository_path_fails(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT.replace("references/rules.md", "references/gone.md"))
        self.assertFails(self.repo.check(), "stages/01-intake/CONTEXT.md:5: `stages/01-intake/references/gone.md` does not exist")

    def test_a_missing_path_in_a_reference_file_fails(self):
        self.repo.write("stages/01-intake/references/rules.md", "See `references/gone.md`, then `references/rules.md`.\n")
        out = self.assertFails(self.repo.check(), "references/rules.md:1: `stages/01-intake/references/gone.md` does not exist")
        self.assertNotIn("rules.md` does not exist", out)

    def test_a_missing_script_in_a_command_fails(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\n```bash\npython3 -I _tools/gone.py <folder>\n```\n")
        self.assertFails(self.repo.check(), "the command runs _tools/gone.py, which does not exist")

    def test_a_section_name_that_is_not_a_heading_fails(self):
        for pointer in ('"Gone" in `references/rules.md`', '"Rules" and "Gone" in `references/rules.md`',
                        "`setup/AGENTS.md` (Setup, Gone)"):
            with self.subTest(pointer):
                self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + f"\nFollow {pointer}.\n")
                out = self.assertFails(self.repo.check(), 'has no heading "Gone"')
                self.assertEqual(out.count("has no heading"), 1, out)

    def test_a_section_name_that_is_a_heading_passes(self):
        self.repo.write("stages/01-intake/references/rules.md", "# Rules\n\n## `source.md`\n")
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + '\nSee "source.md" in `references/rules.md` and `setup/AGENTS.md` (Setup).\n')
        self.assertPasses(self.repo.check())

    def test_a_path_under_a_top_folder_the_change_removed_fails(self):
        self.repo.write("_tools/viewer/build.py", "print()\n")
        self.repo.write("AGENTS.md", ROOT_MAP + "\nThe page builder is in `_tools/viewer/`.\n")
        self.repo.commit("Add the builder")
        self.repo.publish_main()
        (self.repo.root / "_tools" / "viewer" / "build.py").unlink()
        self.repo.commit("Remove the builder\n\nChangelog: none needed, because test\nADR: none needed, because test")
        self.assertFails(self.repo.check(), "`_tools/viewer/` does not exist")

    def test_placeholders_commands_and_paths_outside_the_checked_files_are_not_flagged(self):
        self.repo.write("AGENTS.md", ROOT_MAP + "\n`stages/NN-name/` is a <placeholder>: `stages/<NN-name>/`. `docs/a b`.\n")
        self.assertFails(self.repo.check(), "`stages/NN-name/` does not exist")
        self.repo.write("AGENTS.md", ROOT_MAP + "\n`stages/<NN-name>/` and `<storage>/01-intake/` and `git fetch origin`.\n")
        self.repo.write("docs/development.md", "`stages/99-gone/` is only checked in contracts.\n")
        self.assertPasses(self.repo.check())

    def test_long_files_only_warn(self):
        self.repo.write("AGENTS.md", ROOT_MAP + "\n" * 70)
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "word " * 2100)
        out = self.assertPasses(self.repo.check())
        self.assertIn("Warning: AGENTS.md:", out)
        self.assertIn("Warning: stages/01-intake/CONTEXT.md:", out)

    def test_warnings_use_the_github_format_in_ci(self):
        self.repo.write("AGENTS.md", ROOT_MAP + "\n" * 70)
        out = self.assertPasses(self.repo.check(extra_env={"GITHUB_ACTIONS": "true"}))
        self.assertIn("::warning file=AGENTS.md::", out)


class AdrRules(RepoTestCase):
    def add_record(self, number, title, status="Accepted", extra="", index_status=None):
        self.repo.write(f"docs/adr/{number:04d}-{slug(title)}.md", adr(number, title, status, extra=extra))
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md") + row(number, title, index_status or status))

    def test_a_duplicate_number_fails(self):
        self.repo.write("docs/adr/0007-another.md", adr(7, "Another"))
        self.assertFails(self.repo.check(), "number 0007 is also used by")

    def test_a_gap_in_the_numbers_fails(self):
        self.add_record(9, "Skip one")
        self.assertFails(self.repo.check(), "no record numbered 0008")

    def test_a_record_without_a_row_fails(self):
        self.repo.write("docs/adr/0008-unlisted.md", adr(8, "Unlisted"))
        self.assertFails(self.repo.check(), "docs/adr/README.md: no row for docs/adr/0008-unlisted.md")

    def test_a_row_without_a_record_fails(self):
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md") + row(8, "Ghost"))
        self.assertFails(self.repo.check(), "no file for record 0008")

    def test_a_row_linking_to_the_wrong_path_fails(self):
        text = self.repo.read("docs/adr/README.md").replace("(archive/0006-", "(0006-")
        self.repo.write("docs/adr/README.md", text)
        self.assertFails(self.repo.check(), "the row links to 0006-run-old-things.md, but the record is archive/0006-run-old-things.md")

    def test_rows_out_of_order_fail(self):
        head, rows = INDEX_HEAD, self.repo.read("docs/adr/README.md")[len(INDEX_HEAD):].splitlines(keepends=True)
        self.repo.write("docs/adr/README.md", head + rows[1] + rows[0])
        self.assertFails(self.repo.check(), "out of number order")

    def test_a_different_title_status_or_date_fails(self):
        text = self.repo.read("docs/adr/README.md").replace("| Start again | Accepted | 2026-12-14 |", "| Begin again | Proposed | 2026-12-15 |")
        self.repo.write("docs/adr/README.md", text)
        self.assertFails(self.repo.check(), "the title differs", "the status \"Proposed\" differs", "the date 2026-12-15 differs")

    def test_a_heading_that_does_not_match_the_file_name_fails(self):
        self.repo.write("docs/adr/0007-start-again.md", adr(7, "Start again", extra="- Supersedes: [0006](archive/0006-run-old-things.md)\n").replace("# 0007.", "# 0070."))
        self.assertFails(self.repo.check(), "the heading should start `# 0007. `")

    def test_an_invalid_status_fails(self):
        self.add_record(8, "Try it", status="Done", index_status="Done")
        self.assertFails(self.repo.check(), "the status `Done` is not valid")

    def test_two_amendments_and_a_title_with_a_bar_are_accepted(self):
        self.add_record(8, "Use A | B", status="Accepted; amended by [0009](0009-fix-it.md), [0010](0010-fix-it-again.md)")
        self.add_record(9, "Fix it", extra="- Amends: [0008](0008-use-a-b.md)\n")
        self.add_record(10, "Fix it again", extra="- Amends: [0008](0008-use-a-b.md) (the second part)\n")
        self.assertPasses(self.repo.check())

    def test_an_unescaped_bar_in_a_row_says_to_escape_it(self):
        self.repo.write("docs/adr/0008-use-a-b.md", adr(8, "Use A | B"))
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md") + "| [0008](0008-use-a-b.md) | Use A | B | Accepted | 2026-12-14 |\n")
        self.assertFails(self.repo.check(), "the row has 5 cells, not 4. Write a | inside a cell as \\|.")

    def test_amendments_joined_by_and_are_accepted(self):
        self.add_record(8, "Use it", status="Accepted; amended by [0009](0009-fix-it.md), [0010](0010-fix-more.md) and [0011](0011-fix-again.md)")
        for number, title in ((9, "Fix it"), (10, "Fix more"), (11, "Fix again")):
            self.add_record(number, title, extra="- Amends: [0008](0008-use-it.md)\n")
        self.assertPasses(self.repo.check())

    def test_amendments_joined_any_other_way_fail(self):
        self.add_record(8, "Use it", status="Accepted; amended by [0009](0009-fix-it.md) & [0010](0010-fix-more.md)")
        self.add_record(9, "Fix it", extra="- Amends: [0008](0008-use-it.md)\n")
        self.add_record(10, "Fix more", extra="- Amends: [0008](0008-use-it.md)\n")
        self.assertFails(self.repo.check(), "is not valid")

    def test_a_supersedes_link_without_its_pair_fails(self):
        self.repo.write("docs/adr/archive/0006-run-old-things.md", adr(6, "Run old things", "Deprecated"))
        self.repo.write("docs/adr/README.md", INDEX_HEAD + row(6, "Run old things", "Deprecated", folder="archive/") + row(7, "Start again"))
        self.assertFails(self.repo.check(), "docs/adr/0007-start-again.md supersedes it, so its status should be `Superseded by [0007]")

    def test_a_superseded_by_status_without_its_pair_fails(self):
        self.repo.write("docs/adr/0007-start-again.md", adr(7, "Start again"))
        self.assertFails(self.repo.check(), "docs/adr/0007-start-again.md: docs/adr/archive/0006-run-old-things.md says it is superseded by this record")

    def test_an_amends_link_without_its_pair_fails(self):
        self.add_record(8, "Fix it", extra="- Amends: [0007](0007-start-again.md)\n")
        self.assertFails(self.repo.check(), "docs/adr/0008-fix-it.md amends it, so its status should end `; amended by [0008]")

    def test_an_amended_by_status_without_its_pair_fails(self):
        self.add_record(8, "Use it", status="Accepted; amended by [0009](0009-fix-it.md)")
        self.add_record(9, "Fix it")
        self.assertFails(self.repo.check(), "says this record amends it, so add `- Amends: [0008]")

    def test_links_to_records_before_0006_are_skipped(self):
        self.add_record(8, "Use it", extra="- Supersedes: [0002](https://example.invalid/0002-old.md)\n")
        self.assertPasses(self.repo.check())

    def test_a_link_whose_number_differs_from_its_target_fails(self):
        self.repo.write("docs/adr/0007-start-again.md", adr(
            7, "Start again", "Accepted; amended by [0008](0008-fix-it.md)",
            extra="- Supersedes: [0006](archive/0006-run-old-things.md)\n"))
        self.repo.write("docs/adr/README.md", INDEX_HEAD
                        + row(6, "Run old things", "Superseded by [0007](0007-start-again.md)", folder="archive/")
                        + row(7, "Start again", "Accepted; amended by [0008](0007-start-again.md)"))
        self.add_record(8, "Fix it", extra="- Amends: [0007](0008-fix-it.md)\n")
        out = self.assertFails(self.repo.check(),
                               "docs/adr/0008-fix-it.md:5: the link labelled 0007 points to 0008-fix-it.md",
                               "docs/adr/README.md:8: the link labelled 0008 points to 0007-start-again.md")
        self.assertNotIn("0007-start-again.md:3", out)

    def test_template_text_left_in_a_record_fails(self):
        self.add_record(8, "Draft", extra="\nWhat was chosen, stated plainly.\n")
        self.assertFails(self.repo.check(), "docs/adr/0008-draft.md:6: still has the template's text")


class ChangeRules(RepoTestCase):
    def test_a_procedure_change_without_a_changelog_line_fails(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.commit("Edit intake")
        self.assertFails(self.repo.check(), "CHANGELOG.md: this change touches stages/01-intake/CONTEXT.md but adds no changelog line")

    def test_a_procedure_change_with_a_changelog_line_passes(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.write("CHANGELOG.md", self.repo.read("CHANGELOG.md") + "\n- Intake says more.\n")
        self.repo.commit("Edit intake")
        self.assertPasses(self.repo.check())

    def test_a_changelog_edit_that_adds_no_new_unreleased_entry_fails(self):
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- Recent.\n\n## [0.1.0]\n\n- Old.\n")
        self.repo.commit("Restructure the changelog\n\nChangelog: none needed, because setup")
        self.repo.publish_main()
        base = self.repo.read("CHANGELOG.md")
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        cases = {
            "a reworded entry": base.replace("- Recent.", "- Recent, reworded."),
            "a heading only": base.replace("### Added\n", "### Added\n\n### Fixed\n"),
            "an entry moved up from a release": base.replace("- Recent.\n", "- Recent.\n- Old.\n").replace("\n\n- Old.\n", "\n"),
            "an entry under a release": base + "- Also old.\n",
            "an entry reworded and another moved up": base.replace("- Recent.\n", "- Recent, reworded.\n- Old.\n").replace("\n\n- Old.\n", "\n"),
            "a comment, a code block, an empty bullet and a rule": base.replace(
                "- Recent.\n", "- Recent.\n<!-- to do -->\n<!--\nlater\n-->\n```\nexample\n```\n- \n1.\n>\n>>\n> -\n1. -\n- [ ]\n\n---\n"),
        }
        for case, text in cases.items():
            with self.subTest(case):
                self.repo.write("CHANGELOG.md", text)
                self.repo.commit(f"Edit intake with {case}")
                self.assertFails(self.repo.check(), "but adds no changelog line")
        self.repo.write("CHANGELOG.md", base.replace("- Recent.\n", "- Recent.\n- Intake says more.\n"))
        self.repo.commit("Add the entry")
        self.assertPasses(self.repo.check())

    def test_removing_a_comment_from_an_entry_is_not_a_new_entry(self):
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n\n- Recent. <!-- check the wording -->\n")
        self.repo.commit("Note a doubt\n\nChangelog: none needed, because setup")
        self.repo.publish_main()
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n\n- Recent.\n")
        self.repo.commit("Edit intake")
        self.assertFails(self.repo.check(), "but adds no changelog line")

    def test_a_new_entry_counts_when_an_older_one_moves_into_a_release(self):
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n\n- Recent.\n\n## [0.1.0]\n\n- Old.\n")
        self.repo.commit("Restructure the changelog\n\nChangelog: none needed, because setup")
        self.repo.publish_main()
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n\n- Intake says more.\n\n## [0.2.0]\n\n- Recent.\n\n## [0.1.0]\n\n- Old.\n")
        self.repo.commit("Edit intake and cut a release")
        self.assertPasses(self.repo.check())

    def test_a_root_map_change_needs_a_changelog_line(self):
        self.repo.write("AGENTS.md", ROOT_MAP + "\nMore.\n")
        self.repo.commit("Edit map")
        self.assertFails(self.repo.check(), "touches AGENTS.md")

    def test_an_exemption_line_with_a_reason_is_accepted_and_printed(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.commit("Edit intake\n\nChangelog: none needed, because it fixes a typo")
        out = self.assertPasses(self.repo.check())
        self.assertIn("Accepted: Changelog: none needed, because it fixes a typo", out)

    def test_an_exemption_in_an_empty_commit_is_accepted(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.commit("Edit intake")
        self.repo.commit("Changelog: none needed, because it changes no behavior")
        self.assertPasses(self.repo.check())

    def test_every_accepted_reason_is_printed(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.commit("Edit intake\n\nChangelog: none needed, because the first reason")
        self.repo.commit("Changelog: none needed, because the second reason")
        out = self.assertPasses(self.repo.check())
        self.assertIn("because the first reason", out)
        self.assertIn("because the second reason", out)

    def test_an_exemption_line_without_a_reason_is_refused(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.repo.commit("Edit intake\n\nChangelog: none needed, because")
        self.assertFails(self.repo.check(), "gives no reason")

    def test_uncommitted_work_does_not_count(self):
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMore.\n")
        self.assertPasses(self.repo.check())

    def test_added_deleted_and_renamed_files_need_a_record(self):
        cases = {
            "added": lambda: self.repo.write("scripts/tool.sh", "echo hi\n"),
            "deleted": lambda: (self.repo.root / "scripts/new-adr.sh").unlink(),
            "renamed": lambda: self.repo.git("mv", "scripts/new-adr.sh", "scripts/start-adr.sh"),
        }
        for name, change in cases.items():
            with self.subTest(name):
                self.repo.git("checkout", "-q", "-B", f"case-{name}", "main")
                change()
                self.repo.commit(f"{name}\n\nChangelog: none needed, because test")
                self.assertFails(self.repo.check(), "but adds no decision record")
                self.repo.write("docs/adr/0008-decide.md", adr(8, "Decide", "Proposed"))
                self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md") + row(8, "Decide", "Proposed"))
                self.repo.commit("Record it")
                self.assertPasses(self.repo.check())

    def test_an_adr_exemption_line_is_accepted(self):
        self.repo.write("scripts/tool.sh", "echo hi\n")
        self.repo.commit("Add a tool\n\nADR: none needed, because it only formats output")
        self.assertIn("Accepted: ADR: none needed, because it only formats output", self.assertPasses(self.repo.check()))

    def test_moving_an_old_record_to_the_archive_is_not_a_new_record(self):
        self.repo.write("scripts/tool.sh", "echo hi\n")
        self.repo.git("mv", "docs/adr/0007-start-again.md", "docs/adr/archive/0007-start-again.md")
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md").replace("(0007-", "(archive/0007-"))
        old = self.repo.read("docs/adr/archive/0006-run-old-things.md").replace("../0007", "0007")
        self.repo.write("docs/adr/archive/0006-run-old-things.md", old)
        moved = self.repo.read("docs/adr/archive/0007-start-again.md").replace("(archive/0006", "(0006")
        self.repo.write("docs/adr/archive/0007-start-again.md", moved)
        self.repo.commit("Archive 0007")
        self.assertFails(self.repo.check(), "but adds no decision record")

    def test_a_change_under_tools_triggers_both_rules(self):
        self.repo.write("_tools/viewer/build.py", "print('hi')\n")
        self.repo.commit("Add a shared tool")
        self.assertFails(self.repo.check(), "touches _tools/viewer/build.py but adds no changelog line",
                         "renames _tools/viewer/build.py but adds no decision record")

    def test_tools_is_not_judged_as_a_stage(self):
        self.repo.write("_tools/viewer/README.md", "# Viewer\n")
        self.assertPasses(self.repo.check())

    def test_editing_a_file_does_not_ask_for_a_record(self):
        self.repo.write("scripts/new-adr.sh", self.repo.read("scripts/new-adr.sh") + "\n")
        self.repo.commit("Edit a script")
        self.assertPasses(self.repo.check())

    def test_no_difference_from_main_passes(self):
        self.assertPasses(self.repo.check())

    def test_a_missing_main_stops_the_check(self):
        self.repo.git("update-ref", "-d", "refs/remotes/origin/main")
        result = self.repo.check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("origin/main was not found", result.stderr)
        self.assertIn("git fetch origin", result.stderr)

    def test_only_the_branchs_own_changes_count_after_merging_a_newer_main(self):
        self.repo.write("README.md", "# Branch\n")
        self.repo.commit("Branch work")
        self.repo.git("checkout", "-q", "main")
        self.repo.write("stages/01-intake/CONTEXT.md", CONTRACT + "\nMain moved.\n")
        self.repo.write("scripts/main-tool.sh", "echo hi\n")
        self.repo.commit("Main work")
        self.repo.publish_main()
        self.repo.git("checkout", "-q", "work")
        self.repo.git("merge", "-q", "--no-edit", "main")
        self.assertPasses(self.repo.check())

    def test_the_ci_merge_checkout_counts_only_the_branchs_changes(self):
        """GitHub checks out the branch merged into main, so HEAD's first parent is main."""
        self.repo.write("README.md", "# Branch\n")
        self.repo.commit("Branch work")
        self.repo.git("checkout", "-q", "main")
        self.repo.write("scripts/main-tool.sh", "echo hi\n")
        self.repo.commit("Main work")
        self.repo.publish_main()
        self.repo.git("checkout", "-q", "--detach", "main")
        self.repo.git("merge", "-q", "--no-ff", "--no-edit", "work")
        self.assertPasses(self.repo.check())


class NewAdr(RepoTestCase):
    def new_adr(self, title):
        return self.repo.run("bash", "scripts/new-adr.sh", title)

    def test_it_adds_a_row_that_passes_the_index_rules(self):
        result = self.new_adr("Pick a store")
        self.assertEqual(result.returncode, 0, result.stderr)
        today = date.today().isoformat()
        self.assertIn(f"| [0008](0008-pick-a-store.md) | Pick a store | Proposed | {today} |", self.repo.read("docs/adr/README.md"))
        record = self.repo.read("docs/adr/0008-pick-a-store.md")
        # Fill in the template, as an author would, so only the index rules are left to judge.
        template = TEMPLATE.read_text(encoding="utf-8").splitlines()[3:]
        body = "\n".join(line for line in record.splitlines() if line.startswith("#") or line not in template)
        self.repo.write("docs/adr/0008-pick-a-store.md", body + "\n")
        self.assertPasses(self.repo.check())

    def test_the_index_keeps_its_permissions(self):
        index = self.repo.root / "docs/adr/README.md"
        index.chmod(0o644)
        self.assertEqual(self.new_adr("Pick a store").returncode, 0)
        self.assertEqual(index.stat().st_mode & 0o777, 0o644)

    def test_it_handles_a_bar_and_a_slash_in_the_title(self):
        result = self.new_adr("Use A/B | C")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| Use A/B \\| C | Proposed |", self.repo.read("docs/adr/README.md"))
        self.assertTrue(self.repo.read("docs/adr/0008-use-a-b-c.md").startswith("# 0008. Use A/B | C\n"))
        self.assertNotIn("title differs", self.repo.check().stdout)

    def test_the_row_goes_at_the_end_of_the_table(self):
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md") + "\nText after the table.\n")
        self.assertEqual(self.new_adr("Pick a store").returncode, 0)
        lines = self.repo.read("docs/adr/README.md").splitlines()
        self.assertTrue(lines[lines.index("Text after the table.") - 2].startswith("| [0008]"))

    def test_an_index_table_in_a_code_example_is_left_alone(self):
        self.assert_example_left_alone("```markdown\n## Index\n\n| # | Decision | Status | Date |\n| --- | --- | --- | --- |\n"
                                       "| [0001](0001-x.md) | X | Accepted | 2026-01-01 |\n```\n")

    def test_a_fence_line_with_text_after_it_does_not_close_the_example(self):
        self.assert_example_left_alone("```\n```js\n## Index\n\n| # | Decision | Status | Date |\n```\n")

    def test_a_fence_of_the_other_character_does_not_close_the_example(self):
        self.assert_example_left_alone("~~~\n```\n## Index\n\n| # | Decision | Status | Date |\n~~~\n")

    def assert_example_left_alone(self, block):
        example = "## How\n\n" + block + "\n"
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md").replace("## Index\n", example + "## Index\n", 1))
        result = self.new_adr("Pick a store")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.repo.read("docs/adr/README.md")
        self.assertIn(example, text)
        self.assertTrue(text.rstrip("\n").endswith("| Pick a store | Proposed | " + date.today().isoformat() + " |"))

    def test_an_index_with_windows_line_endings_is_found(self):
        index = self.repo.root / "docs/adr/README.md"
        index.write_bytes(self.repo.read("docs/adr/README.md").replace("\n", "\r\n").encode("utf-8"))
        result = self.new_adr("Pick a store")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| [0008](0008-pick-a-store.md) |", self.repo.read("docs/adr/README.md"))

    def test_an_index_heading_with_trailing_space_is_found(self):
        self.repo.write("docs/adr/README.md", self.repo.read("docs/adr/README.md").replace("## Index\n", "## Index \n"))
        result = self.new_adr("Pick a store")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| [0008](0008-pick-a-store.md) |", self.repo.read("docs/adr/README.md"))

    def test_it_creates_nothing_when_the_index_table_is_missing(self):
        self.repo.write("docs/adr/README.md", "# Architecture Decision Records\n\nNo table.\n")
        result = self.new_adr("Pick a store")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("index table", result.stderr)
        self.assertFalse((self.repo.root / "docs/adr/0008-pick-a-store.md").exists())
        self.assertEqual(self.repo.read("docs/adr/README.md"), "# Architecture Decision Records\n\nNo table.\n")
        self.assertEqual(self.repo.git("status", "--porcelain"), " M docs/adr/README.md\n")


if __name__ == "__main__":
    unittest.main()
