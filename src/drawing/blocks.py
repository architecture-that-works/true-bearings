"""Turns a design into one drawing: the blocks and the arrows that every format shows."""

from dataclasses import dataclass

from src.catalog.model import Catalog
from src.plan.choose import Design


@dataclass(frozen=True)
class Block:
    id: str
    type: str
    name: str
    technologies: tuple[str, ...] = ()  # names; the libraries inside the block too
    description: str = ""


@dataclass(frozen=True)
class Arrow:
    start: str  # the id of a block
    end: str  # the id of a block
    label: str


@dataclass(frozen=True)
class Drawing:
    title: str
    blocks: tuple[Block, ...]
    arrows: tuple[Arrow, ...]


# The catalog format reserves this id for the person who uses the solution.
_USER = Block("user", "person", "User")


def draw(design: Design, catalog: Catalog) -> Drawing:
    """The user and each block with a chosen technology, in the order of the pattern."""
    pattern = design.pattern
    chosen = {capability: technology.name for capability, technology in design.chosen}
    descriptions = {entry.id: entry.description for entry in catalog.capabilities}
    blocks = [_USER]
    for id, block in pattern.blocks.items():
        filled = [part for part in block.needs + block.consider if part in chosen]
        if filled:
            names = tuple(dict.fromkeys(chosen[part] for part in filled))
            # The first capability is the block itself; the others run inside it.
            description = descriptions[filled[0]]
            blocks.append(Block(id, block.type, block.name, names, description))
    drawn = {block.id for block in blocks}
    arrows = tuple(
        Arrow(start, end, label)
        for start, end, label in pattern.arrows
        if start in drawn and end in drawn
    )
    return Drawing(pattern.name, tuple(blocks), arrows)
