"""Hidden tests for FDE-110 Lab 1 — sysinfo.sh.

Run from the lab directory:  python -m pytest tests/ -q
The script under test is expected at submission/sysinfo.sh.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "sysinfo.sh"
FIXTURES = LAB / "fixtures"


def bash() -> str:
    found = shutil.which("bash")
    if not found:
        pytest.skip("bash not available")
    return found


def run(*args, cwd=None):
    proc = subprocess.run(
        [bash(), str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(cwd or LAB),
    )
    return proc


def make_root(tmp_path: Path, *, drop=None, mem_kb=8058984, cores=8) -> Path:
    root = tmp_path / "root"
    (root / "proc").mkdir(parents=True)
    (root / "etc").mkdir()
    (root / "proc" / "cpuinfo").write_text(
        "".join(
            f"processor\t: {i}\nmodel name\t: Test CPU\n\n" for i in range(cores)
        ),
        encoding="utf-8",
    )
    (root / "proc" / "meminfo").write_text(
        f"MemTotal:        {mem_kb} kB\nMemFree:  0 kB\n", encoding="utf-8"
    )
    (root / "etc" / "os-release").write_text(
        'NAME="TestOS"\nPRETTY_NAME="TestOS 1.0 (Fake)"\nID=testos\n', encoding="utf-8"
    )
    (root / "df.txt").write_text(
        "Filesystem 1024-blocks Used Available Capacity Mounted on\n"
        "/dev/sda1 100000000 60000000 40000000 60% /\n"
        "/dev/sdb1 1000000 0 1000000 0% /data\n",
        encoding="utf-8",
    )
    if drop:
        (root / drop).unlink()
    return root


def lines(stdout: str):
    return stdout.rstrip("\n").split("\n")


def test_script_exists_and_is_executable():
    assert SCRIPT.is_file(), "expected submission/sysinfo.sh"
    text = SCRIPT.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env bash")
    assert "set -euo pipefail" in text


def test_laptop_fixture_exact_values():
    proc = run(FIXTURES / "laptop")
    assert proc.returncode == 0, proc.stderr
    out = lines(proc.stdout)
    assert len(out) == 5
    assert out[0].startswith("host\t") and len(out[0]) > 5
    assert out[1] == "os\tUbuntu 24.04.1 LTS"
    assert out[2] == "cores\t8"
    assert out[3] == "mem_mb\t7680"          # 7864320 // 1024
    assert out[4] == "disk_free_mb\t39062"   # 40000000 // 1024


def test_exactly_one_tab_per_line():
    proc = run(FIXTURES / "laptop")
    for line in lines(proc.stdout):
        assert line.count("\t") == 1, f"expected label<TAB>value, got {line!r}"
        assert not line.endswith(" ")


def test_checks_line_on_stderr_only():
    proc = run(FIXTURES / "laptop")
    assert proc.stderr.strip() == "checks: 5"
    assert "checks:" not in proc.stdout


def test_counts_more_cores_and_rounds_down(tmp_path):
    root = make_root(tmp_path, cores=4, mem_kb=3 * 1024 + 1023)
    proc = run(root)
    out = dict(line.split("\t") for line in lines(proc.stdout))
    assert out["cores"] == "4"
    assert out["mem_mb"] == "3"   # 4095 kB / 1024 -> 3


def test_second_argument_is_a_usage_error():
    proc = run(FIXTURES / "laptop", "extra")
    assert proc.returncode == 64
    assert proc.stdout == ""


def test_root_not_a_directory():
    proc = run(FIXTURES / "laptop" / "proc" / "cpuinfo")
    assert proc.returncode == 66
    assert proc.stdout == ""


@pytest.mark.parametrize("drop", ["proc/meminfo", "proc/cpuinfo", "etc/os-release", "df.txt"])
def test_missing_input_file_fails_cleanly(tmp_path, drop):
    root = make_root(tmp_path, drop=drop)
    proc = run(root)
    assert proc.returncode == 66
    assert proc.stdout == "", "a partial report is worse than none"
    assert proc.stderr.strip() != ""


def test_command_substitution_does_not_swallow_failure(tmp_path):
    # An unreadable df.txt (non-numeric column) must fail, not print disk_free_mb 0.
    root = make_root(tmp_path)
    (root / "df.txt").write_text("Filesystem 1024-blocks Used Available Capacity Mounted on\n/dev/sda1 x y z 60% /\n")
    proc = run(root)
    assert proc.returncode == 66
    assert proc.stdout == ""
