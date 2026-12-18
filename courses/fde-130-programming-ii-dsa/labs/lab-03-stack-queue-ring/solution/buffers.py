"""FDE-130 Lab 3 — reference solution: stack, queue and ring buffer."""

import argparse
import json
import sys
from collections import deque


class BufferError(Exception):
    code = 71


class EmptyError(BufferError):
    code = 70


class ConfigError(BufferError):
    code = 65


class Stack:
    cap = -1

    def __init__(self):
        self._items = []

    def put(self, value):
        self._items.append(value)
        return None

    def get(self):
        if not self._items:
            raise EmptyError("empty")
        return self._items.pop()

    def peek(self):
        if not self._items:
            raise EmptyError("empty")
        return self._items[-1]

    def dump(self):
        return list(reversed(self._items))

    def size(self):
        return len(self._items)


class Queue:
    cap = -1

    def __init__(self):
        self._items = deque()

    def put(self, value):
        self._items.append(value)
        return None

    def get(self):
        if not self._items:
            raise EmptyError("empty")
        return self._items.popleft()

    def peek(self):
        if not self._items:
            raise EmptyError("empty")
        return self._items[0]

    def dump(self):
        return list(self._items)

    def size(self):
        return len(self._items)


class Ring:
    def __init__(self, capacity):
        if capacity < 1:
            raise ConfigError("ring capacity must be a positive integer")
        self.cap = capacity
        self._slots = [None] * capacity
        self._head = 0
        self._size = 0

    def put(self, value):
        displaced = None
        if self._size == self.cap:
            displaced = self._slots[self._head]
            self._head = (self._head + 1) % self.cap
        else:
            self._size += 1
        self._slots[(self._head + self._size - 1) % self.cap] = value
        return displaced

    def get(self):
        if self._size == 0:
            raise EmptyError("empty")
        value = self._slots[self._head]
        self._head = (self._head + 1) % self.cap
        self._size -= 1
        return value

    def peek(self):
        if self._size == 0:
            raise EmptyError("empty")
        return self._slots[self._head]

    def dump(self):
        return [self._slots[(self._head + i) % self.cap] for i in range(self._size)]

    def size(self):
        return self._size


MODES = {
    "stack": ({"push": "put", "pop": "get", "peek": "peek", "dump": "dump",
               "size": "size", "cap": "cap"}, Stack),
    "queue": ({"enqueue": "put", "dequeue": "get", "peek": "peek", "dump": "dump",
               "size": "size", "cap": "cap"}, Queue),
    "ring": ({"put": "put", "get": "get", "peek": "peek", "dump": "dump",
              "size": "size", "cap": "cap"}, Ring),
}

TAKES_VALUE = {"put"}


def make_buffer(mode, capacity):
    ops, cls = MODES[mode]
    return (ops, cls(capacity) if cls is Ring else cls())


def run_script(mode, capacity, path):
    ops, buf = make_buffer(mode, capacity)
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        raise ConfigError(f"no such file: {path}")

    out = []
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        op, args = parts[0], parts[1:]
        if op not in ops:
            raise BufferError(f"line {number}: unknown op: {op}")
        method = ops[op]
        expected = 1 if method in TAKES_VALUE else 0
        if len(args) != expected:
            raise BufferError(
                f"line {number}: {op} takes {expected} argument(s), got {len(args)}"
            )
        if expected:
            try:
                value = int(args[0])
            except ValueError:
                raise BufferError(f"line {number}: not an integer: {args[0]}")
            result = buf.put(value)
        elif method == "cap":
            result = buf.cap
        elif method == "size":
            result = buf.size()
        elif method == "dump":
            result = buf.dump()
        else:
            result = buf.get() if method == "get" else buf.peek()
        out.append(json.dumps({"line": number, "op": op, "value": result,
                               "size": buf.size()}))
    return out


def build_parser():
    parser = argparse.ArgumentParser(prog="buffers")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("stack", "queue"):
        p = sub.add_parser(name)
        p.add_argument("ops_file")
    p_ring = sub.add_parser("ring")
    p_ring.add_argument("capacity")
    p_ring.add_argument("ops_file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "ring":
            try:
                capacity = int(args.capacity)
            except ValueError:
                raise ConfigError("ring capacity must be a positive integer")
            lines = run_script("ring", capacity, args.ops_file)
        else:
            lines = run_script(args.command, 0, args.ops_file)
        for line in lines:
            print(line)
    except BufferError as exc:
        print(f"buffers: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
