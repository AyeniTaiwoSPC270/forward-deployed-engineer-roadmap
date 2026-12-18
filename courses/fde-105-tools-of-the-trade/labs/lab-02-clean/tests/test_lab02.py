"""Hidden acceptance tests for Lab 2: cleaning a customer CSV.

Everything is checked against real files in a temporary directory, including the exact bytes of
the output, because the next tool in the chain is a parser and not a human.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
SCRIPT = LAB / "submission" / "clean.sh"

BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(BASH is None, reason="bash not found — install Git for Windows")

MESSY = (
    "Date, Amount ,Customer\r\n"
    "2026-11-01, 1200 ,Acme Ltd\r\n"
    "2026-11-02,900, Beta Corp\r\n"
    "2026-11-03,,Gamma\r\n"
    "2026-11-04,1500 ,Acme Ltd\r\n"
)

CLEAN = (
    "date,amount,customer\n"
    "2026-11-01,1200,Acme Ltd\n"
    "2026-11-02,900,Beta Corp\n"
    "2026-11-04,1500,Acme Ltd\n"
)


def run(*args: str) -> subprocess.CompletedProcess:
    assert SCRIPT.exists(), "submission/clean.sh is missing"
    return subprocess.run(
        [BASH, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
    )


@pytest.fixture()
def messy(tmp_path: Path) -> Path:
    path = tmp_path / "messy.csv"
    path.write_bytes(MESSY.encode("utf-8"))
    return path


def test_output_is_exact(messy: Path, tmp_path: Path) -> None:
    out = tmp_path / "clean.csv"
    result = run(str(messy), str(out))
    assert result.returncode == 0, result.stderr
    assert out.read_bytes() == CLEAN.encode("utf-8")


def test_counts_on_stderr_and_silent_stdout(messy: Path, tmp_path: Path) -> None:
    out = tmp_path / "clean.csv"
    result = run(str(messy), str(out))
    assert result.stdout.strip() == ""
    assert "kept: 3" in result.stderr
    assert "dropped: 1" in result.stderr


def test_four_column_header(tmp_path: Path) -> None:
    src = tmp_path / "wide.csv"
    src.write_text("Date, Amount ,Customer , Currency\n2026-11-01,10,A,,NGN\n", encoding="utf-8")
    out = tmp_path / "wide-clean.csv"
    result = run(str(src), str(out))
    assert result.returncode == 0, result.stderr
    assert out.read_text(encoding="utf-8").splitlines()[0] == "date,amount,customer,currency"


def test_invalid_amounts_dropped(tmp_path: Path) -> None:
    src = tmp_path / "bad.csv"
    src.write_text(
        "Date,Amount,Customer\n"
        "2026-11-01,,Empty\n"
        "2026-11-01,abc,Word\n"
        "2026-11-01,0,Zero\n"
        "2026-11-01,-5,Negative\n"
        "2026-11-01,12.50,Decimal\n",
        encoding="utf-8",
    )
    out = tmp_path / "bad-clean.csv"
    result = run(str(src), str(out))
    assert result.returncode == 0, result.stderr
    lines = out.read_text(encoding="utf-8").splitlines()
    assert lines[1:] == ["2026-11-01,12.50,Decimal"], lines
    assert "kept: 1" in result.stderr
    assert "dropped: 4" in result.stderr


def test_missing_input_creates_nothing(tmp_path: Path) -> None:
    out = tmp_path / "never.csv"
    result = run(str(tmp_path / "ghost.csv"), str(out))
    assert result.returncode == 66
    assert not out.exists(), "a failed run must not leave an output file"


def test_unwritable_output(tmp_path: Path, messy: Path) -> None:
    result = run(str(messy), str(tmp_path / "no" / "such" / "dir" / "out.csv"))
    assert result.returncode == 73


def test_usage(tmp_path: Path, messy: Path) -> None:
    assert run().returncode == 64
    assert run(str(messy)).returncode == 64
    assert run(str(messy), str(tmp_path / "a.csv"), "extra").returncode == 64


def test_overwrites_existing_output(tmp_path: Path, messy: Path) -> None:
    out = tmp_path / "clean.csv"
    out.write_text("stale content here\n", encoding="utf-8")
    result = run(str(messy), str(out))
    assert result.returncode == 0
    assert out.read_bytes() == CLEAN.encode("utf-8"), "output must be replaced, not appended"


def test_script_is_strict() -> None:
    assert SCRIPT.exists(), "submission/clean.sh is missing"
    text = SCRIPT.read_text(encoding="utf-8")
    assert "set -euo pipefail" in text, "the six-line header is part of the brief"
    assert "mktemp" in text, "write to a temporary file and move it into place"
