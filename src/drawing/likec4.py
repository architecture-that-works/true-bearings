"""Writes a drawing as LikeC4 text, in the syntax of version 1.62.0."""

import re
from collections.abc import Iterator

from src.drawing.blocks import Block, Drawing
from src.drawing.identifiers import safe_ids
from src.drawing.styles import STYLES, Style, style_of

# The words of LikeC4 for sections, statements and properties.
_RESERVED = re.compile(
    "specification|model|views|view|deployment|global|import|extend|extends|element|"
    "relationship|tag|color|style|shape|icon|link|metadata|title|technology|"
    "description|summary|notation|include|exclude|where|with|autoLayout|dynamic|"
    "group|navigateTo|this|it"
)
_REFUSED = re.compile("[^A-Za-z0-9_-]")


def _quote(text: str) -> str:
    line = " ".join(text.splitlines())
    return "'" + line.replace("\\", "\\\\").replace("'", "\\'") + "'"


def _element(style: Style) -> str:
    shape = f"shape {style.likec4_shape}; " if style.likec4_shape else ""
    look = f"{shape}color {style.likec4_color}"
    return f"  element {style.type} {{ style {{ {look} }} }}"


def _block(block: Block, id: str) -> Iterator[str]:
    head = f"  {id} = {style_of(block.type).type} {_quote(block.name)}"
    if not block.technologies:  # the user
        yield head
        return
    yield f"{head} {{"
    yield f"    technology {_quote(', '.join(block.technologies))}"
    yield f"    description {_quote(block.description)}"
    yield "  }"


def write_likec4(drawing: Drawing) -> str:
    ids = safe_ids([block.id for block in drawing.blocks], _RESERVED, _REFUSED)
    lines = ["specification {"]
    lines += [f"  color {style.likec4_color} {style.color}" for style in STYLES]
    lines += [_element(style) for style in STYLES]
    lines += ["}", "model {"]
    for block in drawing.blocks:
        lines += _block(block, ids[block.id])
    lines += [
        f"  {ids[arrow.start]} -> {ids[arrow.end]} {_quote(arrow.label)}"
        for arrow in drawing.arrows
    ]
    lines += [
        "}",
        "views {",
        "  view index {",
        f"    title {_quote(drawing.title)}",
        "    include *",
        "    autoLayout LeftRight",
        "  }",
        "}",
    ]
    return "\n".join(lines) + "\n"
