# true-bearings

## Purpose

Grounded solution architecture for AI platforms. Describe your use case and get fitting technologies, their pros and cons, and a drawn design, with a public source for every fact.

True Bearings is a tool for anyone and holds no personal opinions. This repository holds only the
code and general facts with their public sources. Real use cases and generated architectures stay
outside it.

[`CONTEXT.md`](CONTEXT.md) defines the terms, constraints, size limits and planned modules.
[`.out-of-scope.md`](.out-of-scope.md) lists what True Bearings will not do.

## Run it

Install the dependencies, run every test, then check the catalog:

```bash
uv sync
pwsh -NoProfile -File .github/orchestrator/test.ps1
uv run bearings check
```

`bearings check` prints the number of technologies, capabilities and patterns. When the catalog has a
mistake, it prints one line per problem (the file, the field and what is wrong) and exits with 1.
It reads [`catalog/`](catalog/README.md); set `CATALOG_DIR` in the environment or in `.env` to check
another folder.

## How it works

| Path | Holds |
|---|---|
| `src/` | Application code: `src/main.py` (the `bearings` command line), `src/catalog/` (reads and checks the catalog), `src/config.py` (typed settings from `.env`), `src/utils/` (generic `m_*.py` modules) |
| [`catalog/`](catalog/README.md) | The facts: technologies, capabilities and patterns with their sources, and the format they follow |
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

The catalog and its check exist. True Bearings does not make a design yet.
