# Recurrences: predicting what recursion costs

> A recursive function's cost is a recurrence: `T(n) = 2T(n/2) + n`. Solve it once on paper, and you never have to time it again.

A loop's cost is a sum you can usually read off. A recursive function's cost refers to itself, and the recurrence is the equation that describes it. This chapter gives you two ways to solve one — the recursion tree, which is intuition, and substitution, which is proof — plus the master theorem, which is the lookup table you will use ninety percent of the time.

## Writing the recurrence

Take merge sort:

```python
def merge_sort(xs):
    if len(xs) <= 1:
        return xs
    mid = len(xs) // 2
    left = merge_sort(xs[:mid])
    right = merge_sort(xs[mid:])
    return merge(left, right)         # merge is O(n)
```

Two recursive calls on halves, plus a linear merge:

```
T(n) = 2T(n/2) + Θ(n),   T(1) = Θ(1)
```

Binary search is `T(n) = T(n/2) + Θ(1)`. Naive Fibonacci is `T(n) = T(n−1) + T(n−2) + Θ(1)`. A loop that halves its input is `T(n) = T(n/2) + Θ(1)`; a loop that makes two recursive calls on n−1 is `T(n) = 2T(n−1) + Θ(1)`.

The rule for reading a recurrence off code: **one term per recursive call**, costs of the non-recursive work outside the calls, and a base case. If you cannot write it, you do not yet know what the function does with its input.

## The recursion tree

Draw the calls as a tree, and sum the work at each level.

For merge sort: level 0 has one call costing n; level 1 has two calls costing n/2 each, total n; level 2 has four calls costing n/4 each, total n. Every level costs n, and there are `log₂ n` levels (plus the leaves), so the total is `n log n`.

For `T(n) = 2T(n/2) + n²`: level 0 costs n², level 1 costs `2·(n/2)² = n²/2`, level 2 costs `4·(n/4)² = n²/4`, a geometric series summing to `2n²` — so `Θ(n²)`. The root dominates.

For `T(n) = T(n/2) + 1`: one node per level, `log n` levels, `Θ(log n)`.

The tree tells you the shape, and the three shapes are: all levels equal (log factor), root dominates (the root's term), leaves dominate (the last term, rarely).

## The master theorem, in the form you will use

For `T(n) = a·T(n/b) + f(n)` with `a ≥ 1`, `b > 1`, compare `f(n)` with `n^{log_b a}`:

| Case | Condition | Result | Example |
|---|---|---|---|
| 1 | `f(n)` is smaller by a polynomial factor | `Θ(n^{log_b a})` | `T(n)=2T(n/2)+1` → `Θ(n)` |
| 2 | same order | `Θ(n^{log_b a} · log n)` | merge sort: `a=2,b=2`, `n^{1}` vs `n` → `n log n` |
| 3 | `f(n)` is larger by a polynomial factor | `Θ(f(n))` | `T(n)=2T(n/2)+n²` → `Θ(n²)` |

The quantity `log_b a` is the **leaf count exponent**: how many leaves the recursion produces. Compare it to the exponent of the work done at each node. Whichever dominates wins; a tie adds a log.

Worked examples:

- `T(n) = 4T(n/2) + n`: `log₂4 = 2`, `f = n` is smaller → `Θ(n²)`. (Four-way recursion on halves.)
- `T(n) = 4T(n/2) + n²`: tie → `Θ(n² log n)`.
- `T(n) = 8T(n/2) + n²`: `log = 3`, `f` smaller → `Θ(n³)`.
- `T(n) = 2T(n/2) + n²`: case 3 → `Θ(n²)`.
- `T(n) = T(n/2) + n`: `log = 0`, `f = n` larger → `Θ(n)` — even though the recursion halves, the first call's work dominates.

:::box "When the master theorem does not apply"
Uneven splits (`T(n) = T(n/3) + T(2n/3) + n`), subtract-and-conquer (`T(n) = T(n−1) + n`), and `f` that is not polynomially comparable (like `n log n` vs `n`) need substitution or the tree. The uneven-split case is common in real quicksort analysis, where the answer is `O(n log n)` for any constant-proportion split.
:::

## Substitution: the proof

The tree is intuition; substitution is the argument you can put in a document. To prove `T(n) ≤ c·n log n`:

1. **Guess** the form from the tree.
2. **Assume** it for smaller inputs: `T(n/2) ≤ c·(n/2)·log(n/2)`.
3. **Substitute:**
   `T(n) ≤ 2·c·(n/2)·log(n/2) + n = c·n·(log n − 1) + n = c·n log n − c n + n ≤ c·n log n` when `c ≥ 1`.
4. **Base case:** choose `n₀` and `c` so the bound holds for small n.

The step that usually trips people is the last inequality; make the constant explicit and check it. If the algebra needs `c < 1` and also `c > 1`, the guess is wrong or the bound is loose, and that is information rather than failure.

## Amortised analysis, the third kind

A dynamic array's append is occasionally O(n) (when it doubles) and usually O(1). The recurrence-free way to state the total is the **accounting** or **potential** argument: charge each append 3 units — 1 for the write, 2 saved for the future copy — and show the savings always cover the next resize. For doubling, the total cost of n appends is `≤ 3n`, so the amortised cost is O(1).

The potential function is the formal version: `Φ = 2·size − capacity` (or similar) must never go negative and must pay for each expensive operation. For the exam you need the accounting version; for a design review, "total work is linear because each element is copied at most log n times, and the geometric series sums to 2n copies" is enough.

## Sizing the machine

A recurrence tells you what happens when the input grows, which is the question that matters:

- `n log n` on 10⁶ rows: about 20 million steps, under a second in Python, milliseconds in SQL.
- `n²` on 10⁶ rows: 10¹² steps, hours to days. No index will save it.
- `2^n`: n = 40 is already 10¹² paths. This is the recurrence behind subset enumeration, and it is why "try all combinations" needs a count before it needs code.

:::practice "Solve before you measure"
1. Write the recurrence for a function that splits a list into thirds, recurses on all three, and merges in linear time. Solve it with the master theorem.
2. `T(n) = 4T(n/2) + n²` — solve it, then confirm with a counting experiment for n = 100, 1,000, 10,000 by fitting the ratio.
3. Prove by substitution that `T(n) = 2T(n/2) + n` is `O(n log n)`, writing the constants explicitly.
4. A function does `T(n) = T(n−1) + n` work. What is the closed form, and why does the master theorem not apply?
5. Give the accounting argument for a dynamic array that grows by 50% instead of doubling. What is the amortised cost, and what changes?
:::

The habit: write the recurrence in the docstring of every recursive function. It is one line, it forces you to notice an accidental second recursive call, and it is the difference between "it seems fast" and "it is `O(n log n)` and here is why".

:::resources
WATCH | Recurrences: predicting what recursion costs — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+recurrences+predicting+recursion+costs | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
