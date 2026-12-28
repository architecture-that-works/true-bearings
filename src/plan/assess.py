"""Assesses one design: its optional capabilities and its connections. Changes nothing in it."""

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import chain

from src.catalog.model import Catalog, Hosting, Technology
from src.plan.choose import Design, can_run


@dataclass(frozen=True)
class Optional:
    """A capability that the pattern only suggests."""

    capability: str
    covered_by: tuple[Technology, ...]  # in the design; empty when it is still open
    could: tuple[Technology, ...]  # when open: what can run there and provides it


@dataclass(frozen=True)
class Connection:
    start: Technology
    end: Technology
    label: str
    confirmed: bool  # listed in the catalog, in the file of either technology


@dataclass(frozen=True)
class Assessment:
    optional: tuple[Optional, ...]
    connections: tuple[Connection, ...]


def assess(design: Design, catalog: Catalog, runs_on: Sequence[Hosting]) -> Assessment:
    technologies = sorted(catalog.technologies.values(), key=lambda entry: entry.id)
    blocks = design.pattern.blocks
    optional = []
    for id in dict.fromkeys(chain.from_iterable(b.consider for b in blocks.values())):
        covered_by = tuple(t for t in design.technologies if id in t.provides)
        could = (t for t in technologies if id in t.provides and can_run(t, runs_on))
        optional.append(Optional(id, covered_by, () if covered_by else tuple(could)))

    chosen = dict(design.chosen)
    # The first need of a block is the block itself; the others run inside it.
    filled = {id: chosen[block.needs[0]] for id, block in blocks.items() if block.needs}
    connections = []
    for start_id, end_id, label in design.pattern.arrows:
        start, end = filled.get(start_id), filled.get(end_id)
        if start and end and start.id != end.id:
            confirmed = end.id in start.works_with or start.id in end.works_with
            connections.append(Connection(start, end, label, confirmed))
    return Assessment(tuple(optional), tuple(connections))
