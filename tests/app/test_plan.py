"""How a use case becomes designs, on a made-up catalog, and what `bearings check` says of its file."""

import pytest

from src.catalog.model import Catalog, Pattern, Source, Technology
from src.main import main
from src.plan.assess import assess
from src.plan.choose import choose
from src.plan.order import order
from src.plan.report import report
from src.plan.use_case import UseCase


def technology(id, provides, hosting="laptop", effort="low", **more):
    shown = ("pro", "con", "hosting", "develop_from")
    sources = [
        Source(
            url=f"https://{id}.example/{key}", accessed="2026-01-31", shows={key: "A"}
        )
        for key in shown
    ]
    facts = {"name": id.title(), "purpose": "An example", "docs": "https://example.com"}
    facts |= {"licence": "MIT", "pro": f"Pro of {id}", "con": f"Con of {id}"}
    facts |= {"id": id, "provides": provides.split(), "hosting": hosting.split()}
    return Technology.model_validate(
        {**facts, "effort_to_run": effort, "sources": sources, **more}
    )


def pattern(id, *needs, kind="", consider=(), arrows=()):
    """A pattern with one block for each group of needs, and one for what is optional."""
    blocks = {
        group.split()[0]: {"type": "service", "name": "Part", "needs": group.split()}
        for group in needs
    }
    if consider:
        blocks["extra"] = {"type": "service", "name": "Extra", "consider": consider}
    facts = {"id": id, "kind": kind or id, "name": id, "blocks": blocks}
    return Pattern.model_validate({**facts, "arrows": arrows, "sources": []})


TECHNOLOGIES = [
    # Listed against the order of ids, which must not matter.
    technology("press", "shaping", "laptop cloud"),
    technology("anvil", "shaping"),
    technology("bellows", "heating", works_with=["anvil"]),
    technology("forge", "shaping heating", "cloud", develop_from=["laptop"]),
    technology("kiln", "heating", "on-premises cloud", "medium"),
    technology("lamp", "light", needs=["power"]),
    technology("mains", "power"),
    technology("lathe", "turning drilling", effort="high"),
    technology("chisel", "turning"),
    technology("drill", "drilling", effort="medium"),
    technology("borer", "drilling", effort="high"),
    technology("awl", "drilling", effort="high"),
    technology("ash", "wood", needs=["glue"]),
    technology("beech", "wood", needs=["nail"]),
    technology("cedar", "wood"),
    technology("glue", "joint"),
    technology("nail", "joint"),
    technology("screw", "joint"),
    *(technology(id, "paint") for id in ("blue", "green", "red", "white")),
    technology("cart", "moving", effort="medium"),
    technology("rail", "moving loading", effort="high"),
    technology("crane", "loading", effort="medium"),
    technology("belt", "loading"),
]
PATTERNS = [
    pattern("shape", "shaping"),
    pattern(
        "smithy",
        *("shaping", "heating"),
        consider=["heating", "drilling", "melting"],
        arrows=[
            *(("user", "shaping", "starts"), ("shaping", "heating", "asks")),
            *(("heating", "shaping", "warms"), ("shaping", "extra", "uses")),
        ],
    ),
    pattern("inside", "shaping light power", "heating"),
    pattern("lit", "light", "power"),
    pattern("dark", "light"),
    pattern("melt", "melting"),
    pattern("few", "turning", "drilling"),
    pattern("wooden", "wood", "joint"),
    pattern("painted", "paint"),
    pattern("moved", "moving", "loading"),
    pattern("two-b", "light", "power", kind="two"),
    pattern("two-a", "heating", kind="two"),
]
CATALOG = Catalog(
    technologies={f"technologies/{t.id}.yaml": t for t in TECHNOLOGIES},
    capabilities=(),
    capability_map=(),
    patterns={f"patterns/{p.id}.yaml": p for p in PATTERNS},
)


