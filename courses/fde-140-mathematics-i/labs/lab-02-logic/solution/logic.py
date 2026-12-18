#!/usr/bin/env python3
"""Propositional logic over a tiny expression language.

Usage:  python logic.py <op> <input.json>

Ops: table, eval, sat, classify, equivalent.
Exit codes: 0 ok, 64 usage, 65 bad input or expression, 70 unknown op.
"""

from __future__ import annotations

import json
import re
import sys
from itertools import product

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70

OPS = ("table", "eval", "sat", "classify", "equivalent")

TOKEN = re.compile(r"\s*(<->|->|\(|\)|[A-Za-z_][A-Za-z0-9_]*)")


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def tokenize(text: str) -> list[str]:
    tokens = []
    pos = 0
    text = text.strip()
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            fail(EXIT_INPUT, f"cannot parse expression at: {text[pos:pos + 12]!r}")
        tokens.append(match.group(1))
        pos = match.end()
    return tokens


class Parser:
    def __init__(self, tokens: list[str], variables: set[str]):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self, expected=None):
        token = self.peek()
        if token is None:
            fail(EXIT_INPUT, "unexpected end of expression")
        if expected is not None and token != expected:
            fail(EXIT_INPUT, f"expected {expected!r}, found {token!r}")
        self.pos += 1
        return token

    def parse(self):
        node = self.biconditional()
        if self.peek() is not None:
            fail(EXIT_INPUT, f"unexpected token: {self.peek()!r}")
        return node

    def biconditional(self):
        node = self.implication()
        while self.peek() == "<->":
            self.take()
            node = ("iff", node, self.implication())
        return node

    def implication(self):
        node = self.disjunction()
        if self.peek() == "->":
            self.take()
            node = ("imp", node, self.implication())
        return node

    def disjunction(self):
        node = self.conjunction()
        while self.peek() == "or":
            self.take()
            node = ("or", node, self.conjunction())
        return node

    def conjunction(self):
        node = self.negation()
        while self.peek() == "and":
            self.take()
            node = ("and", node, self.negation())
        return node

    def negation(self):
        if self.peek() == "not":
            self.take()
            return ("not", self.negation())
        return self.atom()

    def atom(self):
        token = self.peek()
        if token == "(":
            self.take("(")
            node = self.biconditional()
            self.take(")")
            return node
        if token is None or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", token):
            fail(EXIT_INPUT, f"expected a variable or '(', found {token!r}")
        if token in ("and", "or", "not"):
            fail(EXIT_INPUT, f"expected a variable, found operator {token!r}")
        if token not in self.variables:
            fail(EXIT_INPUT, f"undeclared variable: {token}")
        self.take()
        return ("var", token)


def parse(text: str, variables: set[str]):
    return Parser(tokenize(text), variables).parse()


def evaluate(node, model: dict) -> bool:
    kind = node[0]
    if kind == "var":
        return model[node[1]]
    if kind == "not":
        return not evaluate(node[1], model)
    if kind == "and":
        return evaluate(node[1], model) and evaluate(node[2], model)
    if kind == "or":
        return evaluate(node[1], model) or evaluate(node[2], model)
    if kind == "imp":
        return (not evaluate(node[1], model)) or evaluate(node[2], model)
    if kind == "iff":
        return evaluate(node[1], model) == evaluate(node[2], model)
    raise AssertionError(kind)


def assignments(variables: list[str]):
    for values in product([False, True], repeat=len(variables)):
        yield dict(zip(variables, values))


def load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json in {path}: {exc}")
    if not isinstance(data, dict):
        fail(EXIT_INPUT, "top level must be a JSON object")

    variables = data.get("variables")
    if not isinstance(variables, list) or not variables:
        fail(EXIT_INPUT, '"variables" must be a non-empty list')
    if any(not isinstance(v, str) or not v.strip() for v in variables):
        fail(EXIT_INPUT, '"variables" must contain names')
    if len(set(variables)) != len(variables):
        fail(EXIT_INPUT, '"variables" contains duplicates')

    expression = data.get("expr")
    if not isinstance(expression, str) or not expression.strip():
        fail(EXIT_INPUT, '"expr" must be a non-empty string')

    return data


def emit(op: str, **payload) -> None:
    print(json.dumps({"op": op, **payload}, sort_keys=True, ensure_ascii=False))


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: logic.py <op> <input.json>")
    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")

    data = load(argv[2])
    variables = data["variables"]
    node = parse(data["expr"], set(variables))

    if op == "table":
        rows = [dict(model, value=evaluate(node, model)) for model in assignments(variables)]
        emit(op, variables=variables, rows=rows)

    elif op == "eval":
        model = data.get("assignment")
        if not isinstance(model, dict):
            fail(EXIT_INPUT, '"assignment" must be an object')
        if set(model) != set(variables):
            fail(EXIT_INPUT, '"assignment" must bind every declared variable, and only those')
        if any(not isinstance(v, bool) for v in model.values()):
            fail(EXIT_INPUT, '"assignment" values must be booleans')
        emit(op, value=evaluate(node, model))

    elif op == "sat":
        model = next((m for m in assignments(variables) if evaluate(node, m)), None)
        emit(op, satisfiable=model is not None, model=model)

    elif op == "classify":
        values = [evaluate(node, m) for m in assignments(variables)]
        if all(values):
            kind = "tautology"
        elif not any(values):
            kind = "contradiction"
        else:
            kind = "contingency"
        counterexample = next((m for m in assignments(variables) if not evaluate(node, m)), None)
        emit(op, kind=kind, counterexample=counterexample)

    else:  # equivalent
        other_text = data.get("expr2")
        if not isinstance(other_text, str) or not other_text.strip():
            fail(EXIT_INPUT, '"expr2" must be a non-empty string')
        other = parse(other_text, set(variables))
        witness = None
        for model in assignments(variables):
            if evaluate(node, model) != evaluate(other, model):
                witness = model
                break
        emit(op, equivalent=witness is None, counterexample=witness)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
