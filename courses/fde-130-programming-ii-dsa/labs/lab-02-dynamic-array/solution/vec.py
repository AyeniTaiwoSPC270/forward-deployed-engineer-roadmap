"""FDE-130 Lab 2 — reference solution: a vector with explicit capacity."""

import argparse
import json
import sys


class VectorError(Exception):
    """Base class for vector errors with an exit code."""


class BoundsError(VectorError):
    code = 70


class ScriptError(VectorError):
    code = 71


class FileError(VectorError):
    code = 65


class Vector:
    def __init__(self):
        self._data = [None]
        self._length = 0
        self._capacity = 1
        self.reallocations = 0

    # -- internals ---------------------------------------------------------
    def _resize(self, capacity):
        self.reallocations += 1
        new = [None] * capacity
        for i in range(self._length):
            new[i] = self._data[i]
        self._data = new
        self._capacity = capacity

    def _maybe_grow(self):
        if self._length == self._capacity:
            self._resize(self._capacity * 2)

    def _maybe_shrink(self):
        if self._capacity > 1 and self._length * 4 <= self._capacity:
            self._resize(max(1, self._capacity // 2))

    def _check(self, index, allow_end=False):
        limit = self._length if allow_end else self._length - 1
        if index < 0 or index > limit:
            raise BoundsError(f"index out of range: {index}")

    # -- public operations -------------------------------------------------
    def __len__(self):
        return self._length

    @property
    def capacity(self):
        return self._capacity

    def items(self):
        return self._data[: self._length]

    def __getitem__(self, index):
        self._check(index)
        return self._data[index]

    def __setitem__(self, index, value):
        self._check(index)
        self._data[index] = value

    def push(self, value):
        self._maybe_grow()
        self._data[self._length] = value
        self._length += 1

    def pop(self):
        if self._length == 0:
            raise BoundsError("empty")
        self._length -= 1
        value = self._data[self._length]
        self._data[self._length] = None
        self._maybe_shrink()
        return value

    def insert(self, index, value):
        self._check(index, allow_end=True)
        self._maybe_grow()
        for i in range(self._length, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = value
        self._length += 1

    def delete(self, index):
        self._check(index)
        for i in range(index, self._length - 1):
            self._data[i] = self._data[i + 1]
        self._length -= 1
        self._data[self._length] = None
        self._maybe_shrink()

    def find(self, value):
        for i in range(self._length):
            if self._data[i] == value:
                return i
        return -1


ARITY = {
    "push": 1, "pop": 0, "get": 1, "set": 2, "insert": 2,
    "delete": 1, "find": 1, "len": 0, "cap": 0, "items": 0,
}


def to_int(token, line_no):
    try:
        return int(token)
    except ValueError:
        raise ScriptError(f"line {line_no}: not an integer: {token}")


def execute(op, args, vec, line_no):
    if op in ("get", "set", "insert", "delete"):
        args = [to_int(args[0], line_no)] + [to_int(a, line_no) for a in args[1:]]
    elif op in ("push", "find"):
        args = [to_int(args[0], line_no)]

    if op == "push":
        vec.push(args[0])
    elif op == "pop":
        return vec.pop()
    elif op == "get":
        return vec[args[0]]
    elif op == "set":
        vec[args[0]] = args[1]
    elif op == "insert":
        vec.insert(args[0], args[1])
    elif op == "delete":
        vec.delete(args[0])
    elif op == "find":
        return vec.find(args[0])
    elif op == "len":
        return len(vec)
    elif op == "cap":
        return vec.capacity
    elif op == "items":
        return vec.items()
    return None


def run_script(path):
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        raise FileError(f"no such file: {path}")

    vec = Vector()
    output = []
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        op, args = parts[0], parts[1:]
        if op not in ARITY:
            raise ScriptError(f"line {number}: unknown op: {op}")
        if len(args) != ARITY[op]:
            raise ScriptError(
                f"line {number}: {op} takes {ARITY[op]} argument(s), got {len(args)}"
            )
        value = execute(op, args, vec, number)
        output.append(json.dumps({"line": number, "op": op, "value": value,
                                  "len": len(vec), "cap": vec.capacity}))
    return output


def growth(n):
    vec = Vector()
    for i in range(n):
        vec.push(i)
    return {"n": n, "pushes": n, "reallocations": vec.reallocations,
            "capacity": vec.capacity}


def build_parser():
    parser = argparse.ArgumentParser(prog="vec")
    sub = parser.add_subparsers(dest="command", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("ops_file")
    p_growth = sub.add_parser("growth")
    p_growth.add_argument("n", type=int)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "run":
            lines = run_script(args.ops_file)
            for line in lines:
                print(line)
        else:
            if args.n < 0:
                print("vec: n must not be negative", file=sys.stderr)
                return 65
            print(json.dumps(growth(args.n)))
    except VectorError as exc:
        print(f"vec: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
