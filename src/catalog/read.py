"""Reads YAML files into their shapes, and the catalog's files into one catalog object."""

from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any

import yaml
from pydantic import TypeAdapter, ValidationError

from src.catalog.model import (
    CAPABILITIES_FILE,
    MAP_FILE,
    Capability,
    Catalog,
    MapArea,
    Pattern,
    Problem,
    Technology,
)

# The place of a file decides its shape.
_SHAPES: dict[str, TypeAdapter[Any]] = {
    "technologies/*.yaml": TypeAdapter(Technology),
    "patterns/*.yaml": TypeAdapter(Pattern),
    CAPABILITIES_FILE: TypeAdapter(tuple[Capability, ...]),
    MAP_FILE: TypeAdapter(tuple[MapArea, ...]),
}


class CatalogError(Exception):
    """A file cannot be read into its shape, or breaks a rule; ``problems`` says why."""

    def __init__(self, problems: Iterable[Problem]) -> None:
        self.problems = sorted(problems)
        super().__init__("\n".join(map(str, self.problems)))


class _RepeatedKey(yaml.YAMLError):
    """A key that appears twice in one mapping; its argument is the key."""


class _Loader(yaml.SafeLoader):
    """The safe loader, which also refuses a repeated key, at every depth."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> Any:
        seen = set()
        for key, _ in node.value:
            if isinstance(key, yaml.ScalarNode):
                if key.value in seen:
                    raise _RepeatedKey(key.value)
                seen.add(key.value)
        return super().construct_mapping(node, deep)


def _shape_of(file: str) -> TypeAdapter[Any] | None:
    """The shape that belongs to the place of a file, if the format has that place."""
    for place, shape in _SHAPES.items():
        if PurePosixPath(file).full_match(place):
            return shape
    return None


def _shape_problems(file: str, error: ValidationError) -> list[Problem]:
    """One problem for each part of a file that does not have its shape."""
    problems = []
    for part in error.errors():
        field = ".".join(map(str, part["loc"])) or "file"
        given = f", not {part['input']!r}" if part["type"] == "literal_error" else ""
        problems.append(Problem(file, field, part["msg"] + given))
    return problems


def read_file[T](path: Path, file: str, shape: TypeAdapter[T]) -> T:
    """The content of one file in ``shape``; raises CatalogError with problems of ``file``."""
    try:
        return shape.validate_python(yaml.load(path.read_bytes(), Loader=_Loader))
    except OSError as error:
        problems = [Problem(file, "file", f"cannot be read: {error.strerror}")]
    except _RepeatedKey as error:
        problems = [Problem(file, str(error), "the key appears twice")]
    except ValidationError as error:
        problems = _shape_problems(file, error)
    except (yaml.YAMLError, ValueError) as error:  # ValueError: an impossible date
        reason = " ".join(str(error).split())
        problems = [Problem(file, "file", f"not valid YAML: {reason}")]
    raise CatalogError(problems)


def _read_entry(folder: Path, file: str) -> Any:
    """The content of one file of the catalog, in the shape that belongs to its place."""
    shape = _shape_of(file)
    if shape is None:
        raise CatalogError([Problem(file, "file", "the format has no such place")])
    return read_file(folder / file, file, shape)


def read_catalog(folder: Path) -> Catalog:
    """The catalog in ``folder``; raises CatalogError with the problems of all its files."""
    if not folder.is_dir():
        raise CatalogError([Problem(str(folder), "file", "the folder does not exist")])
    files = sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.suffix.lower() in (".yaml", ".yml") and not path.is_dir()
    )
    problems = [
        Problem(file, "file", "the file is missing")
        for file in (CAPABILITIES_FILE, MAP_FILE)
        if file not in files
    ]
    entries: dict[str, Any] = {}
    for file in files:
        try:
            entries[file] = _read_entry(folder, file)
        except CatalogError as error:
            problems += error.problems
    if problems:
        raise CatalogError(problems)
    return Catalog(
        technologies=MappingProxyType(
            {f: entry for f, entry in entries.items() if isinstance(entry, Technology)}
        ),
        capabilities=entries[CAPABILITIES_FILE],
        capability_map=entries[MAP_FILE],
        patterns=MappingProxyType(
            {f: entry for f, entry in entries.items() if isinstance(entry, Pattern)}
        ),
    )
