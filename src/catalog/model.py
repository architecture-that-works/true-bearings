"""The shape of the catalog's files, as catalog/README.md defines it, and of the whole catalog."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, ClassVar, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

CAPABILITIES_FILE = "capabilities.yaml"
MAP_FILE = "capability-map.yaml"

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
ReadDate = Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")]
Hosting = Literal["laptop", "on-premises", "cloud"]


class Shape(BaseModel):
    """What every shape shares. An optional field that is left out is empty."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    # The fields that need a source: shown under their own name, or under each id they hold.
    SHOWN_BY_NAME: ClassVar[tuple[str, ...]] = ()
    SHOWN_BY_ID: ClassVar[tuple[str, ...]] = ()


class Source(Shape):
    url: Text
    accessed: ReadDate
    # A frozen model does not freeze a dict inside it.
    shows: Annotated[Mapping[Text, Text], AfterValidator(MappingProxyType)]


class Technology(Shape):
    SHOWN_BY_NAME = (
        "purpose",
        "interfaces",
        "licence",
        "hosting",
        "develop_from",
        "cost_model",
        "effort_to_run",
        "pro",
        "con",
    )
    SHOWN_BY_ID = ("provides", "needs", "works_with")

    id: Text
    name: Text
    purpose: Text
    docs: Text
    website: Text = ""
    repository: Text = ""
    provides: Annotated[tuple[Text, ...], Field(min_length=1)]
    needs: tuple[Text, ...] = ()
    works_with: tuple[Text, ...] = ()
    interfaces: tuple[Text, ...] = ()
    licence: Text
    hosting: Annotated[tuple[Hosting, ...], Field(min_length=1)]
    develop_from: tuple[Hosting, ...] = ()
    cost_model: Text = ""
    effort_to_run: Literal["low", "medium", "high"]
    pro: Text
    con: Text
    search_terms: tuple[Text, ...] = ()
    sources: tuple[Source, ...]


class Capability(Shape):
    SHOWN_BY_ID = ("id", "related")

    id: Text
    name: Text
    description: Text
    related: tuple[Text, ...] = ()
    sources: tuple[Source, ...]


class MapGroup(Shape):
    """A level 2 of the capability map, with the ids of its capabilities."""

    name: Text
    level_3: tuple[Text, ...]


class MapArea(Shape):
    """A level 1 of the capability map, with its groups."""

    level_1: Text
    level_2: tuple[MapGroup, ...]


class Block(Shape):
    SHOWN_BY_ID = ("needs", "consider")

    type: Literal["service", "store", "agent"]
    name: Text
    needs: tuple[Text, ...] = ()
    consider: tuple[Text, ...] = ()


class Pattern(Shape):
    id: Text
    kind: Text
    name: Text
    blocks: Annotated[Mapping[Text, Block], AfterValidator(MappingProxyType)]
    arrows: tuple[tuple[Text, Text, Text], ...]  # from, to, label
    sources: tuple[Source, ...]


@dataclass(frozen=True)
class Catalog:
    """The whole catalog, read-only. Technologies and patterns are kept by their file."""

    technologies: Mapping[str, Technology]
    capabilities: tuple[Capability, ...]
    capability_map: tuple[MapArea, ...]
    patterns: Mapping[str, Pattern]


@dataclass(frozen=True, order=True)
class Problem:
    """One mistake in a file: where it is and what is wrong."""

    file: str
    field: str
    message: str

    def __str__(self) -> str:
        return f"{self.file}: {self.field}: {self.message}"
