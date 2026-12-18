"""A small, deterministic mutation engine."""

from __future__ import annotations

import ast
import copy
import json
import sys

COMPARE = {
    ast.Lt: ("compare_lt_to_le", ast.LtE),
    ast.LtE: ("compare_le_to_lt", ast.Lt),
    ast.Gt: ("compare_gt_to_ge", ast.GtE),
    ast.GtE: ("compare_ge_to_gt", ast.Gt),
    ast.Eq: ("compare_eq_to_ne", ast.NotEq),
    ast.NotEq: ("compare_ne_to_eq", ast.Eq),
}

ARITH = {
    ast.Add: ("arith_add_to_sub", ast.Sub),
    ast.Sub: ("arith_sub_to_add", ast.Add),
    ast.Mult: ("arith_mul_to_div", ast.Div),
}

BOOLOP = {
    ast.And: ("bool_and_to_or", ast.Or),
    ast.Or: ("bool_or_to_and", ast.And),
}


def _targets(tree: ast.AST):
    """Every mutatable node, in source order, with its operator name."""
    found = []
    for node in ast.walk(tree):
        op = None
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            op = COMPARE.get(type(node.ops[0]))
        elif isinstance(node, ast.BinOp):
            op = ARITH.get(type(node.op))
        elif isinstance(node, ast.BoolOp):
            op = BOOLOP.get(type(node.op))
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, bool):
                op = ("const_true_to_false", False) if node.value else ("const_false_to_true", True)
            elif isinstance(node.value, int):
                op = ("const_int_plus_one", node.value + 1)
        elif isinstance(node, ast.Return):
            if node.value is not None and not (
                isinstance(node.value, ast.Constant) and node.value.value is None
            ):
                op = ("return_none", None)
        if op is not None and hasattr(node, "lineno"):
            found.append((node.lineno, node.col_offset, op[0], id(node), op))
    found.sort(key=lambda item: (item[0], item[1], item[2]))
    return found


class _Mutator(ast.NodeTransformer):
    def __init__(self, target_id: int, operator: str, payload):
        self.target_id = target_id
        self.operator = operator
        self.payload = payload

    def visit_Compare(self, node):
        self.generic_visit(node)
        if id(node) == self.target_id and self.operator.startswith("compare_"):
            node.ops = [self.payload()]
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if id(node) == self.target_id and self.operator.startswith("arith_"):
            node.op = self.payload()
        return node

    def visit_BoolOp(self, node):
        self.generic_visit(node)
        if id(node) == self.target_id and self.operator.startswith("bool_"):
            node.op = self.payload()
        return node

    def visit_Constant(self, node):
        if id(node) == self.target_id:
            if self.operator.startswith("const_true") or self.operator.startswith("const_false"):
                return ast.copy_location(ast.Constant(value=self.payload), node)
            if self.operator == "const_int_plus_one":
                return ast.copy_location(ast.Constant(value=self.payload), node)
        return node

    def visit_Return(self, node):
        self.generic_visit(node)
        if id(node) == self.target_id and self.operator == "return_none":
            node.value = ast.copy_location(ast.Constant(value=None), node)
        return node


def mutants(source: str) -> list[dict]:
    tree = ast.parse(source)
    originals = _targets(tree)
    results = []
    for index, (line, column, operator, node_id, payload) in enumerate(originals, start=1):
        clone = copy.deepcopy(tree)
        nmap = {id(n): n for n in ast.walk(tree)}
        # deepcopy changes ids; map the original target by position during a walk
        selected = None
        for node in ast.walk(clone):
            if (
                getattr(node, "lineno", None) == line
                and getattr(node, "col_offset", None) == column
                and _operator_of(node) == operator
            ):
                selected = node
                break
        if selected is None:
            continue
        mutator = _Mutator(id(selected), operator, _payload_for(operator, payload[1]))
        mutated = mutator.visit(clone)
        ast.fix_missing_locations(mutated)
        text = ast.unparse(mutated) + "\n"
        compile(text, "<mutant>", "exec")
        results.append(
            {
                "id": f"m-{index:03d}",
                "operator": operator,
                "line": line,
                "column": column,
                "source": text,
            }
        )
    return results


def _operator_of(node) -> str | None:
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        entry = COMPARE.get(type(node.ops[0]))
    elif isinstance(node, ast.BinOp):
        entry = ARITH.get(type(node.op))
    elif isinstance(node, ast.BoolOp):
        entry = BOOLOP.get(type(node.op))
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            entry = ("const_true_to_false", None) if node.value else ("const_false_to_true", None)
        elif isinstance(node.value, int):
            entry = ("const_int_plus_one", None)
        else:
            entry = None
    elif isinstance(node, ast.Return):
        if node.value is not None and not (
            isinstance(node.value, ast.Constant) and node.value.value is None
        ):
            entry = ("return_none", None)
        else:
            entry = None
    else:
        entry = None
    return entry[0] if entry else None


def _payload_for(operator: str, value):
    if operator.startswith("compare_"):
        return {name: target for name, target in COMPARE.values()}[operator]
    if operator.startswith("arith_"):
        return {name: target for name, target in ARITH.values()}[operator]
    if operator.startswith("bool_"):
        return {name: target for name, target in BOOLOP.values()}[operator]
    return value


def score(killed, total):
    if total == 0:
        return {"score": None, "killed": killed, "total": total, "verdict": "empty"}
    value = killed / total
    if value >= 0.9:
        verdict = "strong"
    elif value >= 0.6:
        verdict = "weak"
    else:
        verdict = "poor"
    return {"score": round(value, 4), "killed": killed, "total": total, "verdict": verdict}


def main(argv):
    if len(argv) != 2:
        print("usage: mutate.py <input.json>", file=sys.stderr)
        return 2
    try:
        payload = json.loads(open(argv[1], encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2

    if isinstance(payload, dict) and isinstance(payload.get("source"), str):
        try:
            found = mutants(payload["source"])
        except SyntaxError as exc:
            print(f"syntax error: {exc.msg}", file=sys.stderr)
            print("null")
            return 2
        print(json.dumps({"count": len(found), "mutants": found}, indent=2, sort_keys=True))
        return 0

    if (
        isinstance(payload, dict)
        and isinstance(payload.get("killed"), int)
        and isinstance(payload.get("total"), int)
        and payload["total"] >= 0
    ):
        print(json.dumps(score(payload["killed"], payload["total"]), indent=2, sort_keys=True))
        return 0

    print("invalid input", file=sys.stderr)
    print("null")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
