"""Shared fixtures for the FDE-110 auto-graded suite.

The suite never imports student code at collection time: a missing or broken
submission must produce a clear skip/failure against one assignment, not an
import error that hides everything else.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest


def work_root() -> Path:
    """Where the student's submissions live."""
    env = os.environ.get("FDE_WORK")
    if env:
        return Path(env).expanduser().resolve()
    # tests/ -> course dir -> work/<CODE>
    return (Path(__file__).resolve().parent.parent.parent.parent / "work" / "FDE-110").resolve()


def submission(sub_id: str, filename: str) -> Path:
    """Path to a submitted file, e.g. submission("A1", "wrangle.py")."""
    path = work_root() / sub_id / filename
    if not path.exists():
        pytest.skip(f"no submission at {path} — {sub_id} not attempted yet")
    return path


def load_module(sub_id: str, filename: str, module_name: str):
    """Import a submitted module from a file path."""
    path = submission(sub_id, filename)
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        pytest.fail(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001 - report, don't explode the session
        pytest.fail(f"{path} raised on import: {exc.__class__.__name__}: {exc}")
    return module


@pytest.fixture(scope="session")
def sales_csv(tmp_path_factory) -> Path:
    """A small, deliberately awkward sales file.

    Contains: a blank line, a row with a non-numeric amount, mixed-case region
    names and an out-of-order date. A1 must survive all four.
    """
    path = tmp_path_factory.mktemp("fixtures") / "sales.csv"
    path.write_text(
        "date,region,amount\n"
        "2027-01-05,North,120.50\n"
        "2027-01-06,south,80.00\n"
        "\n"
        "2027-01-07,NORTH,99.99\n"
        "2027-01-08,East,not-a-number\n"
        "2026-12-31,West,45.00\n"
        "2027-02-01,North,10.00\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture(scope="session")
def tickets_csv(tmp_path_factory) -> Path:
    """A tidy file for datapeek's type inference and streaming checks."""
    path = tmp_path_factory.mktemp("fixtures") / "tickets.csv"
    lines = ["id,status,priority,created,title"]
    statuses = ["open", "closed", "pending"]
    for i in range(1, 501):
        lines.append(
            f"{i},{statuses[i % 3]},{1 + i % 4},2027-03-{1 + i % 28:02d},Ticket number {i}"
        )
    lines.append("")  # trailing newline
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


@pytest.fixture(scope="session")
def messy_csv(tmp_path_factory) -> Path:
    """Duplicates, nulls and mixed types — used for P1's null/duplicate counts."""
    path = tmp_path_factory.mktemp("fixtures") / "messy.csv"
    path.write_text(
        "id,name,score\n"
        "1,Ada,10\n"
        "2,,20\n"
        "2,,20\n"
        "3,Grace,\n"
        "4,Alan,30\n"
        "4,Alan,30\n"
        "5,Edsger,40\n",
        encoding="utf-8",
    )
    return path
