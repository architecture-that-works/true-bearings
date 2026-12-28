"""Words the result of a use case as plain text."""

from collections.abc import Iterator, Mapping, Sequence

from src.catalog.model import Catalog, Hosting, Technology
from src.plan.assess import Assessment
from src.plan.choose import Design, Limit, Outcome
from src.plan.order import EFFORT, MOST_SHOWN, Ranking, Tie, effort
from src.plan.use_case import UseCase

_PLACES: dict[Hosting, str] = {
    "laptop": "on a laptop",
    "on-premises": "on-premises",
    "cloud": "in the cloud",
}


def _join(words: Sequence[str], last: str) -> str:
    """The words as a list in a sentence, with ``last`` before the final one."""
    if len(words) < 2:
        return "".join(words)
    return f"{', '.join(words[:-1])} {last} {words[-1]}"


def _places(places: Sequence[Hosting]) -> str:
    return _join([_PLACES[place] for place in places], "or")


def _sources(technology: Technology, *fields: str) -> str:
    """The pages that show at least one of these fields."""
    urls = [s.url for s in technology.sources if any(f in s.shows for f in fields)]
    return f"(source: {', '.join(dict.fromkeys(urls))})"


def _where(technology: Technology, places: Sequence[Hosting]) -> str:
    """Where the work runs and, when the catalog knows it, from where you can develop."""
    if not technology.develop_from:
        return f"The work runs {_places(places)}."
    start = f"You can develop {_places(technology.develop_from)}"
    return f"{start}, but the work runs {_places(places)}."


def _tie(tie: Tie) -> str:
    numbers = _join([str(number) for number in tie.numbers], "and")
    if len(tie.numbers) > 1:
        text = (
            f"Designs {numbers} are equal on both, so their numbering is not a ranking."
        )
    else:
        text = f"Design {numbers} is equal on both to designs that are not shown."
    if tie.not_shown:
        designs = "design is" if tie.not_shown == 1 else "designs are"
        text += f" {tie.not_shown} equal {designs} not shown."
        if tie.by_id:
            text += " Several choices differ equally, so the order of ids decided."
        else:
            text += " The ones shown differ most."
    return text


def _limit(limit: Limit, names: Mapping[str, str], runs_on: Sequence[Hosting]) -> str:
    capability = names.get(limit.capability, limit.capability)
    if not limit.technology:
        reason = "no technology in the catalog that provides it can run"
        return f"  {capability}: {reason} {_places(runs_on)}."
    need = names.get(limit.need, limit.need)
    reason = f"needs {need}, which the design does not offer"
    return f"  {capability}: {names[limit.technology]} {reason}."


def _technologies(
    design: Design, names: Mapping[str, str], runs_on: Sequence[Hosting]
) -> Iterator[str]:
    for technology in design.technologies:
        roles = [
            names.get(id, id) for id, chosen in design.chosen if chosen == technology
        ]
        yield f"  {technology.name}, for {_join(roles, 'and')}"
        yield f"    Pro: {technology.pro} {_sources(technology, 'pro')}"
        yield f"    Con: {technology.con} {_sources(technology, 'con')}"
        if technology.develop_from:
            places: list[Hosting] = [
                place for place in technology.hosting if place in runs_on
            ]
            sources = _sources(technology, "hosting", "develop_from")
            yield f"    {_where(technology, places)} {sources}"


def _assessment(
    assessment: Assessment, names: Mapping[str, str], runs_on: Sequence[Hosting]
) -> Iterator[str]:
    if assessment.optional:
        yield "  Optional capabilities:"
    for part in assessment.optional:
        if part.covered_by:
            state = f"covered by {_join([t.name for t in part.covered_by], 'and')}"
        elif part.could:
            state = (
                f"open; {_join([t.name for t in part.could], 'or')} could provide it"
            )
        else:
            state = "open; no technology in the catalog that provides it can run "
            state += _places(runs_on)
        yield f"    {names.get(part.capability, part.capability)}: {state}"
    if assessment.connections:
        yield "  Connections:"
    for link in assessment.connections:
        state = "confirmed" if link.confirmed else "not confirmed"
        yield f"    {link.start.name} to {link.end.name} ({link.label}): {state}"


def _left_out(technology: Technology, use_case: UseCase) -> Iterator[str]:
    wish = "prefer" if technology.id in use_case.prefer else "have"
    places = _join([f"`{place}`" for place in technology.hosting], "or")
    yield (
        f"{technology.name}, which you {wish}, is left out, "
        f"because it cannot run {_places(use_case.runs_on)}."
    )
    yield (
        f"  {_where(technology, technology.hosting)} Add {places} to `runs_on` to use it. "
        f"{_sources(technology, 'hosting', 'develop_from')}"
    )


def report(
    use_case: UseCase,
    catalog: Catalog,
    outcome: Outcome,
    ranking: Ranking,
    assessments: Sequence[Assessment],
) -> str:
    """The whole answer; ``assessments`` belong to the designs of ``ranking``, in order."""
    names = {entry.id: entry.name for entry in catalog.capabilities}
    names |= {entry.id: entry.name for entry in catalog.technologies.values()}
    lines = [f"Question: {use_case.question}", f"Runs {_places(use_case.runs_on)}"]
    if use_case.problem:
        lines.append(f"Business problem: {use_case.problem}")
    if use_case.assumptions:
        lines += ["Assumptions:", *(f"  - {text}" for text in use_case.assumptions)]
    for technology in outcome.left_out:
        lines += ["", *_left_out(technology, use_case)]
    if not ranking.designs:
        lines += ["", "No design fits. What is missing:"]
        lines += [_limit(limit, names, use_case.runs_on) for limit in outcome.limits]
        return "\n".join(lines)
    weights = ", ".join(f"{level} {weight}" for level, weight in EFFORT.items())
    lines += [
        "",
        (
            "Order: the fewest technologies, then the least effort to run, added up "
            f"({weights}). At most {MOST_SHOWN} designs are shown."
        ),
        *map(_tie, ranking.ties),
    ]
    pairs = zip(ranking.designs, assessments, strict=True)
    for number, (design, assessment) in enumerate(pairs, start=1):
        used = ", ".join(technology.name for technology in design.technologies)
        lines += [
            "",
            f"Design {number}: {used}",
            f"  Pattern: {design.pattern.name}",
            f"  Technologies: {len(design.technologies)}, effort to run: {effort(design)}",
            *_technologies(design, names, use_case.runs_on),
            *_assessment(assessment, names, use_case.runs_on),
        ]
    return "\n".join(lines)
