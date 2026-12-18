# Notation, identities, and proof templates

> The page you will come back to: every symbol in this book, the identities worth knowing by sight, and the four proof templates with a worked example each.

## Notation

| Symbol | Meaning | First used |
|---|---|---|
| `∈`, `∉` | is a member of, is not a member of | 2 |
| `⊆`, `⊂` | subset, proper subset | 2 |
| `∪`, `∩`, `\`, `△` | union, intersection, difference, symmetric difference | 2 |
| `∅`, `|A|`, `P(A)` | empty set, cardinality, power set | 2 |
| `Aᶜ`, `U` | complement, universe | 2 |
| `∧`, `∨`, `¬` | and, or, not | 3 |
| `→`, `↔` | implies, if and only if | 3 |
| `∀`, `∃` | for all, there exists | 3 |
| `≡ (mod m)` | congruent modulo m | 8 |
| `gcd`, `lcm`, `φ(n)` | greatest common divisor, least common multiple, Euler's totient | 8 |
| `Θ`, `O`, `Ω`, `o` | same order, upper bound, lower bound, strictly smaller | 12 |
| `⌈x⌉`, `⌊x⌋` | ceiling, floor | 6 |
| `C(n,k)`, `P(n,k)` | combinations, permutations | 7 |
| `∎` | end of proof | 4 |

## Set identities

```
A ∪ B = B ∪ A                       A ∩ B = B ∩ A
A ∪ (B ∪ C) = (A ∪ B) ∪ C           A ∩ (B ∩ C) = (A ∩ B) ∩ C
A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)     A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)
A ∪ ∅ = A                           A ∩ U = A
(A ∪ B)ᶜ = Aᶜ ∩ Bᶜ                  (A ∩ B)ᶜ = Aᶜ ∪ Bᶜ
A - B = A ∩ Bᶜ                      A △ B = (A - B) ∪ (B - A)
|A ∪ B| = |A| + |B| - |A ∩ B|
|P(A)| = 2^|A|
```

## Logic equivalences

```
p → q  ≡  ¬p ∨ q  ≡  ¬q → ¬p
p ↔ q  ≡  (p → q) ∧ (q → p)
¬(p ∧ q) ≡ ¬p ∨ ¬q
¬(p ∨ q) ≡ ¬p ∧ ¬q
¬(∀x P(x)) ≡ ∃x ¬P(x)
¬(∃x P(x)) ≡ ∀x ¬P(x)
p → q  ≡  ¬(p ∧ ¬q)          (used for "the only violation is")
```

## Counting

```
n!                                  arrangements of n distinct items
P(n,k) = n!/(n-k)!                  ordered selections
C(n,k) = n!/(k!(n-k)!)              unordered selections
C(n,k) = C(n,n-k)                   symmetry
n!/(n1! n2! …)                      arrangements with repeats
C(n+k-1, k-1)                       n identical items into k boxes
C(n-1, k-1)                         … with at least one per box
|A ∪ B ∪ C| = Σ|A| - Σ|AB| + |ABC|  inclusion–exclusion
D(n) ≈ n!/e                         derangements
```

## Modular arithmetic

```
(a + b) mod m = ((a mod m) + (b mod m)) mod m
(a * b) mod m = ((a mod m) * (b mod m)) mod m
a / b mod m exists  iff  gcd(b, m) = 1
a^(p-1) ≡ 1 (mod p)                 Fermat, p prime, p ∤ a
a^φ(n) ≡ 1 (mod n)                  Euler, gcd(a,n) = 1
RSA: n = pq, ed ≡ 1 (mod φ(n)), c = m^e, m = c^d
birthday: 50% collision near 1.177·sqrt(m)
```

## Recurrences

```
T(n) = aT(n/b) + f(n), compare f(n) with n^(log_b a)
  smaller → Θ(n^(log_b a))
  equal   → Θ(n^(log_b a) · log n)
  larger  → Θ(f(n))
```

| Recurrence | Solution | Example |
|---|---|---|
| `T(n) = T(n/2) + 1` | `Θ(log n)` | binary search |
| `T(n) = 2T(n/2) + n` | `Θ(n log n)` | merge sort |
| `T(n) = 2T(n/2) + 1` | `Θ(n)` | tree traversal |
| `T(n) = 2T(n/2) + n²` | `Θ(n²)` | quadratic combine |
| `T(n) = 4T(n/2) + n` | `Θ(n²)` | four-way split |
| `T(n) = T(n-1) + n` | `Θ(n²)` | selection sort |
| `T(n) = T(n-1) + 1` | `Θ(n)` | linear recursion |
| `T(n) = 2T(n-1) + 1` | `Θ(2ⁿ)` | subsets |
| `T(n) = T(n-1) + T(n-2)` | `Θ(φⁿ)` | naive Fibonacci |

## Growth hierarchy

```
1 ≺ log n ≺ log² n ≺ √n ≺ n ≺ n log n ≺ n² ≺ n³ ≺ 2ⁿ ≺ n! ≺ nⁿ
```

At one billion operations per second, roughly: `n = 10⁶` is fine for `n log n`, marginal at `n²`, impossible at `2ⁿ` beyond n ≈ 30.

## Proof templates

**Direct.** To show `p → q`: assume p; derive q; state which definition you used at each step.

> If a and b are even, a = 2i, b = 2j, so a + b = 2(i+j), even. ∎

**Contrapositive.** To show `p → q`: assume ¬q; derive ¬p.

> If n² is even then n is even: suppose n odd, n = 2k+1, so n² = 2(2k²+2k)+1, odd. ∎

**Contradiction.** To show q: assume ¬q; derive a falsehood (often a violated precondition).

> √2 irrational: assume √2 = a/b lowest terms → a, b both even → contradiction. ∎

**Induction.** Base case; assume `P(k)` (or all up to k); derive `P(k+1)`; state where the base starts and why.

> Sum 1..n = n(n+1)/2: base n=1; step adds k+1 to k(k+1)/2 = (k+1)(k+2)/2. ∎

**Loop invariant.** State the invariant; show it holds before; show the body preserves it; combine with the exit condition.

> `acc = sum(xs[:i])` and `i ≤ len(xs)`; true at i=0; body adds xs[i] and increments; exit at i=n gives the answer. ∎

## Complexity classes

| Class | Definition | Examples |
|---|---|---|
| P | solvable in polynomial time | sorting, shortest path, matching, 2-SAT |
| NP | yes-answers verifiable in polynomial time | SAT, TSP, colouring, subset sum |
| NP-complete | hardest in NP; all NP reduces to it | SAT, 3-colouring, clique, bin packing |
| co-NP | no-answers verifiable | tautology, unsatisfiability |
| undecidable | no algorithm exists | halting, program equivalence |

## The four questions on any complexity claim

1. Which operation — build, query, update, memory?
2. Which case — worst, expected, amortised, and under what distribution?
3. What is n — rows, distinct keys, bytes, tenants?
4. What is the constant, and at what n does it dominate?

:::resources
WATCH | Notation, identities, and proof templates — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+notation+identities+proof+templates | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
