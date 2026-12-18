"""Hidden tests for FDE-205 Lab 5 — parse.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "parse.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/parse.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def parse(tmp_path, schema, data):
    s = tmp_path / "schema.json"
    d = tmp_path / "data.json"
    s.write_text(json.dumps(schema), encoding="utf-8")
    d.write_text(json.dumps(data), encoding="utf-8")
    proc = run(s, d)
    return proc, json.loads(proc.stdout) if proc.stdout.strip() else None


def codes(out):
    return [(e["path"], e["code"]) for e in out["errors"]]


STRING = {"type": "string"}
INTEGER = {"type": "integer"}


# --- success paths -----------------------------------------------------------

def test_valid_object_round_trips_the_value(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING, "total": INTEGER}}
    proc, out = parse(tmp_path, schema, {"id": "o-1", "total": 250})
    assert proc.returncode == 0
    assert out == {"ok": True, "value": {"id": "o-1", "total": 250}}


def test_empty_object_is_valid(tmp_path):
    proc, out = parse(tmp_path, {"type": "object", "fields": {}}, {})
    assert proc.returncode == 0
    assert out["value"] == {}


def test_null_and_boolean(tmp_path):
    schema = {"type": "object", "fields": {"a": {"type": "null"}, "b": {"type": "boolean"}}}
    proc, out = parse(tmp_path, schema, {"a": None, "b": False})
    assert proc.returncode == 0
    assert out["value"] == {"a": None, "b": False}


def test_optional_field_may_be_absent(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING, "note": STRING}, "optional": ["note"]}
    proc, out = parse(tmp_path, schema, {"id": "x"})
    assert proc.returncode == 0


def test_additional_properties_are_allowed_by_default(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING}}
    proc, _ = parse(tmp_path, schema, {"id": "x", "extra": 1})
    assert proc.returncode == 0


# --- type errors -------------------------------------------------------------

def test_wrong_string_type_names_the_field(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING}}
    proc, out = parse(tmp_path, schema, {"id": 4})
    assert proc.returncode == 65
    assert codes(out) == [("$.id", "expected-string")]


def test_integer_rejects_a_fraction(tmp_path):
    proc, out = parse(tmp_path, INTEGER, 1.5)
    assert codes(out) == [("$", "expected-integer")]


def test_integer_rejects_a_boolean(tmp_path):
    proc, out = parse(tmp_path, INTEGER, True)
    assert codes(out) == [("$", "expected-integer")]


def test_number_accepts_an_integer(tmp_path):
    proc, out = parse(tmp_path, {"type": "number"}, 3)
    assert proc.returncode == 0
    assert out["value"] == 3


def test_missing_required_field(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING, "total": INTEGER}}
    proc, out = parse(tmp_path, schema, {"id": "x"})
    assert codes(out) == [("$.total", "missing")]


def test_unexpected_field_when_additional_is_false(tmp_path):
    schema = {"type": "object", "fields": {"id": STRING}, "additional": False}
    proc, out = parse(tmp_path, schema, {"id": "x", "extra": 1})
    assert codes(out) == [("$.extra", "unexpected")]


# --- constraints -------------------------------------------------------------

def test_enum_membership(tmp_path):
    schema = {"type": "string", "enum": ["open", "closed"]}
    proc, out = parse(tmp_path, schema, "pending")
    assert codes(out) == [("$", "enum")]
    proc, _ = parse(tmp_path, schema, "open")
    assert proc.returncode == 0


def test_string_length_bounds(tmp_path):
    schema = {"type": "string", "min_length": 3, "max_length": 5}
    assert codes(parse(tmp_path, schema, "ab")[1]) == [("$", "min-length")]
    assert codes(parse(tmp_path, schema, "abcdef")[1]) == [("$", "max-length")]


def test_integer_bounds(tmp_path):
    schema = {"type": "integer", "min": 0, "max": 100}
    assert codes(parse(tmp_path, schema, -1)[1]) == [("$", "min")]
    assert codes(parse(tmp_path, schema, 101)[1]) == [("$", "max")]


def test_number_bounds_apply_to_floats(tmp_path):
    proc, out = parse(tmp_path, {"type": "number", "min": 0.5}, 0.4)
    assert codes(out) == [("$", "min")]


# --- arrays and nesting ------------------------------------------------------

def test_array_item_path_uses_an_index(tmp_path):
    schema = {"type": "array", "items": INTEGER}
    proc, out = parse(tmp_path, schema, [1, "two", 3])
    assert codes(out) == [("$[1]", "expected-integer")]


def test_array_length_bounds(tmp_path):
    schema = {"type": "array", "items": INTEGER, "min_items": 2, "max_items": 3}
    assert codes(parse(tmp_path, schema, [1])[1]) == [("$", "min-items")]
    assert codes(parse(tmp_path, schema, [1, 2, 3, 4])[1]) == [("$", "max-items")]


def test_nested_paths_and_multiple_errors_are_sorted(tmp_path):
    schema = {"type": "object", "fields": {
        "items": {"type": "array", "items": {"type": "object", "fields": {
            "name": STRING, "price": INTEGER}}},
        "owner": {"type": "object", "fields": {"email": STRING}},
    }}
    proc, out = parse(tmp_path, schema, {
        "items": [{"name": 1, "price": 2}, {"name": "x", "price": "free"}],
        "owner": {},
    })
    assert proc.returncode == 65
    assert codes(out) == [
        ("$.items[0].name", "expected-string"),
        ("$.items[1].price", "expected-integer"),
        ("$.owner.email", "missing"),
    ]


def test_expected_array_and_expected_object(tmp_path):
    assert codes(parse(tmp_path, {"type": "array", "items": INTEGER}, "no")[1]) == [("$", "expected-array")]
    assert codes(parse(tmp_path, {"type": "object", "fields": {}}, [])[1]) == [("$", "expected-object")]


# --- unions ------------------------------------------------------------------

def test_union_accepts_a_matching_member(tmp_path):
    schema = {"type": "union", "of": [STRING, INTEGER]}
    proc, out = parse(tmp_path, schema, 7)
    assert proc.returncode == 0
    assert out["value"] == 7


def test_union_object_member_errors_are_not_leaked(tmp_path):
    schema = {"type": "union", "of": [STRING, {"type": "object", "fields": {"id": STRING}}]}
    proc, out = parse(tmp_path, schema, {"id": "x"})
    assert proc.returncode == 0


def test_union_with_no_match_reports_one_error(tmp_path):
    schema = {"type": "union", "of": [STRING, INTEGER]}
    proc, out = parse(tmp_path, schema, True)
    assert codes(out) == [("$", "union")]


# --- contract ----------------------------------------------------------------

def test_usage_error_without_two_arguments():
    assert run().returncode == 64


def test_invalid_schema_exits_65_with_empty_stdout(tmp_path):
    s = tmp_path / "schema.json"
    d = tmp_path / "data.json"
    s.write_text(json.dumps({"type": "date"}), encoding="utf-8")
    d.write_text("{}", encoding="utf-8")
    proc = run(s, d)
    assert proc.returncode == 65
    assert proc.stdout == ""
    assert "date" in proc.stderr


def test_invalid_data_json_exits_65(tmp_path):
    s = tmp_path / "schema.json"
    d = tmp_path / "data.json"
    s.write_text(json.dumps(STRING), encoding="utf-8")
    d.write_text("{oops", encoding="utf-8")
    proc = run(s, d)
    assert proc.returncode == 65
    assert "invalid json" in proc.stderr


def test_optional_key_must_exist_in_fields(tmp_path):
    s = tmp_path / "schema.json"
    d = tmp_path / "data.json"
    s.write_text(json.dumps({"type": "object", "fields": {"a": STRING}, "optional": ["b"]}),
                 encoding="utf-8")
    d.write_text("{}", encoding="utf-8")
    proc = run(s, d)
    assert proc.returncode == 65
    assert "b" in proc.stderr