def plan(ask):
    """Everything decided for a use case, in the short form that the table uses."""
    use_case = UseCase.model_validate({"question": "Q", "runs_on": ["laptop"], **ask})
    outcome = choose(use_case, CATALOG)
    ranking = order(outcome.designs)
    assessed = [assess(d, CATALOG, use_case.runs_on) for d in ranking.designs]
    return {
        "designs": [" ".join(t.id for t in d.technologies) for d in ranking.designs],
        "left_out": [t.id for t in outcome.left_out],
        "limits": [(x.capability, x.technology, x.need) for x in outcome.limits],
        "ties": [(tie.numbers, tie.not_shown, tie.by_id) for tie in ranking.ties],
        "optional": [
            (o.capability, [t.id for t in o.covered_by], [t.id for t in o.could])
            for o in (assessed[0].optional if assessed else ())
        ],
        "connections": [
            (c.start.id, c.end.id, c.confirmed)
            for c in (assessed[0].connections if assessed else ())
        ],
        "text": report(use_case, CATALOG, outcome, ranking, assessed),
    }


CLOUD = {"runs_on": ["cloud"]}
# The use case, then only the results that the row is about.
DECISIONS = {
    # Choosing
    "prefer beats have": (
        {"kind": "shape", "prefer": ["press"], "have": ["anvil"]},
        {"designs": ["press"], "ties": []},
    ),
    "have beats the rest": (
        {"kind": "shape", "have": ["press"]},
        {"designs": ["press"]},
    ),
    "one shared place is enough": (
        {"kind": "shape", "runs_on": ["on-premises", "cloud"], "prefer": ["press"]},
        {"designs": ["press"], "left_out": []},
    ),
    "left out, and the next group is used": (
        {"kind": "smithy", "prefer": ["forge"], "have": ["kiln", "anvil"]},
        {
            "designs": ["anvil bellows"],
            "left_out": ["forge", "kiln"],
            "text": [
                "Forge, which you prefer, is left out, because it cannot run on a laptop.",
                (
                    "You can develop on a laptop, but the work runs in the cloud. "
                    "Add `cloud` to `runs_on` to use it."
                ),
                "https://forge.example/develop_from",
                "Kiln, which you have, is left out",
                (
                    "The work runs on-premises or in the cloud. "
                    "Add `on-premises` or `cloud` to `runs_on` to use it."
                ),
            ],
        },
    ),
    "one technology for two capabilities": (
        {"kind": "smithy", **CLOUD, "have": ["forge"]},
        {
            "designs": ["forge"],
            "connections": [],
            "text": [
                "You can develop on a laptop, but the work runs in the cloud.",
                "Pro: Pro of forge (source: https://forge.example/pro)",
                "Con: Con of forge (source: https://forge.example/con)",
            ],
        },
    ),
    "need met by a capability": ({"kind": "lit"}, {"designs": ["lamp mains"]}),
    "unmet need": (
        {"kind": "dark"},
        {
            "designs": [],
            "limits": [("light", "lamp", "power")],
            "text": ["No design fits", "light: Lamp needs power, which the design"],
        },
    ),
    "no candidate": (
        {"kind": "melt", "runs_on": ["laptop", "cloud"]},
        {
            "designs": [],
            "limits": [("melting", "", "")],
            "text": [
                "melting: no technology in",
                "can run on a laptop or in the cloud",
            ],
        },
    ),
    "two patterns of one kind": (
        {"kind": "two"},
        {"designs": ["bellows", "lamp mains"], "ties": []},
    ),
    # Ordering
    "fewer technologies, then less effort, then one place for three": (
        {"kind": "few"},
        {
            "designs": ["lathe", "chisel drill", "awl chisel"],
            "ties": [((3,), 2, True)],
            "text": ["Design 3 is equal on both to designs that are not shown."],
        },
    ),
    "two medium beat one high": (
        {"kind": "moved"},
        {"designs": ["rail", "belt cart", "cart crane"], "ties": []},
    ),
    "equal designs that all fit": (
        {"kind": "shape"},
        {
            "designs": ["anvil", "press"],
            "ties": [((1, 2), 0, False)],
            "text": ["Designs 1 and 2 are equal on both, so their numbering is not a"],
        },
    ),
    "one most different set, with a need met by a technology": (
        {"kind": "wooden"},
        {
            "designs": ["ash glue", "beech nail", "cedar screw"],
            "ties": [((1, 2, 3), 2, False)],
            "text": ["2 equal designs are not shown. The ones shown differ most."],
        },
    ),
    "several most different sets": (
        {"kind": "painted"},
        {
            "designs": ["blue", "green", "red"],
            "ties": [((1, 2, 3), 1, True)],
            "text": ["1 equal design is not shown.", "the order of ids decided"],
        },
    ),
    # Assessing
    "optional parts and connections": (
        {"kind": "smithy", "prefer": ["anvil"]},
        {
            "optional": [
                ("heating", ["bellows"], []),
                ("drilling", [], ["awl", "borer", "drill", "lathe"]),
                ("melting", [], []),
            ],
            "connections": [("anvil", "bellows", True), ("bellows", "anvil", True)],
            "text": [
                "heating: covered by Bellows",
                "drilling: open; Awl, Borer, Drill or Lathe could provide it",
                "melting: open; no technology in the catalog that provides it can run",
                "Anvil to Bellows (asks): confirmed",
            ],
        },
    ),
    "not confirmed": (
        {"kind": "smithy", "prefer": ["press"]},
        {
            "designs": ["bellows press"],
            "connections": [("press", "bellows", False), ("bellows", "press", False)],
            "text": ["Press to Bellows (asks): not confirmed"],
        },
    ),
}


