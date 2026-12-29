"""The look of each type of block: the one definition that both formats read."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Style:
    type: str
    color: str
    likec4_color: str  # the name that the LikeC4 text gives to the colour
    likec4_shape: str  # empty for the default, a rectangle
    mermaid_shape: tuple[str, str]  # the brackets around the label


TEXT_COLOR = "#F7F5F0"
STYLES = (
    Style("person", "#8A5A00", "human", "person", ("([", "])")),
    Style("service", "#2A4A75", "service", "", ("[", "]")),
    Style("store", "#2457A8", "data", "storage", ("[(", ")]")),
    Style("agent", "#0F766E", "agent", "", ("[", "]")),
)


def style_of(type: str) -> Style:
    """The style of a type of block; raises ValueError when there is none."""
    for style in STYLES:
        if style.type == type:
            return style
    raise ValueError(f"no style for the block type '{type}'")
