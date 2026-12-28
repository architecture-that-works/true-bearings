"""What `bearings check` refuses: one row per kind of mistake, on a made-up catalog."""

import pytest

from src.main import main

ANVIL = "technologies/anvil.yaml"
BELLOWS = "technologies/bellows.yaml"
SMITHY = "patterns/smithy.yaml"
CAPABILITIES = "capabilities.yaml"
MAP = "capability-map.yaml"
UNPROVIDED = "- {id: saw, name: Saw, description: An example, sources: []}"

TECHNOLOGY = """\
id: {id}
name: Made-up {id}
purpose: An example
docs: https://example.com/{id}
provides: [{provides}]
{connection}
licence: MIT
hosting: [laptop]
effort_to_run: low
pro: A fact
con: Another fact
sources:
- url: https://example.com/{id}
  accessed: '2026-01-31'
  shows:
    purpose: Shown
    licence: Shown
    hosting: Shown
    effort_to_run: Shown
    pro: Shown
    con: Shown
    {provides}: Shown
    {shown}: Shown
"""
SOUND = {
    ANVIL: TECHNOLOGY.format(
        id="anvil", provides="shaping", connection="needs: [heating]", shown="heating"
    ),
    BELLOWS: TECHNOLOGY.format(
        id="bellows",
        provides="heating",
        connection="works_with: [anvil]",
        shown="anvil",
    ),
    CAPABILITIES: """\
- id: shaping
  name: Shaping
  description: An example
  related: [heating]
  sources:
  - {url: https://example.com, accessed: '2026-01-31', shows: {shaping: A, heating: B}}
- id: heating
  name: Heating
  description: An example
  sources:
  - {url: https://example.com, accessed: '2026-01-31', shows: {heating: B}}
""",
    MAP: """\
- level_1: Workshop
  level_2:
  - name: Metal
    level_3: [shaping, heating]
""",
    SMITHY: """\
id: smithy
kind: smithy
name: A smithy
blocks:
  bench: {type: service, name: Bench, needs: [shaping]}
  fire: {type: service, name: Fire, consider: [heating]}
arrows:
- [user, bench, works at]
- [bench, fire, uses]
sources:
- {url: https://example.com, accessed: '2026-01-31', shows: {shaping: A, heating: B}}
""",
}


@pytest.fixture
def catalog_dir(tmp_path, monkeypatch):
    for file, text in SOUND.items():
        (tmp_path / file).parent.mkdir(exist_ok=True)
        (tmp_path / file).write_text(text, encoding="utf-8")
    monkeypatch.setattr("src.config.settings.catalog_dir", tmp_path)
    return tmp_path


def test_a_sound_catalog_has_no_problem(catalog_dir, capsys):
    assert main(["check"]) == 0
    assert capsys.readouterr().out == "2 technologies, 2 capabilities, 1 patterns\n"


def test_a_missing_folder_is_a_problem(catalog_dir, monkeypatch, capsys):
    missing = catalog_dir / "missing"
    monkeypatch.setattr("src.config.settings.catalog_dir", missing)
    assert main(["check"]) == 1
    assert capsys.readouterr().out == f"{missing}: file: the folder does not exist\n"


