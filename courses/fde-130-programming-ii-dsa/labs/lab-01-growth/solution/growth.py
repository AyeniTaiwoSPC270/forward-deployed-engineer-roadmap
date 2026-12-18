"""FDE-130 Lab 1 — reference solution: counting steps and classifying growth."""

import argparse
import json
import math
import sys


class Ticker:
    """Counts operations. One tick per operation, by specification."""

    __slots__ = ("steps",)

    def __init__(self):
        self.steps = 0

    def tick(self):
        self.steps += 1


def case_constant(n: int, t: Ticker) -> None:
    for _ in range(10):
        t.tick()


def case_linear_scan(n: int, t: Ticker) -> None:
    for _ in range(n):
        t.tick()


def case_binary_search(n: int, t: Ticker) -> None:
    lo, hi = 0, n
    while lo < hi:
        t.tick()
        mid = (lo + hi) // 2
        if mid < n:            # range(n)[mid] is always < n
            lo = mid + 1
        else:
            hi = mid


def case_pair_scan(n: int, t: Ticker) -> None:
    for i in range(n):
        for _ in range(i + 1, n):
            t.tick()


def case_bubble(n: int, t: Ticker) -> None:
    xs = list(range(n, 0, -1))
    for end in range(len(xs) - 1, 0, -1):
        for i in range(end):
            t.tick()
            if xs[i] > xs[i + 1]:
                xs[i], xs[i + 1] = xs[i + 1], xs[i]


def case_fib_naive(n: int, t: Ticker) -> int:
    t.tick()
    if n < 2:
        return n
    return case_fib_naive(n - 1, t) + case_fib_naive(n - 2, t)


CASES = {
    "constant": case_constant,
    "linear_scan": case_linear_scan,
    "binary_search": case_binary_search,
    "pair_scan": case_pair_scan,
    "bubble": case_bubble,
    "fib_naive": case_fib_naive,
}

TABLE_SIZES = [100, 200, 400, 800]
EXPONENTIAL_SIZES = [10, 12, 14, 16]
CLASSIFY_SIZES = {"polynomial": [250, 500, 1000, 2000], "fib_naive": [8, 12, 16, 20]}


def count(case: str, n: int) -> int:
    if case not in CASES:
        raise KeyError(case)
    if n < 0:
        raise ValueError("n must not be negative")
    if case == "fib_naive" and n > 30:
        raise ValueError("fib_naive is limited to n <= 30")
    t = Ticker()
    CASES[case](n, t)
    return t.steps


def sizes_for(case: str) -> list[int]:
    return EXPONENTIAL_SIZES if case == "fib_naive" else TABLE_SIZES


def classify(case: str) -> str:
    """Decide the growth class from step counts at four increasing sizes.

    The slope of log(steps) against log(n) is 0 for constant, near 0 for
    logarithmic, 1 for linear, 2 for quadratic and well above 2 for exponential.
    """
    if case not in CASES:
        raise KeyError(case)
    sizes = CLASSIFY_SIZES["fib_naive" if case == "fib_naive" else "polynomial"]
    steps = [count(case, n) for n in sizes]
    if len(set(steps)) == 1:
        return "constant"
    slope = math.log(steps[-1] / steps[0]) / math.log(sizes[-1] / sizes[0])
    if slope < 0.35:
        return "logarithmic"
    if slope < 1.25:
        return "linear"
    if slope < 2.6:
        return "quadratic"
    return "exponential"


def table(case: str) -> list[dict]:
    rows = []
    previous = None
    for n in sizes_for(case):
        steps = count(case, n)
        ratio = None if previous in (None, 0) else round(steps / previous, 2)
        rows.append({"case": case, "n": n, "steps": steps, "ratio": ratio})
        previous = steps
    return rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="growth")
    sub = parser.add_subparsers(dest="command", required=True)
    p_count = sub.add_parser("count")
    p_count.add_argument("case")
    p_count.add_argument("n", type=int)
    p_classify = sub.add_parser("classify")
    p_classify.add_argument("case")
    p_table = sub.add_parser("table")
    p_table.add_argument("case")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "count":
            print(json.dumps({"case": args.case, "n": args.n,
                              "steps": count(args.case, args.n)}))
        elif args.command == "classify":
            print(classify(args.case))
        else:
            for row in table(args.case):
                print(json.dumps(row))
    except KeyError:
        print(f"growth: unknown case: {args.case}", file=sys.stderr)
        return 64
    except ValueError as exc:
        print(f"growth: {exc}", file=sys.stderr)
        return 65
    return 0


if __name__ == "__main__":
    sys.exit(main())
