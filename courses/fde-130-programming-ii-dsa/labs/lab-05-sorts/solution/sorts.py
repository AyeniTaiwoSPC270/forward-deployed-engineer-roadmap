"""FDE-130 Lab 5 — reference solution: three instrumented sorts."""

import argparse
import json
import sys

ALGOS = ("insertion", "merge", "quick")


class SortError(Exception):
    code = 71


class UnknownAlgorithm(SortError):
    code = 64


class FileError(SortError):
    code = 65


class Counters:
    def __init__(self):
        self.comparisons = 0
        self.moves = 0

    def cmp(self):
        self.comparisons += 1

    def move(self, count=1):
        self.moves += count


def insertion_sort(records, counters):
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0:
            counters.cmp()
            if records[j][0] <= current[0]:
                break
            records[j + 1] = records[j]
            counters.move()
            j -= 1
        records[j + 1] = current
        counters.move()
    return records


def merge_sort(records, counters):
    if len(records) <= 1:
        return list(records)
    mid = len(records) // 2
    left = merge_sort(records[:mid], counters)
    right = merge_sort(records[mid:], counters)
    return _merge(left, right, counters)


def _merge(left, right, counters):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        counters.cmp()
        if left[i][0] <= right[j][0]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
        counters.move()
    while i < len(left):
        out.append(left[i])
        counters.move()
        i += 1
    while j < len(right):
        out.append(right[j])
        counters.move()
        j += 1
    return out


def quick_sort(records, counters):
    _quick(records, 0, len(records) - 1, counters)
    return records


def _quick(records, lo, hi, counters):
    if lo >= hi:
        return
    pivot = records[(lo + hi) // 2][0]
    lt, i, gt = lo, lo, hi
    while i <= gt:
        counters.cmp()
        value = records[i][0]
        if value < pivot:
            records[lt], records[i] = records[i], records[lt]
            counters.move(2)
            lt += 1
            i += 1
        elif value > pivot:
            records[i], records[gt] = records[gt], records[i]
            counters.move(2)
            gt -= 1
        else:
            i += 1
    _quick(records, lo, lt - 1, counters)
    _quick(records, gt + 1, hi, counters)


SORTERS = {"insertion": insertion_sort, "merge": merge_sort, "quick": quick_sort}


def read_records(path):
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        raise FileError(f"no such file: {path}")
    records = []
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        if len(parts) != 2:
            raise SortError(f"line {number}: expected '<int> <tag>'")
        try:
            value = int(parts[0])
        except ValueError:
            raise SortError(f"line {number}: not an integer: {parts[0]}")
        records.append((value, parts[1]))
    return records


def sort_with(algo, records):
    if algo not in SORTERS:
        raise UnknownAlgorithm(f"unknown algorithm: {algo}")
    counters = Counters()
    data = [(value, tag) for value, tag in records]
    result = SORTERS[algo](data, counters)
    return {
        "algo": algo,
        "n": len(records),
        "comparisons": counters.comparisons,
        "moves": counters.moves,
        "values": [value for value, _ in result],
        "tags": [tag for _, tag in result],
    }


def build_parser():
    parser = argparse.ArgumentParser(prog="sorts")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("insertion", "merge", "quick", "compare"):
        p = sub.add_parser(name)
        p.add_argument("records_file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        records = read_records(args.records_file)
        if args.command == "compare":
            results = [sort_with(algo, records) for algo in ALGOS]
        else:
            results = [sort_with(args.command, records)]
        for result in results:
            print(json.dumps(result))
    except SortError as exc:
        print(f"sorts: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
