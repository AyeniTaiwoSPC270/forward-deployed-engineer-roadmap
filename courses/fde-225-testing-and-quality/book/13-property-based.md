# Properties instead of examples

> An example test says "this input gives that output". A property test says "for every input, this invariant holds" — and then goes looking for the input that breaks it.

## The idea

You write a property: a statement that must be true for all valid inputs. The framework generates hundreds of inputs, shrinks any failure to a minimal case, and reports it.

```python
# Hypothesis
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_reverse_twice(xs):
    assert list(reversed(list(reversed(xs)))) == xs
```

One line of property, a hundred generated cases, and when it fails you get the smallest failing list, not a random 400-element monster.

## Properties that are worth writing

Five categories, in rough order of value.

**Round-trip.** encode then decode returns the original. Serialise and parse, compress and decompress, encrypt and decrypt, format and parse. This catches an enormous class of bugs and takes one line.

**Invariants.** A sorted list is non-decreasing. A parsed total equals the sum of the parts. A deduplicated list has no repeats and the same set of elements. A normalised vector has length 1.

**Metamorphic.** If you cannot compute the expected output, relate two runs: doubling the input doubles the output; adding an element cannot reduce the maximum; permuting the input does not change the set.

**Idempotence.** Applying twice equals applying once. Critical for retries, migrations, and anything with an `upsert`.

**Oracle comparison.** Compare a fast implementation against a slow, obviously correct one. The slow version is the specification.

```python
@given(st.lists(st.integers(), min_size=1))
def test_max_is_upper_bound(xs):
    m = max(xs)
    assert all(x <= m for x in xs)
    assert m in xs
```

## Generators are the design

The quality of a property test is the quality of its generator. `st.integers()` will find zero and negatives; it will not find your domain's edge cases unless you tell it.

```python
from hypothesis import strategies as st

money = st.integers(min_value=0, max_value=10**9)   # cents
email = st.emails()
iso_date = st.dates().map(lambda d: d.isoformat())
```

Use `st.builds` for domain objects, `st.one_of` for variants, `st.sampled_from` for enums, `st.text()` with explicit alphabets when unicode is not the point.

The trap: a generator that only produces valid data tests the happy path a hundred times. Include the invalid cases deliberately — empty, zero, maximum, unicode, duplicate keys — or write a separate property for rejection.

## Shrinking, and why it matters

When a generated case fails, the framework reduces it while the failure persists. A failing 200-element list becomes `[0]`. A failing string of unicode becomes `"\x00"`.

Shrinking is the feature that makes property tests debuggable. It works best when the property is simple and fails for one reason; when a property fails for several reasons at once, shrinking can land on a case that hides the one you care about.

Practical response: one property per test, named after the invariant. `test_encode_decode_roundtrip` not `test_serialiser`.

## Where property tests earn their keep

**Parsers and serialisers.** Round-trip plus "never raises on arbitrary bytes, either parses or returns a clean error".

**Money and arithmetic.** Associativity where it should hold, no negative balances after a valid sequence of operations, totals equal the sum of parts.

**State machines.** Model-based testing: describe the allowed transitions, generate sequences, check the model and the implementation agree. This finds concurrency and state bugs that example tests miss.

**Data transformations.** Idempotence, order independence, and "row count is preserved" are three properties that catch most pipeline bugs.

**Compression, encoding, hashing.** Round-trip and determinism.

```python
@given(st.lists(st.text()))
def test_dedupe_preserves_set_and_order(xs):
    out = dedupe(xs)
    assert set(out) == set(xs)
    assert len(out) == len(set(out))
    # first occurrence order
    firsts = []
    for x in xs:
        if x not in firsts:
            firsts.append(x)
    assert out == firsts
```

## The costs

**Runtime.** A hundred examples per property is slower than one example. Keep property tests in the normal suite with a modest example count, and run a longer profile nightly.

**Non-determinism in the report.** A failure may not reproduce with a different seed. Hypothesis records the failing example in a database; commit that file or print the seed in CI.

**False properties.** A property that is subtly wrong sends you chasing a bug in correct code. When a property fails, first check the property against a hand-computed case.

**Not a replacement for examples.** Examples document intent and are readable in review. Properties find edge cases. A good suite has both, and the split is roughly: examples for the contract, properties for the invariants.

## A worked example: an interval merger

Given a list of `(start, end)` intervals, merge overlapping ones.

Properties:

1. **Sorted and non-overlapping**: every interval ends before the next begins.
2. **Coverage preserved**: every point covered by an input interval is covered by an output interval.
3. **Idempotent**: merging the output again returns it unchanged.
4. **Order independent**: shuffling the input does not change the output (after sorting).
5. **Count never grows**: the output has at most as many intervals as the input.

```python
import random
from hypothesis import given, strategies as st

def merge(intervals):
    out = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out

@given(st.lists(st.tuples(st.integers(0, 100), st.integers(0, 100))))
def test_merge_properties(pairs):
    ivs = [(min(a, b), max(a, b)) for a, b in pairs]
    out = merge(ivs)
    assert all(x[1] < y[0] or x[1] >= y[0] for x, y in zip(out, out[1:]))
    assert len(out) <= len(ivs)
    assert merge(out) == out
```

Property 5 is the one that catches the subtle bug: an implementation that appends an interval before checking containment can return more intervals than it received.

## When to reach for it

Write a property when the invariant is easier to state than the examples, when the input space is large or adversarial, or when the code is a parser, a serialiser, or a transformation. Skip it when the behaviour is genuinely a short list of cases — a pricing table with four rules is better tested as four examples.

:::practice "Convert one test suite"
1. Take a function with existing example tests. List the invariants it must satisfy.
2. Write a round-trip property if there is a natural inverse.
3. Write an idempotence property if the function can be applied twice.
4. Write a generator for the domain, including the edge values.
5. Run with 200 examples, then shrink a deliberate bug and read the minimal case.
6. Keep the examples that document intent; delete the ones the property subsumes.
:::

:::resources
WATCH | Properties instead of examples — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+properties+instead+examples | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I write round-trip and idempotence properties wherever they apply.
- My generators include the domain edges, not just well-formed values.
- A failing property gives a minimal case I can paste into a regression test.
:::
