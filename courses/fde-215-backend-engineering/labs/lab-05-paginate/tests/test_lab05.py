"""Hidden tests for FDE-215 Lab 5 — paginate.py."""

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "paginate.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/paginate.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def page(tmp_path, rows, limit, cursor=None):
    payload = {"rows": rows, "limit": limit, "cursor": cursor}
    target = tmp_path / "input.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    proc = run(target)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def fails(tmp_path, rows, limit, cursor=None):
    payload = {"rows": rows, "limit": limit, "cursor": cursor}
    target = tmp_path / "input.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    return run(target).returncode


def row(rid, when, **extra):
    return {"id": rid, "created_at": when, **extra}


FIVE = [
    row(1, "2026-01-01T00:00:00Z", title="one"),
    row(2, "2026-01-02T00:00:00Z", title="two"),
    row(3, "2026-01-03T00:00:00Z", title="three"),
    row(4, "2026-01-04T00:00:00Z", title="four"),
    row(5, "2026-01-05T00:00:00Z", title="five"),
]


def decode(cursor):
    raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4))
    return json.loads(raw.decode("utf-8"))


def test_first_page_is_newest_first(tmp_path):
    out = page(tmp_path, FIVE, 2)
    assert [r["id"] for r in out["items"]] == [5, 4]
    assert out["has_more"] is True


def test_rows_are_sorted_even_when_input_is_not(tmp_path):
    shuffled = [FIVE[2], FIVE[0], FIVE[4], FIVE[1], FIVE[3]]
    out = page(tmp_path, shuffled, 3)
    assert [r["id"] for r in out["items"]] == [5, 4, 3]


def test_next_cursor_points_at_the_last_returned_row(tmp_path):
    out = page(tmp_path, FIVE, 2)
    assert decode(out["next"]) == {"t": "2026-01-04T00:00:00Z", "i": 4}


def test_cursor_is_url_safe_and_unpadded(tmp_path):
    cursor = page(tmp_path, FIVE, 2)["next"]
    assert "=" not in cursor
    assert "+" not in cursor and "/" not in cursor


def test_second_page_continues_after_the_cursor(tmp_path):
    first = page(tmp_path, FIVE, 2)
    second = page(tmp_path, FIVE, 2, first["next"])
    assert [r["id"] for r in second["items"]] == [3, 2]
    assert second["has_more"] is True


def test_last_page_has_no_next(tmp_path):
    third = page(tmp_path, FIVE, 2, page(tmp_path, FIVE, 2, page(tmp_path, FIVE, 2)["next"])["next"])
    assert [r["id"] for r in third["items"]] == [1]
    assert third["next"] is None
    assert third["has_more"] is False


def test_exact_page_size_is_not_a_has_more(tmp_path):
    out = page(tmp_path, FIVE[:2], 2)
    assert out["has_more"] is False
    assert out["next"] is None


def test_empty_row_set(tmp_path):
    assert page(tmp_path, [], 10) == {"items": [], "next": None, "has_more": False}


def test_walking_pages_visits_every_row_once(tmp_path):
    seen, cursor = [], None
    for _ in range(10):
        out = page(tmp_path, FIVE, 2, cursor)
        seen += [r["id"] for r in out["items"]]
        if not out["has_more"]:
            break
        cursor = out["next"]
    assert seen == [5, 4, 3, 2, 1]


def test_ties_are_broken_by_id_descending(tmp_path):
    rows = [row(1, "2026-02-01T00:00:00Z"), row(3, "2026-02-01T00:00:00Z"),
            row(2, "2026-02-01T00:00:00Z")]
    assert [r["id"] for r in page(tmp_path, rows, 3)["items"]] == [3, 2, 1]


def test_tie_split_across_pages_loses_nothing(tmp_path):
    rows = [row(1, "2026-02-01T00:00:00Z"), row(2, "2026-02-01T00:00:00Z"),
            row(3, "2026-02-01T00:00:00Z")]
    first = page(tmp_path, rows, 1)
    second = page(tmp_path, rows, 1, first["next"])
    assert [r["id"] for r in first["items"]] == [3]
    assert [r["id"] for r in second["items"]] == [2]


def test_cursor_after_the_last_row_is_empty(tmp_path):
    out = page(tmp_path, FIVE, 10, "eyJpIjoxLCJ0IjoiMjAyNi0wMS0wMVQwMDowMDowMFoifQ")
    assert out == {"items": [], "next": None, "has_more": False}


def test_all_fields_are_preserved(tmp_path):
    out = page(tmp_path, FIVE, 1)
    assert out["items"][0] == FIVE[4]


def test_limit_one_walks_cleanly(tmp_path):
    first = page(tmp_path, FIVE, 1)
    second = page(tmp_path, FIVE, 1, first["next"])
    assert first["items"][0]["id"] == 5
    assert second["items"][0]["id"] == 4


def test_limit_must_be_a_positive_integer(tmp_path):
    assert fails(tmp_path, FIVE, 0) == 65
    assert fails(tmp_path, FIVE, -1) == 65


def test_limit_is_capped(tmp_path):
    assert fails(tmp_path, FIVE, 101) == 65


def test_limit_must_not_be_a_string_or_bool(tmp_path):
    assert fails(tmp_path, FIVE, "2") == 65
    assert fails(tmp_path, FIVE, True) == 65


def test_garbage_cursor_is_65(tmp_path):
    assert fails(tmp_path, FIVE, 2, "not base64!!") == 65


def test_cursor_with_bad_json_payload_is_65(tmp_path):
    payload = base64.urlsafe_b64encode(b"<xml/>").decode().rstrip("=")
    assert fails(tmp_path, FIVE, 2, payload) == 65


def test_cursor_missing_keys_is_65(tmp_path):
    payload = base64.urlsafe_b64encode(b'{"t":"2026-01-01"}').decode().rstrip("=")
    assert fails(tmp_path, FIVE, 2, payload) == 65


def test_cursor_with_string_id_is_65(tmp_path):
    payload = base64.urlsafe_b64encode(b'{"t":"2026-01-01","i":"4"}').decode().rstrip("=")
    assert fails(tmp_path, FIVE, 2, payload) == 65


def test_cursor_of_empty_string_is_65(tmp_path):
    assert fails(tmp_path, FIVE, 2, "") == 65


def test_row_without_id_is_65(tmp_path):
    assert fails(tmp_path, [{"created_at": "2026-01-01T00:00:00Z"}], 2) == 65


def test_row_with_non_integer_id_is_65(tmp_path):
    assert fails(tmp_path, [row("7", "2026-01-01T00:00:00Z")], 2) == 65


def test_row_without_created_at_is_65(tmp_path):
    assert fails(tmp_path, [{"id": 1}], 2) == 65


def test_usage_error_is_64():
    assert run().returncode == 64


def test_bad_json_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text("{oops", encoding="utf-8")
    assert run(target).returncode == 65
