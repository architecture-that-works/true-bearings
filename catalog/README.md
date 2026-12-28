# The catalog

Facts about technologies for data and AI solutions, and the patterns to combine them. Everything here is data: adding a technology, renaming a group or changing a pattern needs no code.

| File | What it holds |
| --- | --- |
| `technologies/<id>.yaml` | One technology: its facts, its connections and their sources |
| `capability-map.yaml` | The capability map: how the capabilities are grouped, in three levels |
| `capabilities.yaml` | The capabilities of level 3, with all their details |
| `patterns/<id>.yaml` | One shape of solution: its parts and how they connect |

A field that is not described here is an error. So is a key that appears twice in the same place.

## Sources

The catalog is objective and the same for everyone. It has no verdicts, ratings, opinions or experience, also not those that others publish.

```yaml
sources:
- url: https://docs.databricks.com/aws/en/resources/supported-regions
  accessed: '2026-12-23'
  shows:
    hosting: Workspaces can be hosted on AWS, Microsoft Azure and Google Cloud
```

1. A source is a public page: official documentation first, then a repository or a standard.
2. `url`, `accessed` and `shows` are required. `accessed` is the date on which the page was read, in quotes.
3. In `shows`, the key says what the source is about: a field, or the id of a capability or technology. The value says in one short line what the page shows, and never more than the page does.
4. A capability, a needed technology and a connection are always shown under their own id, not under `provides`, `needs` or `works_with`.
5. What has no source is left out.
6. Documentation is enough to list a connection. Nobody has to have tried it.

## Technology

The file name is the `id`.

| Field | Required | Needs a source | Content |
| --- | --- | --- | --- |
| `id`, `name` | yes | no | The id never changes |
| `purpose` | yes | yes | One line on what it is for |
| `docs` | yes | no | Link to the official documentation |
| `website`, `repository` | no | no | Links |
| `provides` | yes | yes, each one | Ids of capabilities, at least one |
| `needs` | no | yes, each one | Ids of technologies or capabilities it cannot work without. All of them are needed |
| `works_with` | no | yes, each one | Ids of technologies it connects to |
| `interfaces` | no | yes | Ways to use it, such as Python or REST |
| `licence` | yes | yes | Name of the licence, or `commercial` |
| `hosting` | yes | yes | One or more of `laptop`, `on-premises` and `cloud` |
| `develop_from` | no | yes | The places, not in `hosting`, from which you can develop with it while the work runs in one of its `hosting` places. Same values as `hosting`. Left out means unknown. It never makes a technology fit |
| `cost_model` | no | yes | How it is paid for |
| `effort_to_run` | yes | yes | `low`, `medium` or `high`, by the rule below |
| `pro`, `con` | yes | yes | One documented fact each that speaks for or against it |
| `search_terms` | no | no | Other words people search for |
| `sources` | yes | | See above |

**Connections** are written once, in the file of either technology, and count for both. A connection that is not listed is unknown, not impossible.

**Effort to run** follows one rule:

- `low`: a package or a file, or a vendor runs it.
- `medium`: one service to keep running.
- `high`: several services, a cluster or a GPU.

## The capability map

The map has three levels, from broad to specific:

| Level | What it is | Example | Where |
| --- | --- | --- | --- |
| 1 | A top capability | Development | `capability-map.yaml`, a name only |
| 2 | A group within it | Agent development | `capability-map.yaml`, a name only |
| 3 | A capability that technologies provide | Agent framework | `capabilities.yaml`, with all details |

```yaml
- level_1: Development
  level_2:
  - name: Agent development
    level_3: [agent-framework, agent-state, retrieval]   # ids from capabilities.yaml
```

Every capability of level 3 is on the map exactly once. To rename or move something, change only this file. Nothing refers to the names in it. The grouping itself has no source: it is a choice.

## Capabilities

`capabilities.yaml` lists the capabilities of level 3. Each one has:

- `id`: never changes. Technologies and patterns refer to it.
- `name` and `description`: free to change. No two names in the capabilities and the map are the same.
- `related`: optional. Ids of other capabilities that this one may also need. A level 2 group shows those of all its capabilities.
- `sources`: show the capability itself, under its own id, and each related one.

Every capability is provided by at least one technology.

## Pattern

The file name is the `id`. Patterns with the same `kind` answer the same kind of question. `name` says what the pattern requires.

- `blocks`: the parts, each with an id that the arrows use. A block has:
  - `type`: its form in a drawing. `service` is something that runs, `store` keeps data, and `agent` is an AI agent.
  - `name`: its label.
  - `needs`: capabilities that the pattern requires. The first is the block itself, the others run inside it.
  - `consider`: capabilities that are optional.
- `arrows`: lists of `[from, to, label]`. `from` and `to` are block ids, or `user` for the person who uses the solution.
- `sources`: show every capability in `needs` and `consider`, under its id.

A block has at least one capability in `needs` or `consider`. A pattern requires only what its name says. For the rest, a source shows that such a part exists, not that everyone needs it.
