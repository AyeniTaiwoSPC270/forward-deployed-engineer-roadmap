"""Hidden tests for FDE-205 Lab 2 — narrow.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "narrow.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/narrow.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def narrow(tmp_path, declared, *guards):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": declared, "guards": list(guards)}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def prim(name):
    return {"kind": "prim", "name": name}


def lit(value):
    return {"kind": "literal", "value": value}


def union(*members):
    return {"kind": "union", "members": list(members)}


def obj(**props):
    return {"kind": "object", "props": {k: {"type": v} for k, v in props.items()}}


def typeof(name):
    return {"kind": "typeof", "value": name}


def eq(value):
    return {"kind": "equals", "value": value}


STRING = prim("string")
NUMBER = prim("number")
NULL = prim("null")
UNDEF = prim("undefined")


# --- typeof ------------------------------------------------------------------

def test_typeof_filters_a_union(tmp_path):
    out = narrow(tmp_path, union(STRING, NUMBER), typeof("string"))
    assert out["narrowed"] == STRING
    assert out["unreachable"] is False


def test_typeof_keeps_matching_literals(tmp_path):
    out = narrow(tmp_path, union(lit("a"), lit("b"), lit(1)), typeof("string"))
    assert out["narrowed"] == union(lit("a"), lit("b"))


def test_typeof_object_keeps_null_because_of_javascript(tmp_path):
    out = narrow(tmp_path, union(STRING, NULL), typeof("object"))
    assert out["narrowed"] == NULL


def test_typeof_narrows_unknown(tmp_path):
    out = narrow(tmp_path, {"kind": "unknown"}, typeof("number"))
    assert out["narrowed"] == NUMBER


def test_typeof_narrows_any_to_any(tmp_path):
    out = narrow(tmp_path, {"kind": "any"}, typeof("string"))
    assert out["narrowed"] == {"kind": "any"}


def test_typeof_that_matches_nothing_is_unreachable(tmp_path):
    out = narrow(tmp_path, NUMBER, typeof("string"))
    assert out["narrowed"] == {"kind": "never"}
    assert out["unreachable"] is True


# --- equality and nullishness ------------------------------------------------

def test_equals_selects_one_literal(tmp_path):
    out = narrow(tmp_path, union(lit("ok"), lit("error")), eq("ok"))
    assert out["narrowed"] == lit("ok")


def test_equals_on_a_primitive_keeps_the_primitive(tmp_path):
    out = narrow(tmp_path, union(NUMBER, STRING), eq(1))
    assert out["narrowed"] == NUMBER


def test_nullish_keeps_null_and_undefined(tmp_path):
    out = narrow(tmp_path, union(STRING, NULL, UNDEF), {"kind": "nullish"})
    assert out["narrowed"] == union(NULL, UNDEF)


def test_not_nullish_removes_both(tmp_path):
    out = narrow(tmp_path, union(STRING, NULL, UNDEF), {"kind": "not-nullish"})
    assert out["narrowed"] == STRING


# --- structural guards -------------------------------------------------------

def test_in_requires_the_property(tmp_path):
    with_id = obj(id=STRING)
    without = obj(name=STRING)
    out = narrow(tmp_path, union(without, with_id), {"kind": "in", "prop": "id"})
    assert out["narrowed"] == with_id


def test_discriminant_selects_a_member(tmp_path):
    ok = obj(kind=lit("ok"), value=NUMBER)
    err = obj(kind=lit("error"), message=STRING)
    out = narrow(tmp_path, union(ok, err), {"kind": "discriminant", "prop": "kind", "value": "error"})
    assert out["narrowed"] == err


def test_discriminant_with_no_match_is_never(tmp_path):
    ok = obj(kind=lit("ok"))
    out = narrow(tmp_path, ok, {"kind": "discriminant", "prop": "kind", "value": "nope"})
    assert out["unreachable"] is True


def test_array_guard_keeps_arrays(tmp_path):
    arr = {"kind": "array", "elem": STRING}
    out = narrow(tmp_path, union(STRING, arr), {"kind": "array"})
    assert out["narrowed"] == arr


def test_truthy_drops_null_and_undefined(tmp_path):
    out = narrow(tmp_path, union(STRING, NULL, UNDEF), {"kind": "truthy"})
    assert out["narrowed"] == STRING


def test_truthy_drops_falsy_literals(tmp_path):
    out = narrow(tmp_path, union(lit(0), lit(1)), {"kind": "truthy"})
    assert out["narrowed"] == lit(1)


# --- negation and sequences --------------------------------------------------

def test_not_typeof_keeps_the_rest(tmp_path):
    out = narrow(tmp_path, union(STRING, NUMBER), {"kind": "not", "guard": typeof("string")})
    assert out["narrowed"] == NUMBER


def test_not_on_a_single_matching_type_is_never(tmp_path):
    out = narrow(tmp_path, STRING, {"kind": "not", "guard": typeof("string")})
    assert out["narrowed"] == {"kind": "never"}


def test_not_on_a_single_non_matching_type_keeps_it(tmp_path):
    out = narrow(tmp_path, NUMBER, {"kind": "not", "guard": typeof("string")})
    assert out["narrowed"] == NUMBER


def test_guards_apply_in_order(tmp_path):
    base = union(STRING, NUMBER, NULL)
    out = narrow(tmp_path, base, typeof("string"), {"kind": "not-nullish"},
                 eq("hello"), {"kind": "truthy"})
    assert out["narrowed"] == STRING


def test_sequence_can_become_unreachable(tmp_path):
    out = narrow(tmp_path, union(STRING, NUMBER), typeof("string"), typeof("number"))
    assert out["unreachable"] is True


# --- normalisation -----------------------------------------------------------

def test_duplicate_members_collapse(tmp_path):
    out = narrow(tmp_path, union(STRING, STRING), eq("x"))
    assert out["narrowed"] == STRING


def test_nested_unions_flatten(tmp_path):
    nested = {"kind": "union", "members": [STRING, union(NUMBER, NULL)]}
    out = narrow(tmp_path, nested, {"kind": "not-nullish"})
    assert out["narrowed"] == union(NUMBER, STRING)


def test_empty_guard_list_returns_the_type(tmp_path):
    out = narrow(tmp_path, union(STRING, NUMBER))
    assert out["narrowed"] == union(STRING, NUMBER)


# --- contract ----------------------------------------------------------------

def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_unknown_guard_kind_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": STRING, "guards": [{"kind": "regex"}]}),
                    encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_guards_must_be_a_list(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": STRING, "guards": {"kind": "truthy"}}),
                    encoding="utf-8")
    assert run(path).returncode == 65


def test_bad_type_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": {"kind": "prim", "name": "symbol"}, "guards": []}),
                    encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "symbol" in proc.stderr
