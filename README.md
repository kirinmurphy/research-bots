# research-bots

Turn software videos and documentation into findings you can check, and get a short, explained list of what to explore next for your projects.

research-bots is a folder of plain Markdown procedures that an agent tool (Claude Code, Codex, or another) follows directly. There is no platform to run. It is being built one stage at a time; [GOALS.md](GOALS.md) lists the stages and which are built.

## Get started

You need an agent tool that can read files and run commands, and [pipx](https://pipx.pypa.io) to install the tools intake uses: [yt-transcript-cli](https://github.com/kirinmurphy/youtube-transcript-cli) for YouTube videos and [trafilatura](https://github.com/adbar/trafilatura) for web pages. The agent checks for each and asks before installing it.

1. Choose a storage folder for your content, outside this repository: a Git repository, a Google Drive or Dropbox folder synced to your computer, or a plain folder.
2. Open this repository (not the storage folder) in your agent tool and ask, for example: "Take in https://www.youtube.com/watch?v=VIDEO_ID". The first time, it asks for your storage folder, and remembers it.
3. Open `viewer.html` in your storage folder. It shows what was stored and what waits for you. As you go on, it also links each source to its claims, the ideas they led to, the research and what you decided.
4. Ask for the next step in your own words:

   | Ask | You get |
   | --- | --- |
   | "Parse yt-VIDEO_ID into findings" | The source's claims, each with the exact words that make it. The first time, it asks what your research subject covers |
   | "What should I explore next?" | Up to five recommendations for your projects, for you to choose or decline. The first time, it drafts a short profile of each project for you to correct |
   | "Take these in and tell me what to explore", then the addresses | All of the above in one go |
   | "Research the jobs table idea" | A one-page answer to one open question, to decide from. Optional, for when a recommendation still rests on guesses |

[GOALS.md](GOALS.md) says what happens in each stage and how its result is checked.

To research another field, ask "Add a subject for home energy". Your subjects share every source you take in, and each keeps its own findings. Once you have several, say which one you mean, as in "Parse yt-VIDEO_ID for home energy".

Your content stays in your storage folder; this repository holds only the workflow.

## Words used here

| Word | Meaning |
| --- | --- |
| Subject | A field you research, such as programming. Its `subject.md` says what it covers, what to skip, what you care about and which projects are yours. Subjects share sources, not findings |
| Source | One video, web page, document or pasted text |
| Copy | A source as it was stored on one day. Taking the source in again makes a second copy |
| Record | `source.md`, beside each copy: where it came from, when and how |
| Claim | One thing a source says, with the exact words that say it. It may be wrong: parsing records it and does not judge it |
| Findings | All the claims taken from one copy for one subject, in one file |
| Fresh reader | An agent that checks work without having seen how it was made. In research it is called the second reader |
| Profile | A page about one of your projects: its goals, open work and past decisions, which ranking compares claims with |
| Topic | A decision worth thinking about that claims from one or more sources bear on, such as whether to add a job queue |
| Recommendation | One idea to explore for one project, with its reason and first step. Stored research answers name it on their `Suggestion` line |
| Shortlist | The page one ranking run writes: its recommendations in order, quick checks, and what it left out or found already decided |
| Reasoning file | How one ranking run got to its shortlist: what the sources say together, where every claim went, how the ideas compare and what moved since the last run |
| Disagreement | Claims in two sources that cannot both be followed, or cannot both be true, as they are stated. Every idea it affects says so |
| Answer | The page research writes about one question |

## Find your way around

- [AGENTS.md](AGENTS.md): the map of every action and folder, which the agent reads first
- [docs/workflow.html](docs/workflow.html): a one-page overview of how it works; open it in a browser
- [docs/development.md](docs/development.md): read before changing this repository
