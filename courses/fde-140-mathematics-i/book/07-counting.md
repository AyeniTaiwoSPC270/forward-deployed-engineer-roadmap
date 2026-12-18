# Counting: permutations, combinations, inclusion–exclusion

> "How many test cases is that?" is a counting question, and the answer is usually larger than anyone in the room expects.

Counting is where discrete maths becomes immediately practical. Every estimate of test coverage, every estimate of a search space, every "can we just try all the combinations" is a counting problem, and the formulas are four rules plus two corrections.

## The two rules

**Product rule.** If a choice has `a` options and an independent choice has `b`, the pair has `a·b`. Three feature flags: 8 configurations. A password of 8 characters from 62: `62^8 ≈ 2.2 × 10^14`.

**Sum rule.** If the options are in disjoint categories with `a` and `b` options, there are `a + b`. "Accept a card or a bank transfer": if there are 5 cards and 3 transfer methods, 8 ways.

The product rule is the one that surprises. Anything with an "and" of independent choices multiplies:

- a request with 5 optional filters: `2^5 = 32` combinations;
- a form with 4 fields of 10 valid values: 10,000 states to test;
- a permissions model with 3 roles × 4 resources × 2 actions: 24 rules.

When someone says "we'll test all combinations", apply the product rule first and see whether the number is 32 or 32 million.

## Permutations: order matters

The number of ways to arrange n distinct items is `n!`. The number of ways to choose and arrange k from n is

```
P(n, k) = n! / (n − k)!
```

`P(10, 3) = 720` — the number of podiums from 10 runners, and the number of distinct ordered triples you can draw from 10 items. In code, `itertools.permutations(xs, k)`.

Arrangements with repeats are different: the number of distinct strings from the letters of "BANANA" is `6! / (3!·2!·1!) = 60`, dividing by the factorial of each repeated letter's count. The same formula sizes the number of distinct orderings of a build graph with indistinguishable steps.

## Combinations: order does not

Choosing k from n without order:

```
C(n, k) = n! / (k! (n − k)!)
```

`C(10, 3) = 120`. This is the count of subsets of size k, and it is what you want for "choose 3 of the 10 fields to vary". `itertools.combinations`.

The identity `C(n, k) = C(n, n−k)` is why choosing 97 of 100 is the same count as choosing 3 — and why "test all pairs" is `C(n, 2) = n(n−1)/2`, quadratic. That is the number behind pairwise testing: 50 config options give 1,225 pairs, which is why pairwise tools exist instead of exhaustive testing.

## Stars and bars: distributing identical things

The number of ways to put n identical items into k distinct boxes is

```
C(n + k − 1, k − 1)
```

Five identical jobs across three workers: `C(7, 2) = 21`. This is the count of non-negative integer solutions to `x₁ + … + x_k = n`, which appears whenever you shard, allocate quota, or distribute rate-limit budget.

If each box must get at least one, substitute `yᵢ = xᵢ − 1`: `C(n − 1, k − 1)`. The substitution trick — shift the variable so the constraint becomes the standard form — is the whole method.

## Inclusion–exclusion

When categories overlap, adding sizes double-counts.

```
|A ∪ B| = |A| + |B| − |A ∩ B|
|A ∪ B ∪ C| = |A| + |B| + |C| − |A∩B| − |A∩C| − |B∩C| + |A∩B∩C|
```

Alternating signs, all intersections. The classic application: **how many numbers from 1 to 1000 are divisible by 3 or 5?**

`⌊1000/3⌋ + ⌊1000/5⌋ − ⌊1000/15⌋ = 333 + 200 − 66 = 467`.

In data work: "how many customers are in segment A or B" — subtract the overlap, or you will report more customers than exist. In test coverage: "how many behaviours are covered by suite 1 or suite 2" — same correction, and the same bug if you skip it.

The general principle for counting "at least one":

```
|union| = total − |none|
```

which is often easier: "at least one failing test" is "not all passing". Complement counting turns a messy union into a clean product.

## Derangements and the "no fixed point" count

The number of permutations of n items with no item in its original position is

```
D(n) = n! · (1 − 1/1! + 1/2! − … + (−1)^n/n!)  ≈ n!/e
```

`D(4) = 9`. This is the count behind "shuffle without any element staying put", and it appears in testing when you want a permutation that changes every field. It is also the cleanest example of inclusion–exclusion with n sets.

## What to do with the number

The output of a counting problem is a decision:

- 32 combinations: test them all.
- 1,225 pairs: pairwise generation, not exhaustive.
- `2^40`: sampling plus a risk argument, and say so.
- `62^8` password space: irrelevant if the users choose "password1", which is an entropy argument (FDE-240).

:::practice "Count before you test"
1. A checkout form has 4 optional add-ons, 3 shipping methods and 2 payment types. How many combinations, and how many if an add-on requires a specific shipping method?
2. How many distinct 6-character codes from 26 letters and 10 digits if repeats are allowed? If they are not? Which is enough for 10 million vouchers?
3. Count the numbers 1..10,000 divisible by 4 or 6, using inclusion–exclusion, and verify with a one-line Python expression.
4. `C(n, 2)` pairs from n = 40 config options: how many, and how many hours at 30 seconds per test? What does a pairwise tool reduce it to?
5. In how many ways can 12 identical alerts be assigned to 4 on-call engineers, and how many if each must get at least one?
:::

The habit: before promising full coverage, multiply. The product rule is the cheapest estimate in engineering, and the most frequently skipped.

:::resources
WATCH | Counting: permutations, combinations, inclusion–exclusion — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+counting+permutations+combinations+inclusion+exclusion | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
