"""Hidden tests for FDE-215 Lab 2 — validate.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "validate.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/validate.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def check(tmp_path, schema, body):
    target = tmp_path / "input.json"
    target.write_text(json.dumps({"schema": schema, "body": body}), encoding="utf-8")
    proc = run(target)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def locs(out):
    return [e["loc"] for e in out["errors"]]


def types(out):
    return [e["type"] for e in out["errors"]]


TICKET = {
    "type": "object",
    "fields": {
        "title": {"type": "string", "min_length": 3, "max_length": 20},
        "priority": {"type": "integer", "ge": 1, "le": 3},
        "labels": {"type": "array", "items": {"type": "string"}, "max_items": 2},
        "status": {"type": "string", "enum": ["open", "closed"]},
    },
    "required": ["title"],
}


def test_valid_body_round_trips(tmp_path):
    body = {"title": "Printer", "priority": 2, "labels": ["ops"], "status": "open"}
    out = check(tmp_path, TICKET, body)
    assert out == {"ok": True, "value": body, "errors": []}


def test_defaults_are_not_invented(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer"})
    assert out["ok"] is True
    assert out["value"] == {"title": "Printer"}


def test_missing_required_is_reported_first(tmp_path):
    out = check(tmp_path, TICKET, {"priority": 2})
    assert out["ok"] is False
    assert out["value"] is None
    assert out["errors"][0]["loc"] == ["title"]
    assert out["errors"][0]["type"] == "missing"


def test_wrong_type_names_the_expected_type(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "priority": "high"})
    assert types(out) == ["integer_type"]
    assert locs(out) == [["priority"]]


def test_bool_is_not_an_integer(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "priority": True})
    assert types(out) == ["integer_type"]


def test_float_is_not_an_integer(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "priority": 2.0})
    assert types(out) == ["integer_type"]


def test_integer_is_a_number(tmp_path):
    schema = {"type": "number", "ge": 0}
    assert check(tmp_path, schema, 3)["ok"] is True
    assert check(tmp_path, schema, 3.5)["ok"] is True


def test_length_constraints_are_separate_errors(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Pr"})
    assert types(out) == ["min_length"]
    assert out["errors"][0]["msg"] == "String should have at least 3 characters"


def test_too_long_string(tmp_path):
    out = check(tmp_path, TICKET, {"title": "x" * 21})
    assert types(out) == ["max_length"]


def test_bounds(tmp_path):
    assert types(check(tmp_path, TICKET, {"title": "Printer", "priority": 0})) == ["ge"]
    assert types(check(tmp_path, TICKET, {"title": "Printer", "priority": 9})) == ["le"]


def test_enum_rejects_unknown_value(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "status": "pending"})
    assert types(out) == ["enum"]
    assert locs(out) == [["status"]]


def test_enum_uses_json_equality_not_python(tmp_path):
    schema = {"type": "integer", "enum": [1, 2]}
    assert check(tmp_path, schema, True)["ok"] is False


def test_nested_paths_are_root_first(tmp_path):
    schema = {
        "type": "object",
        "fields": {"customer": {
            "type": "object",
            "fields": {"address": {
                "type": "object",
                "fields": {"postcode": {"type": "string", "min_length": 4}},
                "required": ["postcode"]}},
            "required": ["address"]}},
        "required": ["customer"],
    }
    out = check(tmp_path, schema, {"customer": {"address": {"postcode": "x"}}})
    assert locs(out) == [["customer", "address", "postcode"]]


def test_array_items_use_index_segments(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "labels": ["ok", 7]})
    assert locs(out) == [["labels", "1"]]
    assert types(out) == ["string_type"]


def test_array_size_is_reported_at_the_array(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "labels": ["a", "b", "c"]})
    assert locs(out) == [["labels"]]
    assert types(out) == ["max_items"]


def test_extra_fields_are_forbidden_by_default(tmp_path):
    out = check(tmp_path, TICKET, {"title": "Printer", "owner_id": 4})
    assert types(out) == ["extra_forbidden"]
    assert locs(out) == [["owner_id"]]


def test_extra_ignore_drops_the_field(tmp_path):
    schema = dict(TICKET, extra="ignore")
    out = check(tmp_path, schema, {"title": "Printer", "owner_id": 4})
    assert out["ok"] is True
    assert out["value"] == {"title": "Printer"}


def test_nullable_accepts_null(tmp_path):
    schema = {"type": "object", "fields": {"note": {"type": "string", "nullable": True}}}
    out = check(tmp_path, schema, {"note": None})
    assert out["ok"] is True
    assert out["value"] == {"note": None}


def test_null_is_a_type_error_when_not_nullable(tmp_path):
    out = check(tmp_path, TICKET, {"title": None})
    assert types(out) == ["string_type"]


def test_errors_follow_field_declaration_order(tmp_path):
    out = check(tmp_path, TICKET, {"priority": "x", "status": "nope"})
    assert locs(out) == [["title"], ["priority"], ["status"]]


def test_multiple_constraints_on_one_field_all_report(tmp_path):
    schema = {"type": "string", "min_length": 5, "pattern": r"\d+"}
    out = check(tmp_path, schema, "abc")
    assert types(out) == ["min_length", "pattern"]


def test_pattern_is_a_full_match(tmp_path):
    schema = {"type": "string", "pattern": r"v\d+"}
    assert check(tmp_path, schema, "v12")["ok"] is True
    assert check(tmp_path, schema, "v12x")["ok"] is False


def test_root_type_error(tmp_path):
    out = check(tmp_path, {"type": "object", "fields": {}}, [])
    assert types(out) == ["object_type"]
    assert locs(out) == [[]]


def test_usage_error_is_64():
    assert run().returncode == 64


def test_unknown_schema_type_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(
        {"schema": {"type": "date"}, "body": "2027-01-01"}), encoding="utf-8")
    assert run(target).returncode == 65


def test_bad_pattern_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(
        {"schema": {"type": "string", "pattern": "("}, "body": "x"}), encoding="utf-8")
    assert run(target).returncode == 65


def test_missing_body_key_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text(json.dumps({"schema": {"type": "string"}}), encoding="utf-8")
    assert run(target).returncode == 65
