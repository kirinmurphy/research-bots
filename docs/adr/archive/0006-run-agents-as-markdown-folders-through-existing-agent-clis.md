# 0006. Run agents as Markdown folders through existing agent CLIs

- Status: Superseded by [0008](../0008-restart-as-plain-folders-built-one-stage-at-a-time.md)
- Date: 2026-12-10
- Supersedes: [0002](https://github.com/kirinmurphy/codethings-research/blob/main/docs/adr/0002-isolate-the-agent-framework-behind-a-project-owned-layer.md), [0003](https://github.com/kirinmurphy/codethings-research/blob/main/docs/adr/0003-keep-agent-instructions-in-markdown-files.md), [0004](https://github.com/kirinmurphy/codethings-research/blob/main/docs/adr/0004-share-one-provider-connection-and-name-models-by-use-case.md), [0005](https://github.com/kirinmurphy/codethings-research/blob/main/docs/adr/0005-keep-agent-traces-in-local-storage.md)

## Context

The first design ran a Knowledge Researcher in Mastra, a TypeScript agent framework. To keep Mastra replaceable it needed a layer the project owned, plus provider keys, model-router checks, trace storage, and Studio (ADRs 0002 to 0005). That is a lot of machinery for a project whose real work is turning video transcripts into findings that can be checked. It also meant paying per token through provider API keys, even though agent CLIs that are already signed in (Claude Code, Codex) can run a prompt headlessly.

## Options considered

- **Keep Mastra**: Studio and tracing come built in, but it brings a TypeScript app, provider keys, and a framework to track
- **Another agent framework or SDK**: the same weight with a different API
- **Markdown agent folders run by a small script through existing agent CLIs**: almost no runtime code; the tool and the model are just settings

## Decision

- Each agent is a folder: `agents/<name>/AGENTS.md`, plus `agents/RULES.md` with the evidence rules every agent follows.
- `bin/research` is a single Python file that uses only the standard library and runs on Python 3.9. It builds each prompt from the rules, the agent's instructions, and the input. It runs the chosen CLI and writes every output file itself.
- Agents are given everything as text and are not expected to read or write files; the script does all file handling. How far each runner enforces this differs: the `claude` runner turns tools off, while the `codex` runner's read-only sandbox blocks writes but can still let the agent read files it can reach. A runner that must not read local files needs its tools turned off.
- `runners.json` holds one command template per runner (`claude`, `codex`) and a model per agent. It is the only place anything specific to one harness may live. Choose a runner with `--runner` or `RUNNER`.
- Every findings file records the runner and model that wrote it.
- The script checks quotes against the transcript, because an agent can't be trusted to quote exactly.
- Mastra is set aside for now, not ruled out.

## Consequences

- Switching tool or model is a config change. A new tool needs only a command that reads a prompt on stdin and prints the answer.
- Instruction edits take effect on the next run; nothing needs restarting.
- Runs use the subscriptions of signed-in CLIs instead of provider API keys.
- There is no Studio or trace store. The findings files and their runner/model record are the audit trail.
- Tests use a fake agent and a fake transcript tool, so they need no model or network.
- Multi-agent coordination, memory, or long-running workflows would have to be built in the script or would bring a framework back. Either is a new ADR.
- Parts of ADRs 0002 to 0005 still hold in a new form: instructions live in Markdown files (0003); nothing harness-specific leaks out of one place (`runners.json` now plays the role `src/mastra/` played in 0002); and findings files stay on the local machine (0005).
- Unlike 0005, prompts and responses do not stay local: each runner sends them to its model provider (Anthropic for `claude`, OpenAI for `codex`), under that provider's data terms.

## Links

- Session "Lightweight agent orchestration options" (2026-12-10), branch `folder-agents-research`
- `README.md` and `AGENTS.md` on that branch
