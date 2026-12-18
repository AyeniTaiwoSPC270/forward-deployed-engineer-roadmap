# Lab 4 — Counting, before promising coverage

**5 hours · 33 hidden tests · pass 70**

## Goal

Build `counting.py`, a calculator for the seven counts that decide whether a test plan, a retry budget or an enumeration is feasible: ordered selections, unordered selections, arrangements with repeats, distributions into boxes, inclusion–exclusion over divisors, derangements, and the number of pairs.

Every answer is an exact integer. `C(100, 3)` is 161,700, not `1.617e5` — the point of the tool is that it can be trusted with numbers big enough that floating point would lose the last digits.

## Required interface

```
python counting.py <op> <input.json>
```

| `op` | Input | Meaning |
|---|---|---|
| `permutations` | `{"n":10,"k":3}` | `P(n,k) = n!/(n−k)!`; `0` when `k > n` |
| `combinations` | `{"n":10,"k":3}` | `C(n,k)`; `0` when `k > n` |
| `multiset` | `{"counts":[3,2,1]}` | arrangements of `n!/(c₁!c₂!…)` |
| `stars_bars` | `{"n":5,"k":3}` | `C(n+k−1, k−1)`, or `C(n−1,k−1)` with `"min_one": true` |
| `inclusion` | `{"limit":1000,"divisors":[3,5]}` | count in `1..limit` divisible by any divisor |
| `derangements` | `{"n":4}` | permutations with no fixed point |
| `pairs` | `{"n":40}` | `C(n,2)` |

Output: `{"op":…, "value": <int>, …echoed inputs…}`. `stars_bars` echoes `min_one`; `inclusion` echoes `limit` and `divisors`; the others echo the integers they used.

## Rules

- Standard library only; `math.comb`, `math.factorial`, `math.gcd` are allowed and preferred.
- All values are non-negative integers. Booleans in JSON are **not** integers for this contract — `true` is 65, not 1.
- `stars_bars` requires `k >= 1`; zero boxes is a usage error, not an empty distribution.
- `inclusion` requires divisors `>= 2`. A divisor of 1 means "everything", which is true but useless and almost always a data error.
- Inclusion–exclusion must handle **non-coprime** divisors: `[4, 6]` shares a factor, and the double-counted multiples of 12 must be subtracted once. Use `lcm`, not a product.
- Exit codes: `0` ok, `64` usage, `65` bad input, `70` unknown op.

## Errors

| Condition | Exit |
|---|---|
| missing args | 64 |
| missing key, non-integer, negative, boolean, empty `counts`/`divisors`, divisor < 2, `k = 0` for stars and bars | 65 |
| unknown `op` | 70 |

## Acceptance criteria

1. All seven counts are exact for large inputs (`C(100,97) == C(100,3)`), with no float arithmetic anywhere on the answer path.
2. `k > n` returns 0 for permutations and combinations; `stars_bars` returns 0 when `min_one` is true and `n < k`.
3. Inclusion–exclusion is correct for coprime and non-coprime divisor sets, verified against `[2,3,5]` on 30 → 22.
4. Derangements by the recurrence, with `D(0)=1`, `D(1)=0`, `D(4)=9`, `D(5)=44`.
5. `pairs` matches `C(n,2)` including `n = 0` and `n = 1`.
6. Exit codes exact; stdout empty on error.

## How it is marked

| Criterion | Marks |
|---|---|
| permutations and combinations, including the `k > n` and symmetry cases (8 tests) | 25 |
| multiset, stars and bars, the min-one case (8 tests) | 25 |
| inclusion–exclusion with shared factors (4 tests) | 20 |
| derangements and pairs (5 tests) | 15 |
| validation and exit codes (8 tests) | 15 |

## Hint ladder

1. **Use `math.comb`.** Writing `n! / (k!(n−k)!)` with factorial division produces a huge intermediate and, in other languages, an overflow. Python is forgiving; the habit is not.
2. **`k > n` is zero, not an error.** A selection of 5 from 3 is empty, and `stars_bars` with too few items and `min_one` is the same emptiness.
3. **Stars and bars.** The formula for at least one per box is the substitution `yᵢ = xᵢ − 1`, giving `C(n−1, k−1)`. If `n < k`, return 0.
4. **Inclusion–exclusion.** Iterate over subset sizes; alternate the sign; divide the limit by the **lcm** of the subset. A product is the classic bug, and `[4,6]` exposes it.
5. **Derangements.** `D(n) = (n−1)(D(n−1) + D(n−2))` with `D(0)=1`, `D(1)=0`; or `D(n) = n·D(n−1) + (−1)ⁿ`. The recurrence avoids computing `n!/e`.
6. **Echo the inputs.** The tests read `n` and `k` back from the output to check the report, not only the number.

## Fixtures

```
fixtures/podium.json        {"n":10,"k":3}          → 720, 120
fixtures/banana.json        {"counts":[3,2,1]}      → 60
fixtures/stars.json         {"n":5,"k":3}           → 21
fixtures/stars_min_one.json {"n":5,"k":3,"min_one":true} → 6
fixtures/divisors.json      {"limit":1000,"divisors":[3,5]} → 467
fixtures/derange.json       {"n":4}                 → 9
fixtures/configs.json       {"n":40}                → 780 pairs
```

## Professional detail

This is the tool you run in the meeting where someone says "we'll test all the combinations". The product rule and the binomial coefficient turn a feeling into a number in ten seconds: 40 config options is 780 pairs (pairwise testing), 12 toggles is 4,096 cases (exhaustive is fine), 20 flags is 1,048,576 (it is not).

The second professional detail is the refusal: a divisor of 1 or a zero-box distribution is a data error, reported as `error:`, not silently answered with a vacuous truth. Precision about the edge cases is what makes a counting tool trustworthy.
