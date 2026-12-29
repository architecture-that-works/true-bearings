# CONTEXT.md

This project's own map: its constraints, glossary, bounded contexts, Module Map and Issue-Type
Index. Project-owned. The template's map of itself, and the constraints every project inherits,
are in `TEMPLATE.md` under the same headings.

---

## Architectural Constraints

This project's own constraints. The inherited ones are in `TEMPLATE.md` § Architectural
Constraints.

- **Open, sourced facts only** — the repository holds only code and general facts, each fact with a source. Real use cases and generated architectures stay outside it.
- **No personal judgement about a technology** — nowhere on GitHub: not in the repository, its documentation or test data, and not in issues, pull requests, comments or commit messages.
- **Command output is never committed** — this covers everything the commands produce.
- **Nothing for personal views** — no feature, field or file holds them.
- **Same input, same answer** — the same input always gives the same answer.
- **No model call in the code** — the application code never calls an AI model. The inherited Claude-first AI constraint covers the engine of the development stages, not the application.
- **One purpose per module** — a module that needs a second purpose is split.
- **Size limits** — at most 1,200 lines of our own code at the demo (the first version that answers the data science questions with a drawn document), at most 1,500 at the freeze of version 0.1, and never more lines of tests than of code. Every line of the project's own Python files counts, blank lines and comments included, with source and tests counted separately. Lines the template brought do not count; lines the project adds or rewrites do.

## Glossary

| Term | Definition | Disambiguation |
|------|------------|----------------|
| **Capability** | Something an AI platform must be able to do, described in three levels from broad to specific. Only the lowest level is realized by a technology. | Not a technology: it says what is needed, not what provides it. |
| **Technology** | A product, service or library that realizes one or more lowest-level capabilities. | Not a capability or a pattern. |
| **Pattern** | A reusable, named way to combine capabilities to solve a recurring problem. | Not a design, which answers one use case. |
| **Use case** | The user's description of what they need, including their priorities; the input of True Bearings. | Not a general fact, so a real one stays outside the repository. |
| **Design** | The solution architecture True Bearings produces for one use case; its output. | Not a pattern, which is reusable. |
| **Priority** | A quality that matters for the use case, such as cost, latency or data protection, which the user puts in order of importance and the design follows. | Not a rating of a technology, and not the priority of an issue on the board. |
| **Source** | A public page that anyone can check and that supports a fact. | Not source code. |

## Bounded Contexts

| Context | Owns | Does Not Own |
|---------|------|--------------|
| `src/` | Application logic, config, utilities | Developer tooling |
| `src/utils/` | Generic transferable modules (`m_*.py`) | Project-specific logic |
| `catalog/` | The facts: capabilities, technologies and patterns, with their sources | Code; how a design is chosen |
| `docs/adr/` | This project's own Architecture Decision Records (MADR); ADR-000 is the blank form; this project's ADRs start at ADR-001 | Live documentation |

## Module Map

Navigation index for agents — how to use it is the Context Protocol in `AGENTS.md`. A row names its paths and each file's purpose, never a function — the rule and its check are in `TEMPLATE.md` § Module Map. A new top-level `src/<domain>/` adds a row here in the same PR.

| Module | Path | Bounded Context | Purpose |
|---|---|---|---|
| main | `src/main.py` | `src/` | the `bearings` command line: arguments, output and exit codes |
| config | `src/config.py` | `src/` | reads the settings from `.env` |
| catalog | `src/catalog/` | `src/` | `src/catalog/model.py` — the shape of each kind of file, of the whole catalog and of a problem; `src/catalog/read.py` — reads one YAML file into a shape, and all files into one catalog; `src/catalog/check.py` — the rules across the entries of a catalog |
| plan | `src/plan/`, `docs/examples/` | `src/` | `src/plan/use_case.py` — the shape of a use case, the check of what it names and its reading; `src/plan/choose.py` — every design that fits, and why others do not; `src/plan/order.py` — which designs are shown, in which order, and what is equal; `src/plan/assess.py` — the optional capabilities and connections of a design; `src/plan/report.py` — the answer as plain text; `docs/examples/` — general example use cases |
| drawing | `src/drawing/` | `src/` | `src/drawing/blocks.py` — the blocks and arrows of a design, the one list that both formats show; `src/drawing/styles.py` — the shape and colour of each type of block; `src/drawing/identifiers.py` — ids that a format accepts, without collisions; `src/drawing/likec4.py` — the LikeC4 text; `src/drawing/mermaid.py` — the Mermaid flowchart |
| intake instruction | `docs/intake.md` | (cross-cutting) | the steps from a business problem to a use-case file, its fields and one worked example, for a person or an AI assistant |
| utils | `src/utils/` | `src/utils/` | `m_*.py` modules — generic only |
| catalog data | `catalog/` | `catalog/` | the facts as YAML; `catalog/README.md` — the format and the rules for sources |
| tests | `tests/` | (cross-cutting) | `tests/README.md` — the map of the tests and how to run them; `tests/conftest.py` — shared pytest fixtures; `tests/app/` — the application in `src/` by what it does, counted by the `src/` coverage gate; the template's own test folders are mapped in `TEMPLATE.md` |
| ADRs (this project) | `docs/adr/` | `docs/adr/` | ADR-000 is the blank form; this project's ADRs start at ADR-001 |
| `<domain>` | `src/<domain>/` | declared on first feature | declared on first feature |

**Planned modules.** These do not exist yet, so no path is given. Each gets its row in the table above in the change that adds it.

- **document** — writes a design as a drawn document
- **map** — writes the capability map as one file

## Issue-Type → Files Index

For each kind of work, read these files before opening anything else. If an unexpected file matters, add it to the Module Map *before* finishing the task.

| Working on... | Read first (nothing else unless surprised) |
|---|---|
| `src/utils/` change | `src/utils/m_*.py`, the tests of the behaviour in `tests/app/` |
| ADR addition (this project's application) | `docs/adr/ADR-000-template-architecture-decision.md` (the blank form) |
| new `src/<domain>/` | `CONTEXT.md` Module Map (extend first), `AGENTS.md` Rules, then proceed |
| dependency / config | `pyproject.toml`, `uv.lock`, `.devcontainer/`, `Dockerfile`, tests/repository/test_dockerfile.py |

## Out of Scope

Rejected and deferred concepts live in one ledger, [`.out-of-scope.md`](.out-of-scope.md) — search it
before proposing anything new.
