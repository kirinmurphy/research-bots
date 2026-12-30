# 0030. Record how each ranking run reached its list and check it with a script

- Status: Accepted
- Date: 2026-12-30
- Amends: [0020](0020-suggest-what-to-explore-from-every-checked-claim-and-let-the-owner-choose.md) (what a run writes, and who checks it before the owner)

## Context

A ranking run wrote only its conclusions. In December 2026 the owner said that they could not see the logic behind them, how ideas had moved between runs, or where sources contradict each other. The newest shortlist had read 312 claims and named 72; nothing said whether the other 240 were judged useless or overlooked.

Opposing claims had also been used in different places without the conflict showing. One shortlist suggested turning repeated review findings into automatic checks, from sources that keep adding rules, and a quick check to look for outdated instructions, from sources that prune them. Neither named the other.

[0008](0008-restart-as-plain-folders-built-one-stage-at-a-time.md) allows a script only where a procedure cannot meet a need. An agent cannot be trusted to account for several hundred claims by eye.

## Options considered

Where the reasoning goes:

- **More sections in the shortlist**: one file, but several hundred claim numbers would bury an overview meant to be read in a few minutes.
- **A stage of its own before ranking**: every findings file would be read twice, and stages renumbered.
- **A second file from the same run, with the same name (chosen)**.

How a disagreement is settled:

- **The newer source wins**: simple, but two opinions a month apart are still two opinions.
- **One of three labels (chosen)**: `depends` when both sides hold under different conditions, `superseded` when the same speaker or the thing described has changed, and `unresolved` otherwise.

How candidates are compared:

- **A score**: turned down in 0020, because it hides the judgment it rests on.
- **A few fixed words for effect, evidence and cost, each with the fact behind it (chosen)**.

## Decision

- Each run writes `03-ranking/reasoning/<name>.md` beside its shortlist: what the sources say together, their disagreements, a place for every claim, how the candidates compare, what moved since the last run and why, and which sources were read.
- Every entry a disagreement affects names it, with the entries on its other side.
- Every suggestion has a type: a tool to try, a practice to change or an experiment to run. The type never affects the order.
- `check_reasoning.py` checks the file before the shortlist is written and both files after. It proves that nothing recorded was left unlinked. It cannot find a disagreement nobody wrote down, or a claim in the wrong place, and says so.
- The script prints its result and stores none, because a shortlist is written only after the first check passes and reported only after the second.
- The cause of each move comes from a fixed list that includes "judged again", for a change with nothing new behind it.

Two choices in 0020 stay as they are. Topics are still grouped again on every run, so their numbers mean something only within one. The agent, not a script, still compares each quote it copies with the findings file.

## Consequences

- A run takes longer, because every claim gets a place. Claims that lead nowhere are grouped under a few shared reasons to limit this.
- A complete file can be taken for a correct one. The check's message and the review page both say that placement is a judgment.
- Runs from before this have no reasoning file, and none is written for them: inventing it later would mislead.
- The format of claims, findings files and recommendation files is now read by a script as well, so a change to one changes `_tools/records/` too.

## Links

- `stages/03-ranking/references/reasoning.md`: the format, the labels and the check
- `_tools/records/ranking.py`: reads the files, for the check and the review page
- [0031](0031-show-every-stage-on-the-review-page-and-work-out-its-links-when-it-is-built.md): shows the reasoning to the owner
