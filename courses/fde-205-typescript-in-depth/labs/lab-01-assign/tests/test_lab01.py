"""Hidden tests for FDE-205 Lab 1 — assign.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "assign.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/assign.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def check(tmp_path, source, target):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"source": source, "target": target}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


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


def arr(elem):
    return {"kind": "array", "elem": elem}


def union(*members):
    return {"kind": "union", "members": list(members)}


def fn(params, returns, method=False):
    out = {"kind": "function", "params": params, "returns": returns}
    if method:
        out["method"] = True
    return out


# --- primitives and literals -------------------------------------------------

def test_same_primitive_is_assignable(tmp_path):
    out = check(tmp_path, prim("string"), prim("string"))
    assert out == {"assignable": True, "reason": "primitive", "path": "$"}


def test_different_primitive_is_refused(tmp_path):
    out = check(tmp_path, prim("number"), prim("string"))
    assert out["assignable"] is False
    assert out["reason"] == "primitive"


def test_literal_is_assignable_to_its_primitive(tmp_path):
    assert check(tmp_path, lit("o-1"), prim("string"))["assignable"] is True


def test_literal_of_wrong_family_is_refused(tmp_path):
    out = check(tmp_path, lit(1), prim("string"))
    assert out["assignable"] is False
    assert out["reason"] == "literal"


def test_different_literals_are_refused(tmp_path):
    assert check(tmp_path, lit("a"), lit("b"))["assignable"] is False


def test_primitive_is_not_assignable_to_literal(tmp_path):
    assert check(tmp_path, prim("string"), lit("a"))["assignable"] is False


def test_never_is_assignable_to_everything(tmp_path):
    assert check(tmp_path, {"kind": "never"}, obj(a=prim("string")))["assignable"] is True


def test_unknown_accepts_anything_but_is_not_assignable_down(tmp_path):
    assert check(tmp_path, prim("string"), {"kind": "unknown"})["assignable"] is True
    assert check(tmp_path, {"kind": "unknown"}, prim("string"))["assignable"] is False


def test_any_flows_both_ways(tmp_path):
    assert check(tmp_path, {"kind": "any"}, prim("string"))["assignable"] is True
    assert check(tmp_path, prim("string"), {"kind": "any"})["assignable"] is True


# --- objects -----------------------------------------------------------------

def test_extra_properties_are_allowed(tmp_path):
    source = obj(name=prim("string"), age=prim("number"))
    assert check(tmp_path, source, obj(name=prim("string")))["assignable"] is True


def test_missing_required_property_is_reported_with_its_path(tmp_path):
    source = obj(profile=obj(name=prim("string")))
    target = obj(profile=obj(name=prim("string"), email=prim("string")))
    out = check(tmp_path, source, target)
    assert out["assignable"] is False
    assert out["reason"] == "object-missing"
    assert out["path"] == "$.profile.email"


def test_missing_optional_property_is_fine(tmp_path):
    source = obj(name=prim("string"))
    target = obj(name=prim("string"), nickname=(prim("string"), True))
    assert check(tmp_path, source, target)["assignable"] is True


def test_readonly_source_property_still_matches_mutable_target(tmp_path):
    source = obj(id=prim("string"))
    assert check(tmp_path, source, obj(id=prim("string")))["assignable"] is True


def test_property_type_mismatch_points_at_the_property(tmp_path):
    source = obj(id=prim("number"))
    out = check(tmp_path, source, obj(id=prim("string")))
    assert out["reason"] == "primitive"
    assert out["path"] == "$.id"


# --- unions and arrays -------------------------------------------------------

def test_union_source_requires_every_member(tmp_path):
    assert check(tmp_path, union(lit("a"), lit("b")), prim("string"))["assignable"] is True
    out = check(tmp_path, union(lit("a"), lit(2)), prim("string"))
    assert out["assignable"] is False
    assert out["reason"] == "literal"


def test_union_target_accepts_one_match(tmp_path):
    assert check(tmp_path, lit("b"), union(lit("a"), lit("b")))["assignable"] is True
    assert check(tmp_path, lit("c"), union(lit("a"), lit("b")))["assignable"] is False


def test_union_target_reason_is_union(tmp_path):
    out = check(tmp_path, prim("boolean"), union(lit("a"), lit("b")))
    assert out["reason"] == "union"


def test_array_elements_are_checked_covariantly(tmp_path):
    assert check(tmp_path, arr(lit("a")), arr(prim("string")))["assignable"] is True
    out = check(tmp_path, arr(prim("number")), arr(prim("string")))
    assert out["assignable"] is False
    assert out["path"] == "$[]"


def test_tuple_is_assignable_to_array(tmp_path):
    source = {"kind": "tuple", "items": [lit("a"), lit("b")]}
    assert check(tmp_path, source, arr(prim("string")))["assignable"] is True


def test_tuple_length_mismatch_is_refused(tmp_path):
    source = {"kind": "tuple", "items": [lit("a")]}
    target = {"kind": "tuple", "items": [prim("string"), prim("string")]}
    out = check(tmp_path, source, target)
    assert out["reason"] == "tuple-length"


def test_tuple_positions_are_checked(tmp_path):
    source = {"kind": "tuple", "items": [prim("string"), prim("number")]}
    target = {"kind": "tuple", "items": [prim("string"), prim("string")]}
    out = check(tmp_path, source, target)
    assert out["assignable"] is False
    assert out["path"] == "$[1]"


# --- functions ---------------------------------------------------------------

def test_return_type_is_covariant(tmp_path):
    assert check(tmp_path, fn([], lit("a")), fn([], prim("string")))["assignable"] is True
    out = check(tmp_path, fn([], prim("number")), fn([], prim("string")))
    assert out["assignable"] is False
    assert out["reason"] == "function-returns"


def test_parameters_are_contravariant(tmp_path):
    narrow = fn([lit("a")], prim("string"))
    wide = fn([prim("string")], prim("string"))
    out = check(tmp_path, narrow, wide)
    assert out["assignable"] is False
    assert out["reason"] == "function-params"


def test_wide_parameter_function_is_assignable_to_narrow(tmp_path):
    wide = fn([prim("string")], prim("string"))
    narrow = fn([lit("a")], prim("string"))
    assert check(tmp_path, wide, narrow)["assignable"] is True


def test_method_parameters_are_bivariant(tmp_path):
    narrow = fn([lit("a")], prim("string"), method=True)
    wide = fn([prim("string")], prim("string"), method=True)
    assert check(tmp_path, narrow, wide)["assignable"] is True


def test_arity_must_match(tmp_path):
    out = check(tmp_path, fn([prim("string")], prim("string")), fn([], prim("string")))
    assert out["reason"] == "function-params"
    assert out["path"] == "$()"


# --- contract ----------------------------------------------------------------

def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_bad_json_exits_65(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_unknown_kind_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"source": {"kind": "brand"}, "target": prim("string")}),
                    encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "brand" in proc.stderr
