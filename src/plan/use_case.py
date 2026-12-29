"""The shape of a use case, the check that the catalog knows what it names, and its reading."""

from pathlib import Path
from typing import Annotated

from pydantic import Field, TypeAdapter

from src.catalog.check import technology_ids
from src.catalog.model import Catalog, Hosting, Problem, Shape, Text
from src.catalog.read import CatalogError, read_file


class UseCase(Shape):
    question: Text
    kind: Text  # the kind of the patterns that answer it
    runs_on: Annotated[tuple[Hosting, ...], Field(min_length=1)]
    have: tuple[Text, ...] = ()  # ids of technologies
    prefer: tuple[Text, ...] = ()  # ids of technologies
    # Only shown to the reader; they never change the choice of technologies.
    problem: Text = ""  # the business problem in the user's words
    assumptions: tuple[Text, ...] = ()


USE_CASE = TypeAdapter(UseCase)


def check_use_case(use_case: UseCase, catalog: Catalog, file: str) -> list[Problem]:
    """Every kind and id in the use case, read from ``file``, that the catalog lacks."""
    problems = []
    if use_case.kind not in {pattern.kind for pattern in catalog.patterns.values()}:
        message = f"no pattern has the kind '{use_case.kind}'"
        problems.append(Problem(file, "kind", message))
    known = technology_ids(catalog)
    for field, ids in (("have", use_case.have), ("prefer", use_case.prefer)):
        problems += [
            Problem(file, field, f"no technology has the id '{unknown}'")
            for unknown in ids
            if unknown not in known
        ]
    return problems


def read_use_case(path: Path, catalog: Catalog) -> UseCase:
    """The use case in a file; raises CatalogError with every problem in it."""
    use_case = read_file(path, str(path), USE_CASE)
    if problems := check_use_case(use_case, catalog, str(path)):
        raise CatalogError(problems)
    return use_case
