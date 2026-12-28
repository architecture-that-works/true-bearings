"""The rules of catalog/README.md that hold across the entries of a catalog."""

from collections import Counter
from collections.abc import Iterator
from itertools import chain
from pathlib import PurePosixPath

from src.catalog.model import (
    CAPABILITIES_FILE,
    MAP_FILE,
    Block,
    Capability,
    Catalog,
    MapGroup,
    Pattern,
    Problem,
    Shape,
    Source,
    Technology,
)


def check_catalog(catalog: Catalog) -> list[Problem]:
    """Every mistake in the catalog, ordered by file and field."""
    rules = (
        _unknown_ids,
        _wrong_file_names,
        _repeated_places,
        _misplaced_capabilities,
        _repeated_connections,
        _repeated_names,
        _broken_drawings,
        _missing_sources,
        _unknown_shows,
    )
    return sorted(set(chain.from_iterable(rule(catalog) for rule in rules)))


def _capability_ids(catalog: Catalog) -> set[str]:
    return {capability.id for capability in catalog.capabilities}


def technology_ids(catalog: Catalog) -> set[str]:
    """The id of every technology in the catalog."""
    return {technology.id for technology in catalog.technologies.values()}


def _groups(catalog: Catalog) -> Iterator[MapGroup]:
    for area in catalog.capability_map:
        yield from area.level_2


def _blocks(catalog: Catalog) -> Iterator[tuple[str, str, Block, Pattern]]:
    """Each block, after its file and its field, and before its pattern."""
    for file, pattern in catalog.patterns.items():
        for block_id, block in pattern.blocks.items():
            yield file, f"blocks.{block_id}", block, pattern


def _unknown_ids(catalog: Catalog) -> Iterator[Problem]:
    capabilities = _capability_ids(catalog)
    technologies = technology_ids(catalog)
    known = {
        "capability": capabilities,
        "technology": technologies,
        "capability or technology": capabilities | technologies,
    }
    references: list[tuple[str, str, tuple[str, ...], str]] = []
    for file, entry in catalog.technologies.items():
        references += [
            (file, "provides", entry.provides, "capability"),
            (file, "needs", entry.needs, "capability or technology"),
            (file, "works_with", entry.works_with, "technology"),
        ]
    for capability in catalog.capabilities:
        field = f"{capability.id}.related"
        references.append((CAPABILITIES_FILE, field, capability.related, "capability"))
    for group in _groups(catalog):
        field = f"{group.name}.level_3"
        references.append((MAP_FILE, field, group.level_3, "capability"))
    for file, field, block, _ in _blocks(catalog):
        references += [
            (file, f"{field}.needs", block.needs, "capability"),
            (file, f"{field}.consider", block.consider, "capability"),
        ]
    for file, field, ids, kind in references:
        for unknown in set(ids) - known[kind]:
            yield Problem(file, field, f"no {kind} has the id '{unknown}'")


def _wrong_file_names(catalog: Catalog) -> Iterator[Problem]:
    for file, entry in chain(catalog.technologies.items(), catalog.patterns.items()):
        if entry.id != PurePosixPath(file).stem:
            yield Problem(file, "id", f"'{entry.id}' is not the name of the file")


def _repeated_places(catalog: Catalog) -> Iterator[Problem]:
    for file, entry in catalog.technologies.items():
        for place in set(entry.develop_from).intersection(entry.hosting):
            yield Problem(file, "develop_from", f"'{place}' is also in hosting")


def _misplaced_capabilities(catalog: Catalog) -> Iterator[Problem]:
    defined = Counter(capability.id for capability in catalog.capabilities)
    placed = Counter(chain.from_iterable(g.level_3 for g in _groups(catalog)))
    provided = set(
        chain.from_iterable(t.provides for t in catalog.technologies.values())
    )
    for capability, times in defined.items():
        if times > 1:
            yield Problem(CAPABILITIES_FILE, capability, "the id is defined twice")
        if placed[capability] != 1:
            message = (
                f"'{capability}' is on the map {placed[capability]} times, not once"
            )
            yield Problem(MAP_FILE, "level_3", message)
        if capability not in provided:
            yield Problem(CAPABILITIES_FILE, capability, "no technology provides it")


def _repeated_connections(catalog: Catalog) -> Iterator[Problem]:
    connections = {t.id: t.works_with for t in catalog.technologies.values()}
    for file, entry in catalog.technologies.items():
        for other in entry.works_with:
            if entry.id <= other and entry.id in connections.get(other, ()):
                message = f"the connection is also written in the file of '{other}'"
                yield Problem(file, "works_with", message)


def _repeated_names(catalog: Catalog) -> Iterator[Problem]:
    places = [(CAPABILITIES_FILE, f"{c.id}.name", c.name) for c in catalog.capabilities]
    places += [(MAP_FILE, "level_1", area.level_1) for area in catalog.capability_map]
    places += [(MAP_FILE, "level_2.name", group.name) for group in _groups(catalog)]
    times = Counter(name for _, _, name in places)
    for file, field, name in places:
        if times[name] > 1:
            yield Problem(file, field, f"the name '{name}' is used more than once")


def _broken_drawings(catalog: Catalog) -> Iterator[Problem]:
    for file, field, block, _ in _blocks(catalog):
        if not block.needs and not block.consider:
            yield Problem(file, field, "no capability in needs or consider")
    for file, pattern in catalog.patterns.items():
        for start, end, _ in pattern.arrows:
            for unknown in {start, end} - {"user", *pattern.blocks}:
                yield Problem(file, "arrows", f"'{unknown}' is no block and not 'user'")


def _statements(shape: Shape) -> Iterator[tuple[str, str]]:
    """Each field that needs a source, with the key that a source shows it under."""
    for field in shape.SHOWN_BY_NAME:
        if getattr(shape, field):
            yield field, field
    for field in shape.SHOWN_BY_ID:
        value = getattr(shape, field)
        for key in (value,) if isinstance(value, str) else value:
            yield field, key


def _missing_sources(catalog: Catalog) -> Iterator[Problem]:
    sourced: list[tuple[str, str, Shape, tuple[Source, ...]]] = [
        *((file, "", t, t.sources) for file, t in catalog.technologies.items()),
        *((CAPABILITIES_FILE, f"{c.id}.", c, c.sources) for c in catalog.capabilities),
        *((file, f"{at}.", b, p.sources) for file, at, b, p in _blocks(catalog)),
    ]
    for file, prefix, shape, sources in sourced:
        shown = set(chain.from_iterable(source.shows for source in sources))
        for field, key in _statements(shape):
            if key not in shown:
                yield Problem(file, prefix + field, f"no source shows '{key}'")


def _unknown_shows(catalog: Catalog) -> Iterator[Problem]:
    ids = _capability_ids(catalog) | technology_ids(catalog)
    entries: list[tuple[str, str, Technology | Capability | Pattern]] = [
        *((file, "sources", t) for file, t in catalog.technologies.items()),
        *((CAPABILITIES_FILE, f"{c.id}.sources", c) for c in catalog.capabilities),
        *((file, "sources", p) for file, p in catalog.patterns.items()),
    ]
    for file, field, entry in entries:
        for source in entry.sources:
            for key in set(source.shows) - ids.union(entry.SHOWN_BY_NAME):
                message = f"'{key}' in shows is no field with a source and no known id"
                yield Problem(file, field, message)
