# Goals

What research-bots is for. Every folder and procedure here should serve these; when one does not, change it or remove it.

## What it does

Turn software videos and documentation into findings someone can check, and suggest what is worth exploring next for the owner's projects.

It works in stages, each with its own numbered folder under `stages/`. A stage reads the previous stage's output and writes its own, and each stage's contract says how its output is checked. The next stage uses only output that passed, or that the owner accepted:

1. **Intake:** take in a source (a YouTube video's transcript, a web page's readable content, a document) and store it as a pinned tool produced it, never edited by an agent, with a record of where it came from and how. A script checks each copy, and the owner decides about the ones that fail. Built.
2. **Parsing:** pull claims, quotes and open questions out of a stored source into one findings file. A script checks that every quote is found exactly once in the stored text, a fresh reader looks for claims that were missed, and the owner reviews the result. Built.
3. **Ranking:** match claims to the owner's projects, check the few facts that matter online, and suggest what to explore next, with the reason for each. Each run also records how it got there: what the sources say together, where they disagree, and what became of every claim. The owner chooses. Built.
4. **Research:** answer one open question about a recommendation the owner chose, and record what primary sources say. Ranking only asks whether a few facts are still true. A second reader tries to prove the answer wrong, and the owner decides whether to go ahead. Built.

A source is taken in and checked once, and every research subject can use it. Findings, and what is built on them, belong to one subject, such as programming, because what a subject covers decides which claims are taken. Each subject has its own folder in the storage folder, with a subject file that says what it covers, what the owner cares about and what to skip. The owner adds a subject by asking for it, and names one in a request to parse, rank or research when there are several.

## What matters

- **Plain files.** Procedures are Markdown files an agent reads; there is no platform to run or maintain.
- **Workflow apart from content.** The repository holds only the procedures, so anyone can reuse them; each person's sources and findings stay in their own storage folder. What fits only one research subject goes in that subject's file, never in a procedure.
- **Any agent tool or model.** Nothing depends on one vendor; low-cost models should be usable for bulk work.
- **Findings you can trust.** Claims stay apart from evidence, and every quote can be traced back to a stored source.
- **A person decides.** A script checks what a script can; the owner decides about whatever fails, and reviews what needs judgment.
- **Understandable.** Each piece is added only when a real need calls for it, and the reason is written down.

## Not a priority

- Hosted services, dashboards, team sharing.
- Agents that run unattended without review.
