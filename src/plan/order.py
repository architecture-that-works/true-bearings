"""Orders the designs and picks the few to show, with a record of every tie."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import combinations, groupby

from src.plan.choose import Design

MOST_SHOWN = 3
EFFORT = {"low": 0, "medium": 1, "high": 3}


@dataclass(frozen=True)
class Tie:
    """Designs that are equal on both rules, at least one of them shown."""

    numbers: tuple[int, ...]  # of the designs shown, counted from 1
    not_shown: int
    by_id: bool  # the order of ids decided which ones are shown


@dataclass(frozen=True)
class Ranking:
    designs: tuple[Design, ...]
    ties: tuple[Tie, ...]


def effort(design: Design) -> int:
    return sum(EFFORT[technology.effort_to_run] for technology in design.technologies)


def _merit(design: Design) -> tuple[int, int]:
    return len(design.technologies), effort(design)


def _sequence(design: Design) -> tuple[tuple[int, int], list[str], str]:
    """By merit; the ids only fix the sequence of designs that are equal."""
    ids = [technology.id for _, technology in design.chosen]
    return _merit(design), ids, design.pattern.id


def _difference(designs: Iterable[Design]) -> int:
    """How many technologies are in one design and not the other, over all pairs."""
    ids = [{technology.id for technology in design.technologies} for design in designs]
    return sum(len(one ^ other) for one, other in combinations(ids, 2))


def order(designs: Sequence[Design]) -> Ranking:
    """The best designs; among equal ones, those that differ most from all others shown."""
    shown: list[Design] = []
    ties: list[Tie] = []
    for _, group in groupby(sorted(designs, key=_sequence), key=_merit):
        places = MOST_SHOWN - len(shown)
        if not places:
            break
        equal = list(group)
        options = list(combinations(equal, min(places, len(equal))))
        differences = [_difference([*shown, *option]) for option in options]
        most = max(differences)
        picked = options[differences.index(most)]
        if len(equal) > 1:
            first = len(shown) + 1
            numbers = tuple(range(first, first + len(picked)))
            by_id = differences.count(most) > 1
            ties.append(Tie(numbers, len(equal) - len(picked), by_id))
        shown += picked
    return Ranking(tuple(shown), tuple(ties))