@pytest.mark.parametrize(("ask", "expected"), DECISIONS.values(), ids=DECISIONS)
def test_a_use_case_gives_these_results(ask, expected):
    found = plan(ask)
    fragments = expected.get("text", [])
    assert {key: found[key] for key in expected if key != "text"} == {
        key: value for key, value in expected.items() if key != "text"
    }
    assert [text for text in fragments if text not in found["text"]] == [], found[
        "text"
    ]


def test_the_problem_and_the_assumptions_are_shown_and_change_nothing_else():
    told = {"problem": "Too few nails", "assumptions": ["Ten a day", "One smith"]}
    without, given = plan({"kind": "smithy"}), plan({"kind": "smithy", **told})
    shown = (
        "\nBusiness problem: Too few nails\nAssumptions:\n  - Ten a day\n  - One smith"
    )
    assert shown in given["text"]
    assert {**given, "text": given["text"].replace(shown, "")} == without


SOUND = "question: Q\nkind: data-science\nruns_on: [laptop]\n"


@pytest.mark.parametrize("more", ["", "problem: P\n", "assumptions: [A, B]\n"])
def test_a_sound_use_case_has_no_problem(more, tmp_path, capsys):
    path = tmp_path / "ask.yaml"
    path.write_text(SOUND + more, encoding="utf-8")
    assert main(["check", str(path)]) == 0
    assert capsys.readouterr().out == f"{path}: no problems\n"


# The content of the file (None: no file), then the field and a part of the message.
MISTAKES = {
    "missing file": (None, "file", "cannot be read: No such file"),
    "invalid yaml": ("kind: [", "file", "not valid YAML"),
    "empty file": ("", "file", "valid dictionary"),
    "missing field": ("question: Q\nkind: data-science\n", "runs_on", "required"),
    "wrong type": (f"{SOUND}have: anvil\n", "have", "valid tuple"),
    "problem is a list": (f"{SOUND}problem: [P]\n", "problem", "valid string"),
    "assumptions is a text": (f"{SOUND}assumptions: A\n", "assumptions", "valid tuple"),
    "assumption is no text": (
        *(f"{SOUND}assumptions: [A, 5]\n", "assumptions.1", "valid string"),
    ),
    "field twice": (f"{SOUND}kind: ai-agent\n", "kind", "appears twice"),
    "no place": (SOUND.replace("laptop", ""), "runs_on", "at least 1"),
    "unknown field": (f"{SOUND}budget: 5\n", "budget", "not permitted"),
    "unknown place": (SOUND.replace("laptop", "moon"), "runs_on.0", "not 'moon'"),
    "unknown kind": (SOUND.replace("data-science", "saw"), "kind", "the kind 'saw'"),
    "unknown technology": (f"{SOUND}prefer: [saw]\n", "prefer", "the id 'saw'"),
}


@pytest.mark.parametrize("row", MISTAKES.values(), ids=MISTAKES)
def test_a_mistake_in_a_use_case_is_named_by_field_and_reason(row, tmp_path, capsys):
    content, field, reason = row
    path = tmp_path / "ask.yaml"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    assert main(["check", str(path)]) == 1
    lines = capsys.readouterr().out.splitlines()
    named = [line for line in lines if line.startswith(f"{path}: {field}: ")]
    assert any(reason in line for line in named), lines
