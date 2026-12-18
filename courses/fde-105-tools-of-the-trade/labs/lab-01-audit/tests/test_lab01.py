"""Hidden acceptance tests for Lab 1: the inventory audit.

The tests run the learner's shell script against temporary trees with known sizes, so the
mark is about behaviour. Bash is required; the programme assumes Git Bash on Windows.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
SCRIPT = LAB / "submission" / "audit.sh"

BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(BASH is None, reason="bash not found — install Git for Windows")


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    assert SCRIPT.exists(), "submission/audit.sh is missing"
    return subprocess.run(
        [BASH, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(cwd or LAB),
    )


def write(path: Path, size: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    return path


@pytest.fixture()
def tree(tmp_path: Path) -> Path:
    root = tmp_path / "customer"
    write(root / "big" / "report.pdf", 2048)
    write(root / "deep" / "nested" / "data.bin", 100)
    write(root / "small.txt", 10)
    write(root / "spaced name.txt", 7)
    write(root / "empty.txt", 0)
    write(root / "tie-a.txt", 33)
    write(root / "tie-b.txt", 33)
    write(root / ".git" / "objects" / "aa" / "bigblob", 999_999)
    write(root / ".git" / "config", 5)
    return root


def parse(out: str) -> list[tuple[int, str]]:
    rows = []
    for line in out.splitlines():
        assert "\t" in line, f"stdout line has no tab separator: {line!r}"
        size, path = line.split("\t", 1)
        rows.append((int(size), path))
    return rows


def test_lines_and_order(tree: Path) -> None:
    result = run(str(tree))
    assert result.returncode == 0
    assert parse(result.stdout) == [
        (2048, "big/report.pdf"),
        (100, "deep/nested/data.bin"),
        (33, "tie-a.txt"),
        (33, "tie-b.txt"),
        (10, "small.txt"),
        (7, "spaced name.txt"),
        (0, "empty.txt"),
    ]


def test_summary_on_stderr_only(tree: Path) -> None:
    result = run(str(tree))
    assert "files:" not in result.stdout, "the summary must not pollute stdout"
    assert "bytes:" not in result.stdout
    assert "files: 7" in result.stderr
    assert "bytes: 2231" in result.stderr


def test_git_directory_excluded_at_depth(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    write(root / "src" / "main.py", 12)
    write(root / "modules" / ".git" / "objects" / "pack" / "data", 5000)
    result = run(str(root))
    assert "999999" not in result.stdout
    assert result.stdout.strip() == "12\tsrc/main.py", result.stdout


def test_empty_directory(tmp_path: Path) -> None:
    root = tmp_path / "empty"
    root.mkdir()
    result = run(str(root))
    assert result.returncode == 0
    assert result.stdout.strip() == ""
    assert "files: 0" in result.stderr
    assert re.search(r"bytes:\s*0", result.stderr)


def test_usage_and_exit_codes(tmp_path: Path) -> None:
    no_args = run()
    assert no_args.returncode == 64
    assert "usage" in no_args.stderr.lower()

    too_many = run("a", "b")
    assert too_many.returncode == 64

    not_a_dir = run(str(tmp_path / "nope"))
    assert not_a_dir.returncode == 66
    assert not_a_dir.stdout.strip() == ""


def test_paths_with_spaces(tmp_path: Path) -> None:
    root = tmp_path / "customer files"
    write(root / "annual report.pdf", 400)
    result = run(str(root))
    assert result.returncode == 0
    assert parse(result.stdout) == [(400, "annual report.pdf")]


def test_runs_from_another_directory(tmp_path: Path, tree: Path) -> None:
    result = run(str(tree), cwd=tmp_path)
    assert result.returncode == 0
    assert parse(result.stdout)[0] == (2048, "big/report.pdf")


def test_script_is_strict() -> None:
    assert SCRIPT.exists(), "submission/audit.sh is missing"
    text = SCRIPT.read_text(encoding="utf-8")
    assert "set -euo pipefail" in text, "the six-line header is part of the brief"
    assert not re.search(r"for\s+\w+\s+in\s+\$\(ls", text), "never loop over $(ls)"
