"""Hidden tests for FDE-205 Lab 4 — typemap.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "typemap.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/typemap.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def apply(tmp_path, t, *ops):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": t, "ops": list(ops)}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)["result"]


def prim(name):
    return {"kind": "prim", "name": name}


def lit(value):
    return {"kind": "literal", "value": value}


def obj(**props):
    out = {}
    for key, value in props.items():
        if isinstance(value, tuple):
            out[key] = {"type": value[0], "optional": value[1]}
        else:
            out[key] = {"type": value}
    return {"kind": "object", "props": out}


def union(*members):
    return {"kind": "union", "members": list(members)}


STRING = prim("string")
NUMBER = prim("number")


# --- partial and required ----------------------------------------------------

def test_partial_makes_every_property_optional(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "partial"})
    assert out == {"kind": "object", "props": {
        "id": {"type": STRING, "optional": True},
        "total": {"type": NUMBER, "optional": True},
    }}


def test_required_removes_optionality(tmp_path):
    out = apply(tmp_path, obj(id=(STRING, True)), {"op": "required"})
    assert out["props"]["id"]["optional"] is False


def test_partial_preserves_property_types(tmp_path):
    out = apply(tmp_path, obj(items={"kind": "array", "elem": NUMBER}), {"op": "partial"})
    assert out["props"]["items"]["type"] == {"kind": "array", "elem": NUMBER}


# --- pick and omit -----------------------------------------------------------

def test_pick_keeps_only_the_named_keys(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER, note=STRING), {"op": "pick", "keys": ["id", "total"]})
    assert sorted(out["props"]) == ["id", "total"]


def test_pick_unknown_key_is_an_input_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": obj(id=STRING),
                                "ops": [{"op": "pick", "keys": ["missing"]}]}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "missing" in proc.stderr


def test_omit_removes_the_named_keys(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "omit", "keys": ["total"]})
    assert list(out["props"]) == ["id"]


def test_omit_of_an_absent_key_is_fine(tmp_path):
    out = apply(tmp_path, obj(id=STRING), {"op": "omit", "keys": ["nope"]})
    assert list(out["props"]) == ["id"]


def test_pick_then_partial(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "pick", "keys": ["id"]},
                {"op": "partial"})
    assert out == {"kind": "object", "props": {"id": {"type": STRING, "optional": True}}}


# --- keyof and index ---------------------------------------------------------

def test_keyof_of_two_keys_is_a_union_of_literals(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "keyof"})
    assert out == union(lit("id"), lit("total"))


def test_keyof_of_one_key_is_the_literal(tmp_path):
    assert apply(tmp_path, obj(id=STRING), {"op": "keyof"}) == lit("id")


def test_keyof_of_an_empty_object_is_never(tmp_path):
    assert apply(tmp_path, {"kind": "object", "props": {}}, {"op": "keyof"}) == {"kind": "never"}


def test_keyof_requires_an_object(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": STRING, "ops": [{"op": "keyof"}]}), encoding="utf-8")
    assert run(path).returncode == 65


def test_index_returns_the_property_type(tmp_path):
    assert apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "index", "key": "total"}) == NUMBER


def test_index_on_a_union_maps_every_member(tmp_path):
    t = union(obj(total=NUMBER), obj(total=STRING))
    assert apply(tmp_path, t, {"op": "index", "key": "total"}) == union(NUMBER, STRING)


def test_index_of_a_missing_key_is_an_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": obj(id=STRING),
                                "ops": [{"op": "index", "key": "total"}]}), encoding="utf-8")
    assert run(path).returncode == 65


# --- exclude and conditional -------------------------------------------------

def test_exclude_removes_matching_members(tmp_path):
    keys = union(lit("id"), lit("total"), lit("note"))
    out = apply(tmp_path, keys, {"op": "exclude", "type": lit("total")})
    assert out == union(lit("id"), lit("note"))


def test_keyof_then_exclude_leaves_one_key(tmp_path):
    out = apply(tmp_path, obj(id=STRING, total=NUMBER), {"op": "keyof"},
                {"op": "exclude", "type": lit("id")})
    assert out == lit("total")


def test_exclude_all_members_is_never(tmp_path):
    out = apply(tmp_path, union(lit("a"), lit("b")), {"op": "exclude", "type": STRING})
    assert out == {"kind": "never"}


def test_conditional_takes_the_true_branch(tmp_path):
    op = {"op": "conditional", "extends": union(STRING, NUMBER), "then": lit("yes"), "else": lit("no")}
    assert apply(tmp_path, STRING, op) == lit("yes")


def test_conditional_takes_the_false_branch(tmp_path):
    op = {"op": "conditional", "extends": obj(id=STRING), "then": lit("yes"), "else": lit("no")}
    assert apply(tmp_path, obj(total=NUMBER), op) == lit("no")


def test_conditional_checks_optional_properties_correctly(tmp_path):
    source = obj(id=STRING, note=(STRING, True))
    op = {"op": "conditional", "extends": obj(id=STRING), "then": lit("yes"), "else": lit("no")}
    assert apply(tmp_path, source, op) == lit("yes")


def test_conditional_is_not_distributive_over_a_union(tmp_path):
    op = {"op": "conditional", "extends": STRING, "then": lit("yes"), "else": lit("no")}
    assert apply(tmp_path, union(STRING, NUMBER), op) == lit("no")


def test_conditional_then_ops_continue(tmp_path):
    op = {"op": "conditional", "extends": obj(id=STRING), "then": obj(id=STRING), "else": NUMBER}
    assert apply(tmp_path, obj(id=lit("x")), op, {"op": "partial"}) == {
        "kind": "object", "props": {"id": {"type": STRING, "optional": True}}}


# --- contract ----------------------------------------------------------------

def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_unknown_op_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": STRING, "ops": [{"op": "readonly"}]}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "readonly" in proc.stderr


def test_ops_must_be_a_list(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": STRING, "ops": {"op": "keyof"}}), encoding="utf-8")
    assert run(path).returncode == 65


def test_pick_keys_must_be_strings(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": obj(id=STRING),
                                "ops": [{"op": "pick", "keys": [1]}]}), encoding="utf-8")
    assert run(path).returncode == 65


def test_invalid_type_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"type": {"kind": "mapped"}, "ops": []}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "mapped" in proc.stderr
