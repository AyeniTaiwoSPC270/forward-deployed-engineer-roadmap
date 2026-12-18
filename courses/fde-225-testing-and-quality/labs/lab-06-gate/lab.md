# Lab 6 — The quality gate

**6 hours · 19 hidden tests · pass 70**

## Goal

Build `gate.py`, the program that decides whether a pull request may merge: it reads one results file, applies a policy, and returns an exit code a CI system can trust. The hard part is not the arithmetic; it is refusing to pass when the evidence is missing or malformed.

## Required interface

```
python gate.py <results.json>
```

Input:

```json
{
  "tests":    {"passed": 118, "failed": 2},
  "coverage": {"changed_lines": 40, "covered": 34},
  "mutation": {"killed": 8, "total": 10},
  "flake":    {"runs": 500, "flaky": 3},
  "policy":   {"min_changed_coverage": 0.8}
}
```

`policy` is optional; the defaults are:

| key | default | meaning |
|---|---|---|
| `max_failed_tests` | `0` | failures allowed |
| `min_changed_coverage` | `0.8` | covered / changed lines |
| `min_mutation_score` | `0.6` | killed / total |
| `max_flake_rate` | `0.02` | flaky / runs |

Output on stdout, keys sorted, exit code:

```json
{
  "checks": [
    {"name": "tests", "value": 2, "threshold": 0, "ok": false,
     "detail": "2 failed test(s), limit 0"},
    {"name": "coverage", "value": 0.85, "threshold": 0.8, "ok": true,
     "detail": "34/40 changed lines covered"},
    {"name": "mutation", "value": 0.8, "threshold": 0.6, "ok": true,
     "detail": "8/10 mutants killed"},
    {"name": "flake", "value": 0.006, "threshold": 0.02, "ok": true,
     "detail": "3 flaky of 500 runs"}
  ],
  "status": "fail",
  "exit": 1
}
```

- Ratios are rounded to 4 decimal places. When a denominator is zero, the value is `null` and the check **fails** with detail starting `"no data"` — an empty mutation run is not a perfect score.
- `status` is `"pass"` when every check is ok, otherwise `"fail"`; `exit` is `0` or `1` to match.
- Checks always appear in the order tests, coverage, mutation, flake.
- Bad policy keys, negative counts, non-integer counts (other than the ratio fields' denominators), or a missing section: stderr `invalid input: <what>`, stdout `null`, exit `2`.
- Unknown keys at the top level are ignored.

## What the hidden tests check

- An all-green input: four checks, status pass, exit 0.
- Each check failing on its own, with the right `value`, `threshold`, and detail.
- One failure among green checks still fails the gate.
- Ratio rounding and the zero-denominator rule for coverage, mutation, and flake.
- Policy overrides, including a stricter threshold that turns a pass into a fail.
- Invalid input cases: missing section, negative count, string count, unknown policy key.
- Check ordering, key sorting (compare raw text), and exit codes.

:::terminal
$ python gate.py results.json; echo "exit=$?"
$ python -m pytest tests/ -q
:::
