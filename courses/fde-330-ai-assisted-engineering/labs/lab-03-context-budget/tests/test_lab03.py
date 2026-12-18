import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import context  # noqa: E402


def files():
    return [
        {"path": "b.py", "text": "x" * 400, "priority": 1},
        {"path": "a.py", "text": "y" * 800, "priority": 5},
        {"path": "c.py", "text": "z" * 400, "priority": 1},
    ]


def test_estimate_tokens():
    assert context.estimate_tokens("abcd") == 1


def test_estimate_tokens_rounds_up():
    assert context.estimate_tokens("abcde") == 2


def test_estimate_rejects_non_string():
    with pytest.raises(ValueError):
        context.estimate_tokens(None)


def test_dedupe_keeps_first():
    result = context.dedupe([{"path": "a", "text": "1"}, {"path": "a", "text": "2"}])
    assert len(result) == 1
    assert result[0]["text"] == "1"


def test_dedupe_requires_path():
    with pytest.raises(ValueError):
        context.dedupe([{"text": "x"}])


def test_pack_prioritises():
    result = context.pack(files(), budget=200)
    assert [item["path"] for item in result["included"]][0] == "a.py"


def test_pack_skips_overflow():
    result = context.pack(files(), budget=100)
    assert len(result["included"]) == 1
    assert result["included"][0]["tokens"] == 100


def test_pack_never_exceeds_budget():
    result = context.pack(files(), budget=50)
    assert result["used"] == 0
    assert len(result["skipped"]) == 3


def test_pack_reports_used():
    result = context.pack(files(), budget=500)
    assert result["used"] == 400


def test_pack_rejects_bad_budget():
    with pytest.raises(ValueError):
        context.pack(files(), budget=0)


def test_chunk_by_lines():
    text = ("a" * 40 + "\n") * 4
    chunks = context.chunk(text, 11)
    assert len(chunks) > 1
    assert "".join(chunks) == text


def test_chunk_single_line_over_budget_is_kept():
    chunks = context.chunk("a" * 400, 5)
    assert len(chunks) == 1


def test_chunk_rejects_empty():
    with pytest.raises(ValueError):
        context.chunk("", 10)


def test_chunk_rejects_bad_limit():
    with pytest.raises(ValueError):
        context.chunk("text", 0)
