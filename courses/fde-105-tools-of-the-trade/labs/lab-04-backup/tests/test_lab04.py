"""Hidden acceptance tests for Lab 4: the backup that runs itself.

Archives are opened with tarfile, so the tests check real content rather than the presence of a
file. Rotation is tested by running the script four times in quick succession, which also
exercises the same-second naming rule.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
SCRIPT = LAB / "submission" / "backup.sh"

BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(BASH is None, reason="bash not found — install Git for Windows")


def to_bash(arg: str) -> str:
    """Git Bash wants /c/Users/..., not C:\\Users\\..., and tar treats backslashes as escapes."""
    match = re.match(r"^([A-Za-z]):[\\/](.*)$", arg)
    if not match:
        return arg
    rest = match.group(2).replace("\\", "/")
    return f"/{match.group(1).lower()}/{rest}"


def run(*args: str) -> subprocess.CompletedProcess:
    assert SCRIPT.exists(), "submission/backup.sh is missing"
    return subprocess.run(
        [BASH, to_bash(str(SCRIPT)), *(to_bash(a) for a in args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
    )


@pytest.fixture()
def folders(tmp_path: Path) -> tuple[Path, Path]:
    src = tmp_path / "source"
    (src / "reports").mkdir(parents=True)
    (src / "a.txt").write_text("alpha\n", encoding="utf-8")
    (src / "reports" / "day one.csv").write_text("date,total\n2026-11-01,10\n", encoding="utf-8")
    dest = tmp_path / "backup drive"
    return src, dest


def archives(dest: Path) -> list[Path]:
    return sorted((dest / "backups").glob("backup-*.tar.gz"))


def test_archive_contents_at_root(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    result = run(str(src), str(dest))
    assert result.returncode == 0, result.stderr
    assert result.stdout == "", "a backup must not print to stdout"

    found = archives(dest)
    assert len(found) == 1
    with tarfile.open(found[0]) as tar:
        names = [m.name.lstrip("./") for m in tar.getmembers()]
    assert "a.txt" in names
    assert "reports/day one.csv" in names
    assert not any(name.startswith("source/") for name in names), "archive the contents, not the folder"


def test_log_line_format(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    assert run(str(src), str(dest)).returncode == 0
    lines = (dest / "backup.log").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert re.fullmatch(r"\d{8}-\d{6} ok backup-\d{8}-\d{6}(-\d+)?\.tar\.gz", lines[0]), lines[0]


def test_rotation_keeps_three_newest(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    for _ in range(4):
        assert run(str(src), str(dest)).returncode == 0
    found = archives(dest)
    assert len(found) == 3, f"expected 3 archives, found {[p.name for p in found]}"
    log = (dest / "backup.log").read_text(encoding="utf-8").splitlines()
    assert len(log) == 4, "every run logs a line, even when an old archive is rotated out"
    kept = {p.name for p in found}
    logged = {line.split(" ")[2] for line in log}
    assert kept.issubset(logged)
    newest = log[-1].split(" ")[2]
    assert newest in kept, "the newest archive must never be rotated out"


def test_same_second_collision(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    for _ in range(3):
        assert run(str(src), str(dest)).returncode == 0
    names = [p.name for p in archives(dest)]
    assert len(set(names)) == 3
    assert len(names) == 3
    for path in archives(dest):
        with tarfile.open(path) as tar:
            assert "a.txt" in [m.name.lstrip("./") for m in tar.getmembers()], "an archive was truncated"


def test_missing_source(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    result = run(str(src / "nope"), str(dest))
    assert result.returncode == 66
    assert not (dest / "backups").exists() or archives(dest) == []
    assert "ok" not in (dest / "backup.log").read_text(encoding="utf-8") if (dest / "backup.log").exists() else True


def test_unwritable_destination(folders: tuple[Path, Path]) -> None:
    src, _ = folders
    blocker = src.parent / "file-not-a-dir"
    blocker.write_text("x", encoding="utf-8")
    result = run(str(src), str(blocker))
    assert result.returncode == 73


def test_usage(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    assert run().returncode == 64
    assert run(str(src)).returncode == 64
    assert run(str(src), str(dest), "extra").returncode == 64
    assert not (dest / "backups").exists(), "a usage error must not create anything"


def test_no_partial_files_left(folders: tuple[Path, Path]) -> None:
    src, dest = folders
    assert run(str(src), str(dest)).returncode == 0
    leftovers = [p.name for p in (dest / "backups").iterdir() if p.name.startswith(".partial")]
    assert leftovers == [], f"temporary files left behind: {leftovers}"


def test_script_is_strict() -> None:
    assert SCRIPT.exists(), "submission/backup.sh is missing"
    text = SCRIPT.read_text(encoding="utf-8")
    assert "set -euo pipefail" in text
    assert "mktemp" in text, "write to a temporary path, then move it into place"
    assert "trap" in text, "clean up the temporary file even when interrupted"
