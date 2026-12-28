"""The bearings command line (src/main.py), on this repository's own catalog."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

from src.catalog.read import read_catalog
from src.config import settings
from src.main import main


def test_check_passes_on_the_repository_and_counts_what_is_on_disk(capsys):
    folder = settings.catalog_dir
    capabilities = (folder / "capabilities.yaml").read_text(encoding="utf-8")
    counts = (
        len(list(folder.glob("technologies/*.yaml"))),
        len(re.findall(r"^- id:", capabilities, re.MULTILINE)),
        len(list(folder.glob("patterns/*.yaml"))),
    )

    code = main(["check"])

    expected = "{} technologies, {} capabilities, {} patterns\n".format(*counts)
    assert (code, capsys.readouterr().out) == (0, expected)


EXAMPLES = Path(__file__).parents[2] / "docs" / "examples"
# For each example: where it runs, what is in every design, and what is in at least one.
QUESTIONS = {
    "data-science-laptop": ("laptop", set(), {"sqlite", "marimo"}),
    "data-science-laptop-jupyterlab": ("laptop", {"jupyterlab"}, {"sqlite"}),
    "data-science-cloud-databricks": ("cloud", {"databricks", "jupyterlab"}, set()),
}


def _answer(example, capsys):
    """The text for an example, and the names of the technologies in each design."""
    assert main(["plan", str(EXAMPLES / f"{example}.yaml")]) == 0
    text = capsys.readouterr().out
    return text, [
        set(d.split(", ")) for d in re.findall(r"^Design \d: (.*)", text, re.MULTILINE)
    ]


@pytest.mark.parametrize("example", QUESTIONS)
def test_plan_answers_an_example_question_the_same_way_each_time(example, capsys):
    place, in_every, in_some = QUESTIONS[example]
    technologies = read_catalog(settings.catalog_dir).technologies.values()
    names = {entry.id: entry.name for entry in technologies}
    fitting = {entry.name for entry in technologies if place in entry.hosting}

    text, designs = _answer(example, capsys)

    assert _answer(example, capsys)[0] == text
    assert 1 <= len(designs) <= 3
    assert all(
        {names[id] for id in in_every} <= design <= fitting for design in designs
    )
    assert {names[id] for id in in_some} <= set().union(*designs)


def test_plan_says_what_databricks_covers_and_what_is_open(capsys):
    capabilities = read_catalog(settings.catalog_dir).capabilities
    names = {entry.id: entry.name for entry in capabilities}
    text, _ = _answer("data-science-cloud-databricks", capsys)
    for id in ("dataframe", "machine-learning", "experiment-tracking", "orchestration"):
        assert f"{names[id]}: covered by Databricks" in text
    assert f"{names['transformation']}: open; " in text
    assert "You can develop on a laptop, but the work runs in the cloud." in text


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (None, "file: cannot be read"),
        (
            "{question: Q, kind: data-science, runs_on: [laptop], have: [saw]}",
            "have: no technology has the id 'saw'",
        ),
    ],
    ids=["missing file", "unknown id"],
)
def test_plan_refuses_a_bad_file_with_a_message(content, reason, tmp_path, capsys):
    path = tmp_path / "ask.yaml"
    if content:
        path.write_text(content, encoding="utf-8")
    code = main(["plan", str(path)])
    output = capsys.readouterr()
    assert (code, output.out) == (1, "")
    assert output.err.startswith(f"{path}: {reason}")


def test_module_start_without_a_command_is_a_usage_error():
    command = [sys.executable, "-m", "src.main"]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert "usage: bearings" in result.stderr
