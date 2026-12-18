"""A3 · Package, classes and tests — 15 points.

The brief asks for:

    linkcheck/
      __init__.py
      cli.py        # only parsing + printing
      checker.py    # only fetching + retry logic
      report.py     # only formatting
    tests/test_checker.py   (>= 8 pytest tests, no real network)

These checks are structural plus behavioural: the package must import, the
retry logic must be callable without a network, and your own tests must pass.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import submission, work_root

POINTS = 15


@pytest.fixture(scope="module")
def pkg() -> Path:
    path = work_root() / "A3" / "linkcheck"
    if not path.is_dir():
        pytest.skip(f"no package at {path} — A3 not attempted yet")
    return path


def test_package_has_the_required_modules(pkg):
    present = {p.name for p in pkg.glob("*.py")}
    for required in ("__init__.py", "cli.py", "checker.py", "report.py"):
        assert required in present, f"missing {required} in {pkg}"
    assert "__pycache__" not in present


def test_cli_module_does_not_fetch(pkg):
    source = (pkg / "cli.py").read_text(encoding="utf-8")
    forbidden = [n for n in ("requests.", "urlopen", "httpx.", "socket.") if n in source]
    assert not forbidden, (
        f"cli.py contains network calls ({forbidden}); the brief puts fetching in checker.py"
    )


def test_checker_does_not_format_output(pkg):
    source = (pkg / "checker.py").read_text(encoding="utf-8")
    assert "print(" not in source, "checker.py prints — output belongs in cli.py/report.py"


def test_retry_logic_is_importable_and_configurable(pkg):
    sys.path.insert(0, str(pkg.parent))
    try:
        module = __import__(f"{pkg.name}.checker", fromlist=["*"])
    except Exception as exc:  # noqa: BLE001
        pytest.fail(f"importing linkcheck.checker failed: {exc.__class__.__name__}: {exc}")
    finally:
        sys.path.pop(0)

    public = [n for n in dir(module) if not n.startswith("_")]
    assert public, "checker.py exposes nothing — expected at least a check/retry entry point"


def test_own_tests_exist_and_pass(pkg):
    tests_dir = work_root() / "A3" / "tests"
    if not tests_dir.is_dir():
        pytest.fail("no tests/ directory next to the package (brief requires >= 8 tests)")

    files = list(tests_dir.glob("test_*.py"))
    assert files, "tests/ exists but has no test_*.py files"

    count = 0
    for f in files:
        count += len(re.findall(r"^def test_", f.read_text(encoding="utf-8"), flags=re.MULTILINE))
    assert count >= 8, f"found {count} tests; the brief requires at least 8"

    proc = subprocess.run(
        [sys.executable, "-m", "pytest", str(tests_dir), "-q"],
        capture_output=True,
        text=True,
        timeout=180,
        cwd=str(work_root() / "A3"),
    )
    assert proc.returncode == 0, f"your own test suite fails:\n{proc.stdout[-2000:]}"


def test_own_tests_do_not_hit_the_network(pkg):
    tests_dir = work_root() / "A3" / "tests"
    if not tests_dir.is_dir():
        pytest.skip("no tests dir")
    offenders = []
    for f in tests_dir.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        if re.search(r"\b(urlopen|requests\.(get|post)|httpx\.)", text) and "mock" not in text.lower():
            offenders.append(f.name)
    assert not offenders, (
        f"{offenders} appear to make real network calls; use unittest.mock per the brief"
    )
