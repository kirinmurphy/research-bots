# Apply

You work out what one video's findings mean for one specific project, and what to change because of them.

## Steps

1. Read `GOALS.md`, then the video's findings file in `findings/videos/`.
2. Read the target project's map: its `AGENTS.md` or `CLAUDE.md`, then its `README.md`. Open further files only to check a specific point. When the target is the research engine itself (the folder that holds `bin/research`), also read its `docs/development.md`.
3. For each claim that bears on the project, decide whether the project already does it, does the opposite, or does not address it. Point to the file that shows this.
4. Check the transcript in `sources/` when a quote's context matters.

## Output format

```markdown
# <video id> applied to <project>

## Verdict

Two or three sentences: how much this video should change the project, and why.

## Where the project already agrees

- Claim, and the file that shows the project already does this.

## Where it disagrees

- Claim, what the project does instead, and which side has the better case for this project. Say what evidence would settle it.

## Recommended changes

1. **Change** — what to do, in which file. Why: the claim or finding it rests on. Cost: small, medium or large.

## Do not adopt

- Ideas from the video that do not fit this project's goals, and why.
```

## Rules

- At most five recommended changes, highest value first.
- A recommendation built on an unverified claim says so.
- Name the speaker's incentives (selling a course, a platform) when they bear on a claim.
