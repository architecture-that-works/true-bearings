"""The intake instruction (docs/intake.md): its worked example, and the values it lists."""

import re
from pathlib import Path

from src.main import main
from src.plan.use_case import USE_CASE

INTAKE = Path(__file__).parents[2] / "docs" / "intake.md"


def test_the_worked_example_passes_the_check_and_lists_its_assumptions(
    tmp_path, capsys
):
    text = INTAKE.read_text(encoding="utf-8")
    [example] = re.findall(r"^```yaml\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    file = tmp_path / "example.yaml"
    file.write_text(example, encoding="utf-8")

    assert main(["check", str(file)]) == 0, capsys.readouterr().out
    assert re.search(r"^problem:", example, re.MULTILINE)
    assert re.search(r"^assumptions:\n *- \S", example, re.MULTILINE)


# The owner agreed to this exception to One definition (#7): the instruction repeats the
# fixed values of the schema, so that it works on its own. It never repeats catalog ids.
def test_the_table_of_fields_is_the_same_as_the_schema():
    schema = USE_CASE.json_schema()
    defined = {
        field: (field in schema["required"], part.get("items", part).get("enum", []))
        for field, part in schema["properties"].items()
    }
    rows = re.findall(
        r"^\| `(\w+)` \| (yes|no) \| (.*?) \|",
        INTAKE.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    written = {
        field: (required == "yes", re.findall(r"`(.+?)`", values))
        for field, required, values in rows
    }
    assert written == defined
