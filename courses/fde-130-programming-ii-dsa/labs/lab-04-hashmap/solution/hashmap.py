"""FDE-130 Lab 4 — reference solution: open addressing with linear probing."""

import argparse
import json
import sys

TOMBSTONE = object()


class MapError(Exception):
    code = 71


class ConfigError(MapError):
    code = 65


def fnv1a(key, capacity):
    h = 0x811C9DC5
    for byte in key.encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h % capacity


class HashMap:
    def __init__(self, capacity=4):
        if capacity < 1:
            raise ConfigError("capacity must be a positive integer")
        self._slots = [None] * capacity
        self._size = 0
        self._tombstones = 0
        self.max_probes = 0

    @property
    def capacity(self):
        return len(self._slots)

    @property
    def size(self):
        return self._size

    @property
    def tombstones(self):
        return self._tombstones

    def _locate(self, key):
        """Return (index, found, probes) for key.

        index is the matching slot when found, otherwise the first reusable slot
        (tombstone or empty) along the probe sequence.
        """
        start = fnv1a(key, self.capacity)
        probes = 0
        first_free = None
        for step in range(self.capacity):
            index = (start + step) % self.capacity
            probes += 1
            slot = self._slots[index]
            if slot is None:
                if first_free is None:
                    first_free = index
                break
            if slot is TOMBSTONE:
                if first_free is None:
                    first_free = index
                continue
            if slot[0] == key:
                return index, True, probes
        return first_free, False, probes

    def put(self, key, value):
        index, found, probes = self._locate(key)
        self.max_probes = max(self.max_probes, probes)
        if not found and index is None:
            raise MapError("table full: no reusable slot")
        if found:
            self._slots[index] = (key, value)
        else:
            if self._slots[index] is TOMBSTONE:
                self._tombstones -= 1
            self._slots[index] = (key, value)
            self._size += 1
            if (self._size + self._tombstones) * 2 > self.capacity:
                self._rehash(self.capacity * 2)
        return probes

    def get(self, key):
        index, found, probes = self._locate(key)
        self.max_probes = max(self.max_probes, probes)
        return (self._slots[index][1] if found else None), probes

    def delete(self, key):
        index, found, probes = self._locate(key)
        self.max_probes = max(self.max_probes, probes)
        if not found:
            return None, probes
        value = self._slots[index][1]
        self._slots[index] = TOMBSTONE
        self._size -= 1
        self._tombstones += 1
        return value, probes

    def _rehash(self, capacity):
        live = [slot for slot in self._slots
                if slot is not None and slot is not TOMBSTONE]
        self._slots = [None] * capacity
        self._size = 0
        self._tombstones = 0
        for key, value in live:
            index, found, _ = self._locate(key)
            self._slots[index] = (key, value)
            self._size += 1

    def dump(self):
        out = []
        for slot in self._slots:
            if slot is None:
                out.append(None)
            elif slot is TOMBSTONE:
                out.append("tombstone")
            else:
                out.append({"key": slot[0], "value": slot[1]})
        return out


ARITY = {"put": 2, "get": 1, "delete": 1, "size": 0, "capacity": 0, "dump": 0}


def read_script(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().splitlines()
    except OSError:
        raise ConfigError(f"no such file: {path}")


def run_script(path, capacity, emit):
    lines = read_script(path)
    table = HashMap(capacity)
    out = []
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        op, args = parts[0], parts[1:]
        if op not in ARITY:
            raise MapError(f"line {number}: unknown op: {op}")
        if len(args) != ARITY[op]:
            raise MapError(
                f"line {number}: {op} takes {ARITY[op]} argument(s), got {len(args)}"
            )
        probes = 0
        if op == "put":
            try:
                value = int(args[1])
            except ValueError:
                raise MapError(f"line {number}: not an integer: {args[1]}")
            probes = table.put(args[0], value)
            result = None
        elif op == "get":
            result, probes = table.get(args[0])
        elif op == "delete":
            result, probes = table.delete(args[0])
        elif op == "size":
            result = table.size
        elif op == "capacity":
            result = table.capacity
        else:
            result = table.dump()
        if emit:
            out.append(json.dumps({"line": number, "op": op, "value": result,
                                   "size": table.size, "capacity": table.capacity,
                                   "probes": probes}))
    if not emit:
        out.append(json.dumps({"size": table.size, "capacity": table.capacity,
                               "tombstones": table.tombstones,
                               "max_probes": table.max_probes}))
    return out


def build_parser():
    parser = argparse.ArgumentParser(prog="hashmap")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "stats"):
        p = sub.add_parser(name)
        p.add_argument("ops_file")
        p.add_argument("--capacity", default="4")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        try:
            capacity = int(args.capacity)
        except ValueError:
            raise ConfigError("capacity must be a positive integer")
        lines = run_script(args.ops_file, capacity, emit=args.command == "run")
        for line in lines:
            print(line)
    except MapError as exc:
        print(f"hashmap: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
