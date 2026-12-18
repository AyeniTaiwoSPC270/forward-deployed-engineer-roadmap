"""Hidden tests for FDE-205 Lab 3 — infer.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "infer.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/infer.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def infer(tmp_path, signature, args):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"signature": signature, "args": args}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def prim(name):
    return {"kind": "prim", "name": name}


def lit(value):
    return {"kind": "literal", "value": value}


def param(name):
    return {"kind": "param", "name": name}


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


def fn(params, returns):
    return {"kind": "function", "params": params, "returns": returns}


def sig(type_params, params, returns):
    return {"typeParams": type_params, "params": params, "returns": returns}


STRING = prim("string")
NUMBER = prim("number")


# --- basic inference ---------------------------------------------------------

def test_identity_infers_the_argument_type(tmp_path):
    s = sig([{"name": "T"}], [param("T")], param("T"))
    out = infer(tmp_path, s, [STRING])
    assert out["ok"] is True
    assert out["typeArgs"] == {"T": STRING}
    assert out["returnType"] == STRING


def test_literals_widen_to_their_primitive(tmp_path):
    s = sig([{"name": "T"}], [param("T")], param("T"))
    out = infer(tmp_path, s, [lit("a")])
    assert out["typeArgs"] == {"T": STRING}


def test_a_literal_constraint_keeps_the_literal(tmp_path):
    constraint = union(lit("a"), lit("b"))
    s = sig([{"name": "T", "constraint": constraint}], [param("T")], param("T"))
    out = infer(tmp_path, s, [lit("a")])
    assert out["ok"] is True
    assert out["typeArgs"] == {"T": lit("a")}


def test_array_elements_are_inferred(tmp_path):
    s = sig([{"name": "T"}], [arr(param("T"))], param("T"))
    out = infer(tmp_path, s, [arr(lit(1))])
    assert out["typeArgs"] == {"T": NUMBER}


def test_tuple_argument_against_array_pattern(tmp_path):
    s = sig([{"name": "T"}], [arr(param("T"))], param("T"))
    out = infer(tmp_path, s, [{"kind": "tuple", "items": [lit(1), lit(2)]}])
    assert out["ok"] is True
    assert out["typeArgs"] == {"T": NUMBER}


def test_object_property_is_inferred(tmp_path):
    s = sig([{"name": "T"}], [obj(id=param("T"))], param("T"))
    out = infer(tmp_path, s, [obj(id=lit("o-1"), extra=STRING)])
    assert out["typeArgs"] == {"T": STRING}


def test_nested_object_property_is_inferred(tmp_path):
    pattern = obj(profile=obj(email=param("T")))
    arg = obj(profile=obj(email=lit("a@b.c")))
    s = sig([{"name": "T"}], [pattern], param("T"))
    assert infer(tmp_path, s, [arg])["typeArgs"] == {"T": STRING}


def test_two_arguments_must_agree(tmp_path):
    s = sig([{"name": "T"}], [param("T"), param("T")], param("T"))
    assert infer(tmp_path, s, [STRING, STRING])["ok"] is True


def test_conflicting_arguments_produce_conflict(tmp_path):
    s = sig([{"name": "T"}], [param("T"), param("T")], param("T"))
    out = infer(tmp_path, s, [STRING, NUMBER])
    assert out["ok"] is False
    assert any(e["code"] == "conflict" and e["param"] == "T" for e in out["errors"])


def test_two_type_parameters(tmp_path):
    s = sig([{"name": "K"}, {"name": "V"}],
            [obj(key=param("K"), value=param("V"))],
            obj(key=param("K"), value=param("V")))
    out = infer(tmp_path, s, [obj(key=lit("a"), value=lit(1))])
    assert out["typeArgs"] == {"K": STRING, "V": NUMBER}
    assert out["returnType"] == obj(key=STRING, value=NUMBER)


def test_optional_properties_are_not_required(tmp_path):
    pattern = obj(id=param("T"), nickname=(STRING, True))
    out = infer(tmp_path, sig([{"name": "T"}], [pattern], param("T")), [obj(id=lit("x"))])
    assert out["ok"] is True


def test_function_signature_inference(tmp_path):
    s = sig([{"name": "T"}], [fn([param("T")], param("T"))], param("T"))
    out = infer(tmp_path, s, [fn([NUMBER], NUMBER)])
    assert out["typeArgs"] == {"T": NUMBER}


# --- failures ----------------------------------------------------------------

def test_arity_mismatch(tmp_path):
    s = sig([{"name": "T"}], [param("T")], param("T"))
    out = infer(tmp_path, s, [])
    assert out["ok"] is False
    assert out["errors"] == [{"code": "arity", "param": None}]
    assert out["returnType"] is None


def test_argument_of_the_wrong_type(tmp_path):
    s = sig([{"name": "T"}], [obj(id=param("T")), STRING], param("T"))
    out = infer(tmp_path, s, [obj(id=lit("x")), NUMBER])
    assert out["ok"] is False
    assert any(e["code"] == "argument" for e in out["errors"])


def test_missing_required_property_is_an_argument_error(tmp_path):
    s = sig([{"name": "T"}], [obj(id=param("T"))], param("T"))
    out = infer(tmp_path, s, [obj(name=STRING)])
    assert any(e["code"] == "argument" for e in out["errors"])


def test_constraint_violation(tmp_path):
    s = sig([{"name": "T", "constraint": STRING}], [param("T")], param("T"))
    out = infer(tmp_path, s, [NUMBER])
    assert out["ok"] is False
    assert {"code": "constraint", "param": "T"} in out["errors"]


def test_constraint_satisfied_by_an_object(tmp_path):
    s = sig([{"name": "T", "constraint": obj(id=STRING)}], [param("T")], param("T"))
    out = infer(tmp_path, s, [obj(id=lit("x"), n=NUMBER)])
    assert out["ok"] is True


def test_unbound_parameter_cannot_be_inferred(tmp_path):
    s = sig([{"name": "T"}, {"name": "U"}], [param("T")], param("U"))
    out = infer(tmp_path, s, [STRING])
    assert out["ok"] is False
    assert {"code": "cannot-infer", "param": "U"} in out["errors"]


def test_return_type_substitutes_nested_params(tmp_path):
    s = sig([{"name": "T"}], [param("T")], arr(param("T")))
    out = infer(tmp_path, s, [lit("a")])
    assert out["returnType"] == arr(STRING)


# --- contract ----------------------------------------------------------------

def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_undeclared_type_parameter_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"signature": sig([], [param("T")], param("T")), "args": []}),
                    encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "T" in proc.stderr


def test_args_must_be_a_list(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"signature": sig([{"name": "T"}], [param("T")], param("T")),
                                "args": "x"}), encoding="utf-8")
    assert run(path).returncode == 65


def test_bad_constraint_exits_65(tmp_path):
    path = tmp_path / "input.json"
    bad = sig([{"name": "T", "constraint": {"kind": "prim", "name": "int"}}], [param("T")], param("T"))
    path.write_text(json.dumps({"signature": bad, "args": [STRING]}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "int" in proc.stderr