# The file, the text to replace ("" adds the file), its replacement (None removes the
# file), then the field and a part of the message that name the mistake.
BROKEN = {
    # Reading
    "invalid yaml": (ANVIL, "[laptop]", "[laptop", "file", "not valid YAML"),
    "impossible date": (ANVIL, "'2026-01-31'", "2026-02-31", "file", "not valid YAML"),
    "key twice": (ANVIL, "name:", "id: anvil\nname:", "id", "appears twice"),
    "nested key twice": (ANVIL, "    pro:", "    con: A\n    pro:", "con", "twice"),
    "unknown field": (ANVIL, "name:", "rating: 5\nname:", "rating", "not permitted"),
    "missing field": (ANVIL, "licence: MIT\n", "", "licence", "required"),
    "wrong type": (ANVIL, "[laptop]", "laptop", "hosting", "valid tuple"),
    "value not allowed": (ANVIL, "run: low", "run: none", "effort_to_run", "'low'"),
    "date without quotes": (
        *(ANVIL, "'2026-01-31'", "2026-01-31"),
        *("sources.0.accessed", "valid string"),
    ),
    "develop from no such place": (
        *(ANVIL, "licence: MIT", "develop_from: [moon]\nlicence: MIT"),
        *("develop_from.0", "or 'cloud', not 'moon'"),
    ),
    "source without text": (
        ANVIL,
        "pro: Shown",
        "pro: ''",
        "sources.0.shows.pro",
        "at least 1",
    ),
    "provides nothing": (ANVIL, "[shaping]", "[]", "provides", "at least 1"),
    "unknown place": ("tools/saw.yaml", "", "id: saw", "file", "no such place"),
    "other extension": ("patterns/saw.yml", "", "id: saw", "file", "no such place"),
    "missing file": (MAP, "-", None, "file", "missing"),
    # Ids
    "provides unknown": (ANVIL, "[shaping]", "[saw]", "provides", "no capability has"),
    "needs unknown": (ANVIL, "[heating]", "[saw]", "needs", "or technology has"),
    "works with unknown": (BELLOWS, "[anvil]", "[saw]", "works_with", "no technology"),
    "related unknown": (CAPABILITIES, "[heating]", "[saw]", "shaping.related", "'saw'"),
    "map unknown": (MAP, "heating]", "heating, saw]", "Metal.level_3", "'saw'"),
    "block needs unknown": (
        *(SMITHY, "[shaping]", "[saw]"),
        *("blocks.bench.needs", "no capability has"),
    ),
    "block considers unknown": (
        *(SMITHY, "[heating]", "[saw]"),
        *("blocks.fire.consider", "no capability has"),
    ),
    "shows unknown": (ANVIL, "    pro:", "    saw: A\n    pro:", "sources", "'saw'"),
    "shows a list field": (
        *(ANVIL, "    pro:", "    provides: A\n    pro:"),
        *("sources", "'provides'"),
    ),
    "technology file name": (ANVIL, "id: anvil", "id: saw", "id", "name of the file"),
    "pattern file name": (SMITHY, "id: smithy", "id: saw", "id", "name of the file"),
    "capability twice": (
        CAPABILITIES,
        "id: heating",
        "id: shaping",
        "shaping",
        "twice",
    ),
    "develop from where it runs": (
        *(ANVIL, "licence: MIT", "develop_from: [laptop]\nlicence: MIT"),
        *("develop_from", "'laptop' is also in hosting"),
    ),
    # Map, providers, connections and names
    "not on the map": (MAP, ", heating]", "]", "level_3", "'heating' is on the map 0"),
    "on the map twice": (
        MAP,
        "[",
        "[heating, ",
        "level_3",
        "'heating' is on the map 2",
    ),
    "no provider": (
        *(CAPABILITIES, "- id: heating", f"{UNPROVIDED}\n- id: heating"),
        *("saw", "no technology provides it"),
    ),
    "connection on both sides": (
        *(ANVIL, "licence: MIT", "works_with: [bellows]\nlicence: MIT"),
        *("works_with", "also written in the file of 'bellows'"),
    ),
    "name twice": (MAP, "name: Metal", "name: Heating", "level_2.name", "'Heating'"),
    # Patterns
    "empty block": (SMITHY, ", needs: [shaping]", "", "blocks.bench", "no capability"),
    "arrow from nowhere": (SMITHY, "[user,", "[saw,", "arrows", "'saw' is no block"),
    "arrow to nowhere": (SMITHY, "fire, uses", "saw, uses", "arrows", "'saw' is no"),
    # Sources
    "field unsourced": (ANVIL, "    pro: Shown\n", "", "pro", "no source shows"),
    "optional field unsourced": (
        *(ANVIL, "licence: MIT", "cost_model: Free\nlicence: MIT"),
        *("cost_model", "no source shows"),
    ),
    "develop from unsourced": (
        *(ANVIL, "licence: MIT", "develop_from: [cloud]\nlicence: MIT"),
        *("develop_from", "no source shows"),
    ),
    "provided unsourced": (ANVIL, "    shaping: Shown\n", "", "provides", "no source"),
    "need unsourced": (ANVIL, "    heating: Shown\n", "", "needs", "no source"),
    "connection unsourced": (
        BELLOWS,
        "    anvil: Shown",
        "",
        "works_with",
        "no source",
    ),
    "capability unsourced": (
        CAPABILITIES,
        "shaping: A, ",
        "",
        "shaping.id",
        "no source",
    ),
    "related unsourced": (
        CAPABILITIES,
        ", heating: B",
        "",
        "shaping.related",
        "source",
    ),
    "block unsourced": (SMITHY, "shaping: A, ", "", "blocks.bench.needs", "no source"),
}


@pytest.mark.parametrize("row", BROKEN.values(), ids=BROKEN)
def test_a_mistake_is_named_by_file_field_and_reason(row, catalog_dir, capsys):
    file, old, new, field, reason = row
    path = catalog_dir / file
    path.parent.mkdir(exist_ok=True)
    if new is None:
        path.unlink()
    else:
        text = path.read_text(encoding="utf-8") if old else ""
        assert old in text
        path.write_text(text.replace(old, new, 1) if old else new, encoding="utf-8")

    code = main(["check"])

    lines = capsys.readouterr().out.splitlines()
    named = [line for line in lines if line.startswith(f"{file}: {field}: ")]
    assert code == 1
    assert any(reason in line for line in named), lines
