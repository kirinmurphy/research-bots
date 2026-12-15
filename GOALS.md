# Goals

What research-bots is for. Every folder and procedure here should serve these; when one does not, change it or remove it.

## What it does

Turn software videos and documentation into findings someone can check, and decide which topics are worth researching next.

It works in stages, each with its own numbered folder under `stages/`. A stage reads the previous stage's output and writes its own, and the owner reviews each output before the next stage uses it:

1. **Intake:** take in a source (a YouTube video's transcript, a web page's readable content, a document) and store it as a pinned tool produced it, never edited by an agent, with a record of where it came from and how. Built.
2. **Parsing:** pull claims, quotes and open questions out of a stored source. Not built yet.
3. **Ranking:** decide which topics to research next, against the owner's goals. Not built yet.
4. **Research:** dig into one topic and record what primary sources say. Not built yet.

## What matters

- **Plain files.** Procedures are Markdown files an agent reads; there is no platform to run or maintain.
- **Workflow apart from content.** The repository holds only the procedures, so anyone can reuse them; each person's sources and findings stay in their own storage folder.
- **Any agent tool or model.** Nothing depends on one vendor; low-cost models should be usable for bulk work.
- **Findings you can trust.** Claims stay apart from evidence, and every quote can be traced back to a stored source.
- **A person reviews each step.** Agents propose; the owner decides.
- **Understandable.** Each piece is added only when a real need calls for it, and the reason is written down.

## Not a priority

- Hosted services, dashboards, team sharing.
- Agents that run unattended without review.
