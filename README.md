# research-bots

Turn software videos and documentation into findings you can check, and get a short, explained list of what to explore next for your projects.

research-bots is a folder of plain Markdown procedures that an agent tool (Claude Code, Codex, or another) follows directly. There is no platform to run. It is being built one stage at a time; [GOALS.md](GOALS.md) lists the stages and which are built.

## Get started

You need an agent tool that can read files and run commands, and [pipx](https://pipx.pypa.io) to install the tools intake uses: [yt-transcript-cli](https://github.com/kirinmurphy/youtube-transcript-cli) for YouTube videos and [trafilatura](https://github.com/adbar/trafilatura) for web pages. The agent checks for each and asks before installing it.

1. Choose a storage folder for your content, outside this repository: a Git repository, a Google Drive or Dropbox folder synced to your computer, or a plain folder.
2. Open this repository (not the storage folder) in your agent tool and ask, for example: "Take in https://www.youtube.com/watch?v=VIDEO_ID". The first time, it asks for your storage folder and what your research subject covers, and remembers both.
3. Open `viewer.html` in your storage folder and choose the subject, `programming` for now, to read what was stored.
4. Ask to parse a stored source, for example: "Parse yt-VIDEO_ID into findings". The agent writes its claims, each with the exact words that make it, to the subject's folder for you to review.
5. Ask what to explore: "What should I explore next?" The agent matches the claims to the projects in your `subject.md`, checks the key facts online, and suggests up to five things to try, for you to choose or decline. The first time, it drafts a short profile of each project for you to correct. You can also ask in one go: "Take these in and tell me what to explore", followed by the addresses.
6. Before you act on a suggestion that still rests on guesses, ask for research, for example: "Research the jobs table idea". The agent agrees on one question with you, reads primary sources and your project, has a second reader check the answer, and shows you one page to decide from. This step is optional.

Your content stays in your storage folder; this repository holds only the workflow.

## Find your way around

- [AGENTS.md](AGENTS.md): the map of every action and folder, which the agent reads first
- [docs/workflow.html](docs/workflow.html): a one-page overview of how it works; open it in a browser
- [docs/development.md](docs/development.md): read before changing this repository
- [archive/v1/](archive/v1/README.md): the first version, a Python script; kept as a reference
