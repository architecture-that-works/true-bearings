"""The bearings command line (src/main.py), on this repository's own catalog."""

import re
import subprocess
import sys

from src.config import settings
from src.main import main


def test_check_passes_on_the_repository_and_counts_what_is_on_disk(capsys):
    folder = settings.catalog_dir
    capabilities = (folder / "capabilities.yaml").read_text(encoding="utf-8")
    counts = (
        len(list(folder.glob("technologies/*.yaml"))),
        len(re.findall(r"^- id:", capabilities, re.MULTILINE)),
        len(list(folder.glob("patterns/*.yaml"))),
    )

    code = main(["check"])

    expected = "{} technologies, {} capabilities, {} patterns\n".format(*counts)
    assert (code, capsys.readouterr().out) == (0, expected)


def test_module_start_without_a_command_is_a_usage_error():
    command = [sys.executable, "-m", "src.main"]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert "usage: bearings" in result.stderr
