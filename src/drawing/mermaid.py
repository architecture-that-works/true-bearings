"""Writes a drawing as a Mermaid flowchart, without the Markdown fence around it."""

import re

from src.drawing.blocks import Block, Drawing
from src.drawing.identifiers import safe_ids
from src.drawing.styles import STYLES, TEXT_COLOR, style_of

# The words of a flowchart, which Mermaid reads in any case.
_RESERVED = re.compile(
    "end|graph|flowchart|subgraph|direction|style|linkStyle|classDef|class|click|"
    "href|call|default|interpolate",
    re.IGNORECASE,
)
# No hyphen: several in a row can read as an arrow.
_REFUSED = re.compile("[^A-Za-z0-9_]")
# Mermaid's entity codes: the number of the character between '#' and ';'.
_ENTITIES = str.maketrans(
    {character: f"#{ord(character)};" for character in '"#&<>`\\'}
)


def _escape(text: str) -> str:
    return " ".join(text.splitlines()).translate(_ENTITIES)


def _node(block: Block, id: str) -> str:
    style = style_of(block.type)
    before, after = style.mermaid_shape
    label = _escape(block.name)
    if block.technologies:
        label += f"<br/>{_escape(', '.join(block.technologies))}"
    return f'  {id}{before}"{label}"{after}:::{style.type}'


def write_mermaid(drawing: Drawing) -> str:
    ids = safe_ids([block.id for block in drawing.blocks], _RESERVED, _REFUSED)
    lines = ["flowchart LR"]
    lines += [_node(block, ids[block.id]) for block in drawing.blocks]
    lines += [
        f'  {ids[arrow.start]} -->|"{_escape(arrow.label)}"| {ids[arrow.end]}'
        for arrow in drawing.arrows
    ]
    lines += [
        f"  classDef {style.type} fill:{style.color},color:{TEXT_COLOR}"
        for style in STYLES
    ]
    return "\n".join(lines) + "\n"
