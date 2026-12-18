# Assertions that explain

> A failing test should tell you what you expected, what you got, and where they diverged — without you adding a print statement.

Consider two ways to assert the same thing.

```python
assert response.json() == expected
```

```
E   AssertionError: assert {'id': 7, 'items': [...], 'total': 4200} == {'id': 7, 'items': [...], 'total': 4300}
```

```python
assert response.json()["total"] == 4300
```

```
E   assert 4200 == 4300
```

The second failure tells you the field and both values. The first dumps two dictionaries and leaves you to spot the difference. The difference is not cosmetic: in a suite of four hundred tests, "find the difference in this dump" is minutes per failure, times every failure, times every developer.

The skill in this chapter is writing assertions whose failure output is already a diagnosis.

## Assert the smallest thing that names the bug

Prefer narrow assertions over whole-object comparison:

```python
body = response.json()
assert body["status"] == "captured"
assert body["total_cents"] == 4200
assert len(body["items"]) == 2
```

Whole-object equality has one real use: detecting *unexpected* fields, which matters at API boundaries where an added field can break a client. There, assert the whole object deliberately, and accept the noisier failure. Everywhere else, narrow.

:::box note "The exception"

Snapshot tests are whole-object equality with the expected value stored in a file. They are excellent for large generated output (formatted HTML, compiled SQL) where writing the expectation by hand is impractical, and terrible as a substitute for thinking. A snapshot test that is updated with `--snapshot-update` on every red is a test that asserts "the output did not change since I last ran it", which is not a property anyone wants.

:::

## Structural diffs

When you must compare structures, use a tool that diffs them. pytest already does this well for dicts and lists, but for large nested payloads the output is truncated. Two habits help:

**Compare projections.** Build the smallest structure that contains the claim:

```python
got = [(item["sku"], item["qty"]) for item in body["items"]]
assert got == [("A-1", 2), ("B-7", 1)]
```

The failure is a two-line list diff, not a forty-line payload.

**Sort before comparing unordered results.** If the contract does not promise order, comparing raw lists makes the test depend on something the code never agreed to:

```python
assert sorted(got) == sorted(expected)
```

## Testing exceptions

The common mistake is asserting that *something* was raised:

```python
with pytest.raises(Exception):
    parse("")
```

This passes for a `KeyError`, a `TypeError` from a typo in the test, or a segfault in a dependency. Name the type and, where the message is part of the contract, match it:

```python
with pytest.raises(ValueError, match="empty document"):
    parse("")
```

`match` is a regex search, so keep it short and stable. Match the part a caller could rely on, not the whole sentence — otherwise every copy edit breaks the suite.

## Floating point

Never `==` two floats. Choose a tolerance and say why:

```python
assert result == pytest.approx(0.30000000000000004)
assert result == pytest.approx(1.5, rel=1e-9)
```

For money, the correct answer is to not use floats at all — integer cents, as in the databases course. If you inherit floats, test the rounding rule explicitly: `round(x, 2)` and banker's rounding are both sources of disputes with finance.

## Messages when the default is not enough

pytest rewrites assertions to show values, so most tests need no message. Add one when the assertion is about a property the reader cannot infer:

```python
assert not overlap(a, b), f"{a} and {b} should not overlap"
assert len(errors) == 0, f"unexpected errors: {errors}"
```

Do not write `assert x == 1, "x should be 1"`. The default output already says that, better.

## Assertion helpers, and when they hide too much

A helper that raises a domain-specific error makes intent readable:

```python
def assert_valid_receipt(receipt):
    assert receipt["currency"] == "USD"
    assert receipt["total_cents"] > 0
    assert receipt["paid_at"] is not None
```

Used across twenty tests, it encodes the invariant once. The risk is that when it fails, the traceback points into the helper, and the reader must open it to learn what broke. Name helpers after the invariant (`assert_valid_receipt`), keep them short, and do not nest them.

:::practice "Rewrite three assertions"

Open a test file you have written. Find three assertions that compare whole objects or use `assert result` (truthiness). Rewrite each as the narrowest assertion that still catches the bug you care about. Run the suite. Then break the code deliberately and read the new failure output.

:::

## Truthiness is not a claim

```python
assert result          # passes for 0? no. for []? no. for "0"? yes.
assert not errors      # passes for {}, "", 0.0
```

`assert result` tells the reader nothing about what `result` should be, and in Python it silently accepts any non-empty value. Write `assert result is not None`, `assert result == []`, or `assert result.is_ok()` — whichever is the actual claim.

:::resources
WATCH | Assertions that explain — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+assertions+explain | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Does every failure print both expected and actual, without a print statement?
- Are exceptions asserted by type, and by message where the message is a contract?
- Are floats compared with a tolerance, and money held in integer cents?
- Does any assertion silently pass for an empty value when empty is the bug?
:::
