# 0021. Answer one question about a chosen suggestion from primary sources

- Status: Accepted; amended by [0025](0025-keep-rules-that-several-stages-follow-in-a-shared-folder.md)
- Date: 2026-12-28
- Amends: [0009](0009-shape-stages-as-numbered-folders-with-input-process-and-output-contracts.md) (a stage writes only in its own subfolder of the storage folder)

## Context

A suggestion the owner chooses can still rest on guesses. Ranking checks only whether a few facts are true, and marks the steps the agent added without requiring anyone to check them. Parsing leaves open whether a claim is true ([0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md)). Stage 04 has to settle both without becoming a chore between choosing an idea and trying it.

## Options considered

What starts research:

- **Any question the owner types**: flexible, but nothing says what would be done with the answer, and nothing has shown a need for it.
- **One suggestion (chosen)**: its file already says what was guessed, what it costs and what the first step is. Asking for research on an idea that was only suggested counts as choosing it.

What happens to the sources:

- **Store each page through intake**: survives a page that changes, but every page would need intake's checks for one quote.
- **Link it, with a short exact quote and the date it was read (chosen)**.

How the answer is checked:

- **The owner alone**: has to open every link to find a wrong quote.
- **A second reader, then the owner (chosen)**: an agent with none of the research conversation reopens every link and looks for evidence against the answer.

When reading stops:

- **No limit, or asking for more along the way**: thorough, but the cost is unknown when the owner agrees to it.
- **Every part answered, or 12 web pages (chosen)**: the owner can raise it before reading starts or when they see the answer.

Whether to run anything:

- **Small experiments in a temporary folder**: would settle some open parts, but the first step already tests the idea.
- **Reading only (chosen)**.

## Decision

- Stage 04 writes one answer file for each run, in `04-research/answers/` in the subject folder. Its status line lets another session continue a run that stopped.
- The owner agrees on one question and its parts before any web page is opened, and decides on the answer at the end. Research is optional.
- Every line of evidence is labelled as documented, seen in the project, worked out by the agent, or not found.
- The second reader takes at most two passes until the owner changes something. It writes its points in the answer file, so the owner sees them on the page they decide from.
- The owner's decision goes in the suggestion's file as well. Ranking owns that file, so its contract holds the steps, and research follows them. This is the only way research writes outside its own subfolder.
- Two more differences from [ICM's guidance](https://github.com/RinDig/icm-architect/blob/main/references/core.md): an answer gets two checks, as in [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md), and a run that reads up to 12 web pages exceeds the 8,000 tokens advised for a step. The step is the reading, and splitting it between agents would hide from each what the others found.

## Consequences

- A linked page can change or go. The quote and the date show what it said.
- The page limit is a guess until it has been used on real choices.
- A suggestion can have two versions of its first step. The one in the answer that its History names is the one that counts, until ranking suggests the idea again or rewrites the step.
- Both agents may share a blind spot, so an answer that passed is still only a reason to try the first step.
- An answer that contradicts a claim leaves the findings as they are, so a later shortlist can repeat the claim.

## Links

- `stages/04-research/CONTEXT.md`: the contract
- `stages/04-research/references/`: the answer file, and the second reader's contract
- `stages/03-ranking/references/choices.md` (What research led to): how a decision reaches the suggestion's file
