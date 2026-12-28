"""How a design becomes a drawing, and that LikeC4 and Mermaid both show exactly that drawing."""

import re
from pathlib import Path

import pytest

from src.catalog.read import read_catalog, read_file
from src.config import settings
from src.drawing.blocks import Arrow, Block, Drawing, draw
from src.drawing.likec4 import write_likec4
from src.drawing.mermaid import write_mermaid
from src.plan.choose import Design, choose
from src.plan.order import order
from src.plan.use_case import USE_CASE

CATALOG = read_catalog(settings.catalog_dir)
EXAMPLES = sorted((Path(__file__).parents[2] / "docs" / "examples").glob("*.yaml"))
assert EXAMPLES, "without an example question the shared table would be skipped"

NOTEBOOK_WITH_DATA_STORE = """\
specification {
  color human #8A5A00
  color service #2A4A75
  color data #2457A8
  color agent #0F766E
  element person { style { shape person; color human } }
  element service { style { color service } }
  element store { style { shape storage; color data } }
  element agent { style { color agent } }
}
model {
  user = person 'User'
  notebook = service 'Notebook' {
    technology 'JupyterLab'
    description 'Interactive analysis in code'
  }
  data = store 'Data store' {
    technology 'DuckDB'
    description 'Where working data is kept and queried'
  }
  user -> notebook 'explores data in'
  notebook -> data 'queries'
}
views {
  view index {
    title 'Data science with a notebook and a data store'
    include *
    autoLayout LeftRight
  }
}
"""


def drawing_of(pattern, chosen):
    """The drawing of a pattern of the repository, from 'capability=technology' pairs."""
    pairs = (pair.split("=") for pair in chosen.split())
    technologies = CATALOG.technologies
    parts = tuple((id, technologies[f"technologies/{t}.yaml"]) for id, t in pairs)
    return draw(Design(CATALOG.patterns[f"patterns/{pattern}.yaml"], parts), CATALOG)


def test_a_notebook_with_a_data_store_is_written_as_this_likec4_text():
    drawing = drawing_of("data-science", "notebook=jupyterlab data-store=duckdb")
    assert write_likec4(drawing) == NOTEBOOK_WITH_DATA_STORE


BASE = "notebook=jupyterlab data-store=duckdb"
# The pattern and what is chosen, then the technologies in each block and the arrows.
DRAWINGS = {
    "all parts": (
        "ai-agent",
        (
            "agent-framework=langgraph tools=mcp model-access=ollama "
            "agent-state=sqlite tracing=langfuse retrieval=qdrant"
        ),
        {
            "user": "",
            "agent": "LangGraph, Model Context Protocol (MCP)",
            "model": "Ollama",
            "state": "SQLite",
            "traces": "Langfuse",
            "documents": "Qdrant",
        },
        "user-agent agent-model agent-state agent-traces agent-documents",
    ),
    "a block left out, with the arrows on both sides": (
        *("data-science", f"{BASE} orchestration=dagster experiment-tracking=mlflow"),
        {
            "user": "",
            "notebook": "JupyterLab",
            "data": "DuckDB",
            "runs": "MLflow",
            "schedule": "Dagster",
        },
        "user-notebook notebook-data notebook-runs",
    ),
    "libraries inside a block, each once": (
        *("data-science", f"machine-learning=pandas dataframe=pandas {BASE}"),
        {"user": "", "notebook": "JupyterLab, pandas", "data": "DuckDB"},
        "user-notebook notebook-data",
    ),
}


@pytest.mark.parametrize("row", DRAWINGS.values(), ids=DRAWINGS)
def test_a_design_gives_these_blocks_and_arrows(row):
    pattern, chosen, blocks, arrows = row
    drawing = drawing_of(pattern, chosen)
    found = {block.id: ", ".join(block.technologies) for block in drawing.blocks}
    assert list(found.items()) == list(blocks.items())
    assert [f"{a.start}-{a.end}" for a in drawing.arrows] == arrows.split()


def read_likec4(text):
    """The ids, the blocks and the arrows by name in a LikeC4 text."""
    body = r"(?: \{\n    technology '(.*)'\n    description '.*'\n  \})?"
    nodes = re.findall(rf"^  (\S+) = (\w+) '(.*)'{body}$", text, re.MULTILINE)
    links = re.findall(r"^  (\S+) -> (\S+) '(.*)'$", text, re.MULTILINE)
    names = {id: name for id, _, name, _ in nodes}
    blocks = [(name, used, type) for _, type, name, used in nodes]
    return list(names), blocks, [(names[a], names[b], label) for a, b, label in links]


def read_mermaid(text):
    """The ids, the blocks and the arrows by name in a Mermaid text."""
    nodes = re.findall(r'^  (\w+)\W+"(.*)"\W+:::(\w+)$', text, re.MULTILINE)
    links = re.findall(r'^  (\w+) -->\|"(.*)"\| (\w+)$', text, re.MULTILINE)
    names = {id: label.partition("<br/>")[0] for id, label, _ in nodes}
    blocks = [(names[id], label.partition("<br/>")[2], t) for id, label, t in nodes]
    return list(names), blocks, [(names[a], names[b], label) for a, label, b in links]


