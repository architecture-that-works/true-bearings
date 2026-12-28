# From a business problem to a use case

Follow these steps to turn a business problem in plain words into a use-case file, which
`bearings plan` answers with designs. A person can follow them by hand, and so can any AI assistant.
In these steps, the user is the person who has the problem.

## 1. Start from the problem

Ask the user to describe the business problem in their own words, if they have not done so yet. Keep
those words: they become `problem`. Then note what they already say about these five topics:

| Topic | Ask only when it is missing | Used for |
|---|---|---|
| Goal | What should be better or possible when this works? | `question`, `kind` |
| Expected use | Who will use it, how many people, and how often? | `problem` |
| Data | Which data is there, how much, and where is it kept? | `problem`, `runs_on` |
| Connections | Which systems must it connect to, and which technologies do you already have? | `have` |
| Hard limits | What is fixed, such as where it may run, the budget, or rules for the data? | `runs_on`, `problem` |

## 2. Ask for what is missing

Ask at most five questions in total: one for each topic that is missing, and none for a topic that the
problem already covers. Tell the user that they can answer, or say "continue with assumptions" at any
moment.

- **An answer** is used as it is. Add what no other field can hold to `problem`, in the user's words.
- **No answer, an unclear answer, or "continue with assumptions"**: choose a careful, ordinary value
  yourself. Do not ask a sixth question.

Write each value that the user did not give as its own line in `assumptions`, also when you derived it
from something they said. This includes the place where it runs and the priorities.

**Priorities** are what matters most, such as cost, speed or data protection. Do not ask for them.
Derive their order from the goal and the hard limits, and write it as an assumption, unless the user
stated it. No other field holds them: `bearings plan` always orders designs by the fewest technologies
and then the least effort to run.

## 3. Choose the kind

Open the files in [`catalog/patterns/`](../catalog/patterns/). Choose the `kind` whose pattern answers
the goal. If none fits, tell the user that the catalog has no kind of solution for this problem, and
stop. Do not force one, and do not make a file.

## 4. Fill in the file

| Field | Required | Fixed values | Content |
|---|---|---|---|
| `question` | yes | none | The goal as one question |
| `kind` | yes | none | The `kind` of a pattern in [`catalog/patterns/`](../catalog/patterns/) |
| `runs_on` | yes | `laptop`, `on-premises`, `cloud` | A list of every place where it may run, at least one |
| `have` | no | none | A list of ids of technologies that the user already has |
| `prefer` | no | none | A list of ids of technologies that the user says they would rather use |
| `problem` | no | none | The business problem in the user's words |
| `assumptions` | no | none | A list of texts, one assumption each |

- `problem` and `assumptions` are shown to the reader of the design. They never change the choice of
  technologies.
- The id of a technology is the name of its file in
  [`catalog/technologies/`](../catalog/technologies/), without `.yaml`.
  [`catalog/README.md`](../catalog/README.md) explains the catalog.
- Never guess a kind or an id. If you cannot open the catalog, ask the user for the names or the content
  of the files. This is not one of the five questions.
- If the user has a technology that is not in the catalog, name it in `problem` and not in `have`.
- Leave out an optional field that has no content. A field that is not in the table is an error.
- Put a text in double quotes when it contains a colon or a `#`.

## 5. Finish

1. Show the user the complete file, and point out the assumptions so that they can correct them.
2. Tell the user to save it outside this repository. A real use case never belongs in it.
3. Check the file, and correct every problem that is printed:

   ```bash
   uv run bearings check <use-case file>
   ```

4. Ask for the designs with `uv run bearings plan <use-case file>`.

## Worked example

This example is invented. The user writes:

> Our bakery throws away bread on quiet days and sells out on busy days. We want to know a day ahead how
> much to bake. We have three years of daily sales in a spreadsheet.

The goal and the data are clear. Three questions are left:

1. Who will use it, how many people, and how often?
2. Which systems must it connect to, and which technologies do you already have?
3. What is fixed, such as where it may run, the budget, or rules for the data?

The user answers the first one, "Only our planner, every afternoon", and then says "continue with
assumptions". The kind `data-science` fits, because the answer comes from exploring past sales. The
file becomes:

```yaml
problem: >-
  Our bakery throws away bread on quiet days and sells out on busy days. We want to know a day ahead
  how much to bake. We have three years of daily sales in a spreadsheet. Only our planner will use it,
  every afternoon.
question: How can we predict from past sales how much bread to bake tomorrow?
kind: data-science
runs_on: [laptop]
assumptions:
- It runs on a laptop, because one person uses it and three years of daily sales is little data.
- It connects to no other system.
- There is no technology in place that has to be used.
- There is no fixed budget.
- The sales data holds no personal data.
- "Priorities, in this order: easy to run, low cost, speed."
```
