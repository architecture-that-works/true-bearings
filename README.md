# true-bearings

## Purpose

Grounded solution architecture for AI platforms. Describe your use case and get fitting technologies, their pros and cons, and a drawn design, with a public source for every fact.

True Bearings is a tool for anyone and holds no personal opinions. This repository holds only the
code and general facts with their public sources. Real use cases and generated architectures stay
outside it.

[`CONTEXT.md`](CONTEXT.md) defines the terms, constraints, size limits and planned modules.
[`.out-of-scope.md`](.out-of-scope.md) lists what True Bearings will not do.

## Run it

The HTTP server below is the template's sample, not a True Bearings feature.

Install the dependencies, run every test, then start the server:

```bash
uv sync
pwsh -NoProfile -File .github/orchestrator/test.ps1
uv run python -m src.main
```

With the server running, open `http://localhost:8000` (the project page) and
`curl http://localhost:8000/healthz` (`ok`).

## How it works

| Path | Holds |
|---|---|
| `src/` | Application code: `src/main.py` (the template's sample server), `src/config.py` (typed settings from `.env`), `src/utils/` (generic `m_*.py` modules) |
| [`tests/README.md`](tests/README.md) | The map of what is tested where and how |
| [`docs/adr/`](docs/adr/ADR-000-template-architecture-decision.md) | This project's Architecture Decision Records — ADR-000 is the blank form; add ADR-001 onwards |
| [`CONTEXT.md`](CONTEXT.md) | This project's own glossary, Module Map and constraints — what the project *is* |
| [`.out-of-scope.md`](.out-of-scope.md) | The ledger of rejected and deferred concepts, each with its reason |
| [`TEMPLATE.md`](TEMPLATE.md) | The template's map of itself — the Module Map of the orchestrator's files and the constraints every project inherits; renewed by every template update |
| [`AGENTS.md`](AGENTS.md) | Standing instructions and skill index for AI agents |
| [`.agents/skills/README.md`](.agents/skills/README.md) | What a skill is and how one is loaded |

Issues become merged pull requests through the agentic orchestrator. How to set it up, run
it and take a newer template is in [the orchestrator guide](.github/orchestrator/README.md).

## Status

Just set up: no True Bearings feature exists yet. The sample server stays until the first feature
replaces `HelloHandler` in `src/main.py`.
