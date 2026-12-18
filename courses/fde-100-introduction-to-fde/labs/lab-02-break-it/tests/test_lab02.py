"""Hidden acceptance tests for Lab 2: six reproducible failures."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent / "submission" / "errors.py"
NOTES = HERE.parent / "submission" / "errors.md"


def load():
    if not MODULE.exists():
        pytest.fail("submission/errors.py is missing")
    spec = importlib.util.spec_from_file_location("lab02_errors", MODULE)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:            # noqa: BLE001 - import must not execute failures
        pytest.fail(f"errors.py raised on import ({exc!r}); move the failing code inside functions")
    return mod


@pytest.fixture(scope="module")
def mod():
    return load()


def test_has_six_functions(mod) -> None:
    expected = {"missing_name", "bad_types", "missing_key", "missing_file",
                "divide_by_zero", "wrong_answer"}
    names = {n for n in dir(mod) if not n.startswith("_")}
    assert expected <= names, f"missing functions: {sorted(expected - names)}"


def test_no_exception_handling() -> None:
    import re

    code = []
    in_doc = False
    for line in MODULE.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.count('"""') == 1:          # toggle a multi-line docstring
            in_doc = not in_doc
            continue
        if in_doc or stripped.startswith("#"):
            continue
        code.append(line)
    body = "\n".join(code)
    assert not re.search(r"^\s*(try|except)\b", body, re.M), (
        "the lab forbids catching exceptions — remove the try/except"
    )


@pytest.mark.parametrize("fn,exc", [
    ("missing_name", NameError),
    ("bad_types", TypeError),
    ("missing_key", KeyError),
    ("missing_file", FileNotFoundError),
    ("divide_by_zero", ZeroDivisionError),
])
def test_raises_expected(mod, fn, exc) -> None:
    with pytest.raises(exc):
        getattr(mod, fn)()


def test_wrong_answer_is_wrong(mod) -> None:
    assert mod.wrong_answer(2, 3) == -1
    assert mod.wrong_answer(10, 4) == 6


def test_notes_complete() -> None:
    assert NOTES.exists(), "submission/errors.md is missing"
    text = NOTES.read_text(encoding="utf-8").lower()
    for name in ("nameerror", "typeerror", "keyerror", "filenotfounderror",
                 "zerodivisionerror", "wrong_answer"):
        assert name in text, f"errors.md does not discuss {name}"
    assert "traceback" in text, "paste the real tracebacks"


def test_notes_answer_the_question() -> None:
    text = NOTES.read_text(encoding="utf-8").lower()
    assert "test" in text and ("person" in text or "human" in text), (
        "answer which failures a test catches and which only a person would notice"
    )
