"""Acceptance tests for Lab 0: the environment must be real, not aspirational."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SUB = HERE.parent / "submission"
DATA = SUB / "environment.json"
NOTES = SUB / "environment.md"

KEYS = {
    "python_version", "python_executable", "pip_version", "pytest_version",
    "git_version", "venv_activated", "os", "ram_gb", "disk_free_gb",
    "editor", "python_in_path", "github_push_works",
}


@pytest.fixture(scope="module")
def data() -> dict:
    if not DATA.exists():
        pytest.fail("submission/environment.json is missing")
    return json.loads(DATA.read_text(encoding="utf-8"))


def test_all_keys_present(data: dict) -> None:
    missing = KEYS - set(data)
    assert not missing, f"missing keys: {sorted(missing)}"


def test_python_version_looks_real(data: dict) -> None:
    assert re.match(r"^3\.(1[0-9]|[89])\.\d+", str(data["python_version"])), (
        "python_version should look like 3.12.4"
    )


def test_executable_is_absolute(data: dict) -> None:
    exe = str(data["python_executable"])
    assert ("/" in exe or "\\" in exe), "python_executable must be a path, not a bare name"


def test_venv_is_true(data: dict) -> None:
    assert data["venv_activated"] is True, "run the commands inside an activated virtualenv"


def test_push_works(data: dict) -> None:
    assert data["github_push_works"] is True, "push one commit to a repository you created"


def test_notes_exist_and_name_a_fix() -> None:
    assert NOTES.exists(), "submission/environment.md is missing"
    text = NOTES.read_text(encoding="utf-8").lower()
    assert ".venv" in text or "virtual" in text, "name your virtual environment path"
    assert len(text.split()) >= 120, "three sections, not three lines"


def test_ram_and_disk_are_numbers(data: dict) -> None:
    assert isinstance(data["ram_gb"], (int, float)) and data["ram_gb"] >= 1
    assert isinstance(data["disk_free_gb"], (int, float)) and data["disk_free_gb"] >= 1
