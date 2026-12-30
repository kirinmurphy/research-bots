# Changelog

Notable changes to this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project has no versioned releases yet, so everything sits under Unreleased; when a release is cut, its entries move under a dated version heading.

Each entry says what changed for someone using or developing the project, in one line, and links the pull request or ADR when there is one.

## [Unreleased]

### Added

- You can have several research subjects. Ask to add one, and it gets its own folder and `subject.md` in your storage folder; name the subject in a request when you have more than one, or the agent asks which you mean ([ADR 0027](docs/adr/0027-choose-the-subject-from-the-request-and-the-storage-folder.md)).
- Intake can list a playlist or channel with `yt-dlp`, leave out the videos you already have, and take the ones you ask for. It needs `yt-dlp` only for that, and asks before installing it ([PR 21](https://github.com/kirinmurphy/research-bots/pull/21)).
- You can ask for research on one suggestion before you act on it. A research stage (`stages/04-research/`) agrees on a question with you, reads primary sources and your project, and writes a one-page answer with a quote and a link behind each fact. A second reader tries to prove it wrong, then you go ahead, change something or drop the idea ([ADR 0021](docs/adr/0021-answer-one-question-about-a-chosen-suggestion-from-primary-sources.md)).
- You can ask what to explore next, alone or in the same request as a batch of sources. A ranking stage (`stages/03-ranking/`) matches your findings to a short profile of each project in `subject.md`, checks the key facts online, and suggests up to five things to explore with the reason for each. You choose or decline, and later runs remember ([ADR 0020](docs/adr/0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md)).
- You can name several sources in one request, to take in, parse or both. Each gets every check, one that fails does not stop the others, and you get one report at the end ([PR 16](https://github.com/kirinmurphy/research-bots/pull/16)).
- The subject file has a `## Projects` section for the projects you want to apply findings to. Ranking reads it; add it by hand to a `subject.md` you already have ([PR 16](https://github.com/kirinmurphy/research-bots/pull/16)).
- Parsing has a fresh reader, a subagent or new session that did not parse the source, look for claims the findings missed or overstated, before you review them. It takes up to three passes and records every suggestion and its answer in a `check.md` beside the findings; you can also ask for it on findings you already have ([ADR 0019](docs/adr/0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md)).
- A parsing stage (`stages/02-parsing/`) that turns one stored source into a findings file of claims, each with the source's exact words as its quote, and a script that checks every quote is found once in the stored text ([ADR 0016](docs/adr/0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md), [#7](https://github.com/kirinmurphy/research-bots/pull/7)).
- A root map (`AGENTS.md`) and product goals (`GOALS.md`) that an agent tool follows directly, and an `intake/` procedure that stores YouTube transcripts, web pages, documents and pasted text unchanged in a storage folder outside the repository ([ADR 0008](docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).
- Stages are numbered folders under `stages/` (intake is `stages/01-intake/`), each with an Inputs / Process / Outputs / Check contract and a `references/` folder; content is stored per stage in the storage folder (`<storage>/01-intake/`) ([ADR 0009](docs/adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md)).
- A `setup/` procedure that finds the storage folder in `~/.config/research-bots/settings.yml`, and asks for it the first time ([ADR 0009](docs/adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md)).
- Intake records which commit of the procedure took each source in, and checks for `yt-transcript-cli` and asks before installing it.
- Intake stores a web page as its readable content (`page.md`, extracted by trafilatura 2.4.0 from a page `curl` saved, with no network access) ([ADR 0010](docs/adr/0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md)), and keeps the HTML beside it as a backup, because extraction can drop code examples ([ADR 0011](docs/adr/0011-keep-a-web-page-s-html-beside-its-extracted-content.md)).
- Intake looks up a YouTube video's title, and suggests what to try when YouTube blocks the connection.
- Intake builds `viewer.html` in the storage folder: one offline page for reading every stored source, with a web page's text and original side by side ([ADR 0012](docs/adr/0012-add-a-script-that-builds-a-page-for-reviewing-sources.md)).
- Intake checks each source with a script as it is stored, and writes the result and anything lost to `check.md` beside it. A copy that fails waits in `failed/` until the owner accepts it, tries again or deletes it, and every intake report ends by naming the copies still there ([ADR 0013](docs/adr/0013-check-each-source-with-a-script-before-it-counts-as-stored.md)).
- First public release of the engine, separated from its author's research ([ADR 0007](docs/adr/archive/0007-separate-the-engine-from-the-research-workspace.md)). Earlier history and decision records 0001–0005 stay in [codethings-research](https://github.com/kirinmurphy/codethings-research).
- `research init`, `research where`, `--workspace`, `RESEARCH_WORKSPACE`, and per-file workspace overrides of `runners.json` and `agents/`.
- A GitHub Actions workflow that runs the tests on every pull request.
- Ruff checks the Python for common mistakes, on every pull request and with the command in `docs/development.md` ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
- `docs/workflow.html`: a one-page overview, opened in a browser, of how research-bots works and what is built, for someone deciding whether to use it.
- Every pull request is checked for stage structure, working links, a changelog line and sound decision records, with the same command locally (`python3 scripts/check_repo.py`); a commit message line with a reason skips a rule that does not apply ([ADR 0015](docs/adr/0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md)).

### Changed

- Before saving a claim, the parsing agent rereads it against its own quotes, then adds a quote, narrows the claim or drops it. In the first seven sources checked, 30% of first-draft claims said more than their quotes ([PR 23](https://github.com/kirinmurphy/research-bots/pull/23)).
- The check for missed claims ends in `fail` only when its last pass still added or dropped a claim. When that pass only corrected claims, it ends in `pass` and names them. A script now writes the check file, apart from what the fresh readers write ([ADR 0026](docs/adr/0026-keep-the-coverage-check-s-file-with-a-script-and-fail-it-only-for-a-late-claim.md)).
- The README shows what to ask for instead of describing each stage, and explains the words the procedures use. `docs/icm.md` lists where this repository differs from ICM on purpose ([PR 20](https://github.com/kirinmurphy/research-bots/pull/20)).
- An ordinary run reads fewer rules: about 30% fewer for parsing and research, and 10% fewer for intake. Ranking reads about the same. Rules several stages follow are in `stages/_shared/`, and rare cases and recording a choice have their own files ([ADR 0025](docs/adr/0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md)).
- Scripts now write both indexes: intake's from the stored records, parsing's from the findings file. Before, the agent edited them by hand. A row whose source folder is gone is kept, and you are asked about it ([ADR 0024](docs/adr/0024-have-scripts-keep-the-indexes-and-read-the-records.md)).
- Each stage's contract is now `CONTEXT.md` instead of `AGENTS.md`, as in other ICM projects; `AGENTS.md` is still the root map and the setup procedure. Update anything of your own that points to `stages/<stage>/AGENTS.md` ([ADR 0022](docs/adr/0022-name-each-stage-s-contract-context-md.md)).
- Findings can be used for ranking as soon as their quotes pass the check, before you review them. When you reject findings, their index row is marked ` (rejected)` and ranking skips them ([ADR 0020](docs/adr/0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md)).
- Parsing writes "a speaker" when a transcript does not make clear who is talking, instead of guessing a name ([PR 16](https://github.com/kirinmurphy/research-bots/pull/16)).
- The review page is one `viewer.html` at the top of the storage folder. It opens on a list of your research subjects, and choosing one shows its sources. A new page can be read only by your own account on the computer; a rebuild keeps the permissions it has. A `viewer.html` left in a subject's folder is no longer updated and still holds full copies of your sources, so delete it once the new page is built ([ADR 0018](docs/adr/0018-build-one-review-page-for-all-subjects.md)).
- Sources and findings are stored per research subject, in `<storage>/programming/` for now, instead of directly in the storage folder. If you have earlier content, move `01-intake/` and `02-parsing/` into `programming/` by hand; the procedures do not look for them in the old place ([ADR 0017](docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md)).
- Parsing takes the claims that fall within the subject's own `subject.md`, and leaves out what it says to skip, instead of a fixed rule about building software; setup asks for that file the first time. It takes the source's advice as well as its facts ([ADR 0017](docs/adr/0017-keep-each-research-subject-in-its-own-folder-in-storage.md)).
- `scripts/new-adr.sh` also adds the record's row to the ADR index ([ADR 0015](docs/adr/0015-check-the-repository-s-own-conventions-with-a-script-on-every-pull-request.md)).
- The root map tells an agent to read `docs/development.md` before planning or making a change to the repository, and that guide has it use the ICM architect skill, when available, for new stages, new top-level folders and moves across folder boundaries.
- The review page builder moved from `stages/01-intake/viewer/` to `_tools/viewer/`, so every stage can use it, and no longer compares the index with the stored sources ([ADR 0014](docs/adr/0014-keep-scripts-that-several-stages-use-in-tools.md)).
- The owner reviews only the sources that fail intake's check, instead of every stored source ([ADR 0013](docs/adr/0013-check-each-source-with-a-script-before-it-counts-as-stored.md)).
- The review page shows each copy's check result in place of guessed gaps ([ADR 0013](docs/adr/0013-check-each-source-with-a-script-before-it-counts-as-stored.md)).
- A source taken in again gets its own folder and index row, linked to the earlier copy, instead of dated files in the same folder ([ADR 0013](docs/adr/0013-check-each-source-with-a-script-before-it-counts-as-stored.md)).
- Intake never deletes a stored file without the owner's yes; before, it deleted an almost empty page without asking ([ADR 0013](docs/adr/0013-check-each-source-with-a-script-before-it-counts-as-stored.md)).
- ADRs 0006 and 0007 are superseded by 0008 and moved to `docs/adr/archive/` with their numbers kept.

### Removed

- The first version, `archive/v1/`, and its `research` command. It stays readable in [the last commit that held it](https://github.com/kirinmurphy/research-bots/tree/ffe2e63/archive/v1) ([ADR 0023](docs/adr/0023-remove-the-archived-first-version-from-the-repository.md)).

### Fixed

- Intake says how to run the transcript tool, and read its version, in a sandbox that hides certificate files or blocks `pipx`'s log ([PR 21](https://github.com/kirinmurphy/research-bots/pull/21)).
- When a fresh reader has written nothing after a few minutes, you may be asked to look for a permission request it is waiting on ([PR 21](https://github.com/kirinmurphy/research-bots/pull/21)).
- The quote check exits with 2 when it could not run, such as for a mistyped path, as intake's checks do. Before, it exited with 1, which tells the agent to correct the findings ([PR 20](https://github.com/kirinmurphy/research-bots/pull/20)).
- Intake takes in a YouTube video whose id starts with a hyphen. Before, the transcript command in the procedure read such an id as an option and failed ([PR 16](https://github.com/kirinmurphy/research-bots/pull/16)).
- A `sources/` or `failed/` folder that cannot be read no longer stops the review page: the page and the script's output name it, and the page does not count it as empty ([ADR 0018](docs/adr/0018-build-one-review-page-for-all-subjects.md)).
- The review page names a stored copy it cannot look at, such as one inside a `sources/` folder that can be listed but not entered. Before, the build stopped on Python 3.9 and left the copy off the page without a word on newer Pythons.
- The source check no longer reports a source as failed when it was given an unknown home folder (`~name`) or its output was closed ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
- The source check no longer slows to a crawl on a page with thousands of unclosed and stray tags ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
- A review page build that fails partway keeps the earlier page instead of cutting it short ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
- The review page shows the text the record names when its accents are spelled differently on disk, instead of another file from the folder ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
- One file that cannot be read no longer stops the review page: the rest is built, and the page and the script's output name the file, `INDEX.md` included ([PR 6](https://github.com/kirinmurphy/research-bots/pull/6)).
