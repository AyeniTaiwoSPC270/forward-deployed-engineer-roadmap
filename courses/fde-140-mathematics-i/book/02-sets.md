# Sets: the language of specifications

> A set is a collection where the only questions are "is it in?" and "which ones?". That is exactly the shape of most access rules, most filters and most reports.

Before there were types, there were sets. A set is defined by its members, not by order or repetition: `{1, 2, 3}` and `{3, 1, 2, 2}` are the same set, and Python's `set` enforces that for you. The notation is worth learning because it is compact enough to put in a design document and precise enough that two engineers cannot disagree about it, which is more than can be said for a paragraph.

## Membership, subsets, and the empty set

Write `x ∈ A` for membership, `x ∉ A` for its negation. A set is a **subset** of another when every member of the first is a member of the second: `A ⊆ B`. If also `B` has something `A` does not, `A ⊂ B` (proper subset). Two sets are equal when each is a subset of the other — that is the standard way to prove set equality, and it is the reason set proofs are usually two short arguments rather than one long one.

The **empty set** `∅` is a subset of everything, including itself. This is not a technicality: a filter that returns no rows is still a valid filter, and code that special-cases empty results is usually code that has not understood this.

`|A|` is the size, or cardinality. `P(A)`, the **power set**, is the set of all subsets, and `|P(A)| = 2^|A|`. That exponential is why "test all combinations of feature flags" stops being feasible at about twenty flags: `2^20` is a million, `2^40` is a trillion.

## The four operations, and one more

| Operation | Notation | In Python | Meaning |
|---|---|---|---|
| union | `A ∪ B` | `A | B` | everything in either |
| intersection | `A ∩ B` | `A & B` | everything in both |
| difference | `A \ B` | `A - B` | in A, not in B |
| symmetric difference | `A △ B` | `A ^ B` | in exactly one |
| complement | `Ā` | `universe - A` | in the universe, not in A |

The four set operations on a `set` of n elements are O(n) in Python, and each returns a new set. In a loop over a large collection, that allocation is the cost — `A & B` inside a loop over 10,000 users rebuilds the same intersection 10,000 times.

Complement only makes sense relative to a **universe** `U`, and forgetting to state the universe is one of the classic specification bugs. "All users not in the beta" means all users in *this tenant* not in the beta, or all users in the *system*? The formula needs the universe written down, exactly as the SQL query needs its `FROM`.

## The identities worth knowing

These are the algebra of sets, and each one is a bug you can avoid by recognising it:

- **De Morgan:** `(A ∪ B)ᶜ = Aᶜ ∩ Bᶜ` and `(A ∩ B)ᶜ = Aᶜ ∪ Bᶜ`. "Not (urgent or large)" is "not urgent and not large". This is the identity behind the permissions bug in chapter 1: negating a rule flips the operator.
- **Distribution:** `A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)`, and the dual with `∪` and `∩` swapped.
- **Absorption:** `A ∪ (A ∩ B) = A`, and `A ∩ (A ∪ B) = A`.
- **Complement:** `A ∪ Aᶜ = U`, `A ∩ Aᶜ = ∅`.

Each holds for all sets, which means each can be checked by a program that enumerates a small universe — and that is exactly what lab 1 asks you to build. When you write the checker, use a universe of four elements: that is 16 possible sets, enough to falsify most wrong identities and small enough to run in milliseconds.

```python
from itertools import combinations

def all_subsets(universe):
    items = sorted(universe)
    for r in range(len(items) + 1):
        for combo in combinations(items, r):
            yield set(combo)

def check_identity(universe, lhs, rhs):
    """Return the first counterexample, or None if the identity holds."""
    for a in all_subsets(universe):
        for b in all_subsets(universe):
            if lhs(a, b) != rhs(a, b):
                return a, b
    return None

U = {1, 2, 3}
bad = check_identity(U,
    lambda a, b: (a | b) - b,
    lambda a, b: a & (U - b))
print(bad)   # None: identity holds
```

That pattern — enumerate a small universe, compare both sides, report a counterexample — is how lab 1 checks De Morgan's laws, and how property-based tests work in general.

## Sets as specifications

The reason to care: a set expression can be the specification, and then the code is a transcription rather than an interpretation.

```
Approvers(invoice) =
    Managers
  ∩ (InvoicesUnder(10_000) ∪ UrgentInvoices)
  ∩ ActiveEmployees
  - ConflictsOfInterest(invoice)
```

Every operation here is honest set algebra. Now a test can be written against the formula, and the dispute about "or" is resolved on paper rather than in production. The Python is not the specification:

```python
def approvers(invoice, managers, active, conflicts):
    eligible = managers & active
    if invoice.amount < 10_000 or invoice.urgent:
        return eligible - conflicts
    return set()
```

The formula is what you show the customer. The code is what you test against it.

:::box green "The three questions for any set-based rule"
1. What is the **universe**? State it in the same sentence as the rule.
2. Which operations are **intersections** (all conditions must hold) and which are **unions** (any may hold)? Write the parentheses before writing the code.
3. What happens with the **empty set** — no matching users, no conflicts? If the answer is an error, say so; do not let `set()` mean "unrestricted".
:::

:::practice "Sets in Python, and one in a specification"
1. Write the `check_identity` function above and use it to test De Morgan, distribution and absorption over a three-element universe. Then break one identity deliberately and check that the function returns a counterexample.
2. Implement `approvers` and test it against the formula with a 200-case random generator. Which cases does a hand-written list of five tests miss?
3. Take a filter in code you have written (`WHERE status IN (...) AND NOT deleted`) and rewrite it as a set formula with a named universe. Find one place where the two disagree.
4. `|P(A)| = 2^|A|`: how many feature-flag combinations would you need to test for 12 flags, and what does the number become if two flags are mutually exclusive?
:::

The habit to build: when a rule has an "and", an "or" or a "not", write it as a set formula *before* writing it as code, and put the universe at the top. It takes ninety seconds and prevents the most expensive class of bug in access control.

:::resources
WATCH | Sets: the language of specifications — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+sets+language+specifications | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
