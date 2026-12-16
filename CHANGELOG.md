# Changelog

Notable changes to this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project has no versioned releases yet, so everything sits under Unreleased; when a release is cut, its entries move under a dated version heading.

Each entry says what changed for someone using or developing the project, in one line, and links the pull request or ADR when there is one.

## [Unreleased]

### Added

- A root map (`AGENTS.md`) and product goals (`GOALS.md`) that an agent tool follows directly, and an `intake/` procedure that stores YouTube transcripts, web pages, documents and pasted text unchanged in a storage folder outside the repository ([ADR 0008](docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).
- Stages are numbered folders under `stages/` (intake is `stages/01-intake/`), each with an Inputs / Process / Outputs contract and a `references/` folder; content is stored per stage in the storage folder (`<storage>/01-intake/`) ([ADR 0009](docs/adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md)).
- A `setup/` procedure that finds the storage folder in `~/.config/research-bots/settings.yml`, and asks for it the first time ([ADR 0009](docs/adr/0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md)).
- Intake records which commit of the procedure took each source in, and checks for `yt-transcript-cli` and asks before installing it.
- Intake stores a web page as its readable content (`page.md`, extracted by trafilatura 2.4.0 from a page `curl` saved, with no network access) ([ADR 0010](docs/adr/0010-store-web-pages-as-extracted-content-with-a-pinned-offline-tool.md)), and keeps the HTML beside it as a backup, because extraction can drop code examples ([ADR 0011](docs/adr/0011-keep-a-web-page-s-html-beside-its-extracted-content.md)).
- Intake looks up a YouTube video's title, and suggests what to try when YouTube blocks the connection.
- Intake builds `viewer.html` in the storage folder: one offline page for reading every stored source, with a web page's text and original side by side and possible gaps marked ([ADR 0012](docs/adr/0012-add-a-script-that-builds-a-page-for-reviewing-sources.md)).
- Taking a source in again keeps the earlier files: new ones get the date in their names.
- First public release of the engine, separated from its author's research ([ADR 0007](docs/adr/archive/0007-separate-the-engine-from-the-research-workspace.md)). Earlier history and decision records 0001–0005 stay in [codethings-research](https://github.com/kirinmurphy/codethings-research).
- `research init`, `research where`, `--workspace`, `RESEARCH_WORKSPACE`, and per-file workspace overrides of `runners.json` and `agents/`.
- A GitHub Actions workflow that runs the tests on every pull request.

### Changed

- The v1 engine (`bin/research`, `agents/`, `runners.json`, templates, examples, tests) moved unchanged to `archive/v1/`, where it still runs; a `research` link on `PATH` must point to `archive/v1/bin/research` ([ADR 0008](docs/adr/0008-restart-as-plain-folders-built-one-stage-at-a-time.md)).
- ADRs 0006 and 0007 are superseded by 0008 and moved to `docs/adr/archive/` with their numbers kept.
- The CI workflow now runs the archived v1 tests from `archive/v1/tests`, keeping the `test (3.9)` and `test (3.13)` checks that main requires.
