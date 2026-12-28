"""The ``bearings`` command line: arguments, output and exit codes."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from src.catalog.check import check_catalog
from src.catalog.model import Problem
from src.catalog.read import CatalogError, read_catalog
from src.config import settings


def _print_problems(problems: Sequence[Problem]) -> int:
    for problem in problems:
        print(problem)
    return 1


def _check(folder: Path) -> int:
    try:
        catalog = read_catalog(folder)
    except CatalogError as error:
        return _print_problems(error.problems)
    if problems := check_catalog(catalog):
        return _print_problems(problems)
    print(
        f"{len(catalog.technologies)} technologies, "
        f"{len(catalog.capabilities)} capabilities, "
        f"{len(catalog.patterns)} patterns"
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bearings")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="check the catalog and print every problem in it")
    parser.parse_args(argv)
    return _check(settings.catalog_dir)


if __name__ == "__main__":
    sys.exit(main())
