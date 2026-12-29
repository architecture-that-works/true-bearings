"""The ``bearings`` command line: arguments, output and exit codes."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from src.catalog.check import check_catalog
from src.catalog.model import Catalog
from src.catalog.read import CatalogError, read_catalog
from src.config import settings
from src.plan.assess import assess
from src.plan.choose import choose
from src.plan.order import order
from src.plan.report import report
from src.plan.use_case import read_use_case


def _read_sound_catalog(folder: Path) -> Catalog:
    """The catalog in ``folder``; raises CatalogError when it has any problem."""
    catalog = read_catalog(folder)
    if problems := check_catalog(catalog):
        raise CatalogError(problems)
    return catalog


def _check(folder: Path, file: Path | None) -> str:
    catalog = _read_sound_catalog(folder)
    if file is not None:
        read_use_case(file, catalog)
        return f"{file}: no problems"
    return (
        f"{len(catalog.technologies)} technologies, "
        f"{len(catalog.capabilities)} capabilities, "
        f"{len(catalog.patterns)} patterns"
    )


def _plan(folder: Path, file: Path) -> str:
    catalog = _read_sound_catalog(folder)
    use_case = read_use_case(file, catalog)
    outcome = choose(use_case, catalog)
    ranking = order(outcome.designs)
    assessments = [assess(d, catalog, use_case.runs_on) for d in ranking.designs]
    return report(use_case, catalog, outcome, ranking, assessments)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bearings")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser(
        "check", help="check the catalog, or a use case, and print every problem in it"
    )
    check.add_argument("use_case", type=Path, nargs="?", metavar="use-case file")
    plan = commands.add_parser("plan", help="suggest designs for a use case")
    plan.add_argument("use_case", type=Path, metavar="use-case file")
    args = parser.parse_args(argv)
    planning = args.command == "plan"
    run = _plan if planning else _check
    try:
        print(run(settings.catalog_dir, args.use_case))
    except CatalogError as error:
        # The problems are what `check` is asked for; for `plan` they are an error.
        for problem in error.problems:
            print(problem, file=sys.stderr if planning else sys.stdout)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
