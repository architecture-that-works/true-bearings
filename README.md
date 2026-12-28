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

Then ask for designs for a use case:

```bash
uv run bearings plan docs/examples/data-science-laptop.yaml
```

A use case is a small YAML file:

| Field | Required | Content |
|---|---|---|
| `question` | yes | What you want to know |
| `kind` | yes | The `kind` of a pattern in `catalog/patterns/` |
| `runs_on` | yes | Where it may run: one or more of `laptop`, `on-premises` and `cloud` |
| `have`, `prefer` | no | Ids of technologies that you already have, or would rather use |

`bearings plan` prints at most three designs, those with the fewest technologies and the least effort to
run first, and says when designs are equal. For each design it prints the pro and con of every
technology with their sources, the optional capabilities that are covered or still open, and the
connections that the catalog does not confirm. It names each technology you have or prefer that provides
a needed capability but cannot run where you asked, and what to change to use it. When nothing fits, it
says why. A mistake in the file gives a message and exit code 1. Keep the file of a real situation
outside this repository.

## How it works

| Path | Holds |
|---|---|
| `src/` | Application code: `src/main.py` (the `bearings` command line), `src/catalog/` (reads and checks the catalog), `src/plan/` (turns a use case into designs), `src/config.py` (typed settings from `.env`), `src/utils/` (generic `m_*.py` modules) |
| [`catalog/`](catalog/README.md) | The facts: technologies, capabilities and patterns with their sources, and the format they follow |
| `docs/examples/` | General example use cases for `bearings plan` |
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

The catalog, its check and the suggested designs exist. True Bearings does not draw a design yet.