def drawings_for(file):
    """The drawings of the designs that are shown for an example question."""
    use_case = read_file(file, file.name, USE_CASE)
    designs = order(choose(use_case, CATALOG).designs).designs
    return [draw(design, CATALOG) for design in designs]


@pytest.mark.parametrize("file", EXAMPLES, ids=lambda file: file.stem)
def test_both_texts_show_the_drawing_of_an_example_the_same_way_each_time(file):
    drawings = drawings_for(file)
    assert drawings
    for drawing, again in zip(drawings, drawings_for(file), strict=True):
        names = {block.id: block.name for block in drawing.blocks}
        blocks = [(b.name, ", ".join(b.technologies), b.type) for b in drawing.blocks]
        arrows = [(names[a.start], names[a.end], a.label) for a in drawing.arrows]
        likec4, mermaid = write_likec4(drawing), write_mermaid(drawing)
        assert read_likec4(likec4)[1:] == (blocks, arrows)
        assert read_mermaid(mermaid)[1:] == (blocks, arrows)
        assert (write_likec4(again), write_mermaid(again)) == (likec4, mermaid)


def test_mermaid_gives_each_type_its_shape_and_colours():
    types = ("person", "service", "store", "agent")
    blocks = tuple(Block(f"{type}1", type, "Part") for type in types)
    assert write_mermaid(Drawing("Title", blocks, ())) == (
        "flowchart LR\n"
        '  person1(["Part"]):::person\n'
        '  service1["Part"]:::service\n'
        '  store1[("Part")]:::store\n'
        '  agent1["Part"]:::agent\n'
        "  classDef person fill:#8A5A00,color:#F7F5F0\n"
        "  classDef service fill:#2A4A75,color:#F7F5F0\n"
        "  classDef store fill:#2457A8,color:#F7F5F0\n"
        "  classDef agent fill:#0F766E,color:#F7F5F0\n"
    )


@pytest.mark.parametrize("write", [write_likec4, write_mermaid])
def test_an_unknown_type_is_an_error(write):
    with pytest.raises(ValueError, match="'queue'"):
        write(Drawing("Title", (Block("a", "queue", "Part"),), ()))


# The text as the catalog could hold it, then as LikeC4 and as Mermaid must write it.
HOSTILE = {
    "quotes": ("a'b\"c`", "a\\'b\"c`", "a'b#34;c#96;"),
    "backslash": ("a\\'\\n", "a\\\\\\'\\\\n", "a#92;'#92;n"),
    "brackets": ("a](b)|{c}", "a](b)|{c}", "a](b)|{c}"),
    "entity": ("#34;<b>&", "#34;<b>&", "#35;34;#60;b#62;#38;"),
    "line break": ("a\r\nb\nc", "a b c", "a b c"),
}


@pytest.mark.parametrize("row", HOSTILE.values(), ids=HOSTILE)
def test_hostile_text_is_escaped_wherever_it_is_written(row):
    text, likec4, mermaid = row
    block = Block("a", "service", text, (text,), text)
    drawing = Drawing(text, (block,), (Arrow("a", "a", text),))
    written = re.findall(r" '(.*)'(?: \{)?$", write_likec4(drawing), re.MULTILINE)
    assert written == [likec4] * 5  # name, technology, description, label and title
    lines = write_mermaid(drawing).splitlines()
    assert lines[1] == f'  a["{mermaid}<br/>{mermaid}"]:::service'
    assert lines[2] == f'  a -->|"{mermaid}"| a'


# The ids of a pattern, then as LikeC4 and as Mermaid must write them.
IDS = {
    "likec4 keyword": ("model views", "model_ views_", "model views"),
    "mermaid keyword": ("end Graph", "end Graph", "end_ Graph_"),
    "character not allowed": ("a.b c-d", "a_b c-d", "a_b c_d"),
    "no letter first": ("1st", "b1st", "b1st"),
    "changed form is taken": ("a.b a/b a_b", "a_b_ a_b__ a_b", "a_b_ a_b__ a_b"),
}


@pytest.mark.parametrize("row", IDS.values(), ids=IDS)
def test_an_id_changes_only_when_a_format_refuses_it(row):
    ids, likec4, mermaid = (cell.split() for cell in row)
    blocks = tuple(Block(id, "service", f"Part {id}") for id in ids)
    drawing = Drawing("Title", blocks, (Arrow(ids[0], ids[-1], "uses"),))
    arrow = [(f"Part {ids[0]}", f"Part {ids[-1]}", "uses")]
    found = read_likec4(write_likec4(drawing)), read_mermaid(write_mermaid(drawing))
    assert [text[0] for text in found] == [likec4, mermaid]
    assert [text[2] for text in found] == [arrow, arrow]
