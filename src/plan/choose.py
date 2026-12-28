"""Chooses the technologies: every design that fits a use case, and why others do not."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from itertools import chain, product

from src.catalog.model import Catalog, Hosting, Pattern, Technology
from src.plan.use_case import UseCase


@dataclass(frozen=True)
class Design:
    """One pattern, with the technology chosen for each capability that it needs."""

    pattern: Pattern
    chosen: tuple[tuple[str, Technology], ...]  # by capability id

    @property
    def technologies(self) -> tuple[Technology, ...]:
        """Each technology in the design once, by id."""
        distinct = {technology.id: technology for _, technology in self.chosen}
        return tuple(distinct[id] for id in sorted(distinct))


@dataclass(frozen=True)
class Limit:
    """Why a needed capability is not filled: nothing can run there, or a need is not met."""

    capability: str
    technology: str = ""  # empty when no technology can run there
    need: str = ""  # what that technology needs and the design does not offer


@dataclass(frozen=True)
class Outcome:
    designs: tuple[Design, ...]
    left_out: tuple[Technology, ...]  # preferred or owned, but cannot run there
    limits: tuple[Limit, ...]


def can_run(technology: Technology, runs_on: Sequence[Hosting]) -> bool:
    """One shared place is enough. ``develop_from`` never makes a technology fit."""
    return any(place in runs_on for place in technology.hosting)


def _candidates(
    capability: str, technologies: Sequence[Technology], use_case: UseCase
) -> list[Technology]:
    """What can run there: the preferred ones, else the owned ones, else all of them."""
    fitting = [
        technology
        for technology in technologies
        if capability in technology.provides and can_run(technology, use_case.runs_on)
    ]
    for wanted in (use_case.prefer, use_case.have):
        if group := [technology for technology in fitting if technology.id in wanted]:
            return group
    return fitting


def _unmet_needs(design: Design) -> Iterator[Limit]:
    offered = {technology.id for technology in design.technologies}
    offered.update(chain.from_iterable(t.provides for t in design.technologies))
    for capability, technology in design.chosen:
        for need in technology.needs:
            if need not in offered:
                yield Limit(capability, technology.id, need)


def choose(use_case: UseCase, catalog: Catalog) -> Outcome:
    """Every sound design for the use case, in no order of merit."""
    technologies = sorted(catalog.technologies.values(), key=lambda entry: entry.id)
    designs: list[Design] = []
    limits: list[Limit] = []
    needed: set[str] = set()
    for pattern in catalog.patterns.values():
        if pattern.kind != use_case.kind:
            continue
        needs = chain.from_iterable(block.needs for block in pattern.blocks.values())
        capabilities = tuple(dict.fromkeys(needs))
        needed.update(capabilities)
        groups = [_candidates(id, technologies, use_case) for id in capabilities]
        for capability, group in zip(capabilities, groups, strict=True):
            if not group:
                limits.append(Limit(capability))
        for combination in product(*groups):
            design = Design(pattern, tuple(zip(capabilities, combination, strict=True)))
            if unmet := list(_unmet_needs(design)):
                limits += unmet
            else:
                designs.append(design)
    left_out = tuple(
        technology
        for technology in technologies
        if technology.id in use_case.prefer + use_case.have
        and needed.intersection(technology.provides)
        and not can_run(technology, use_case.runs_on)
    )
    return Outcome(tuple(designs), left_out, tuple(dict.fromkeys(limits)))
