# Asymptotics, properly: limits, lower bounds, averages

> "O(n)" is not a speed. It is a claim about how the speed changes, and until you say which case you mean it is not even a claim you can test.

FDE-130 used big-O informally, which is right for engineering. This chapter makes it precise, because the imprecision is where arguments go wrong: "it's O(n)" said about an algorithm whose worst case is quadratic, "it's faster" said about a constant factor, and "average case" said about an input distribution nobody has measured.

## The definitions

- `f(n) = O(g(n))` if there exist constants `c > 0` and `n₀` such that `f(n) ≤ c·g(n)` for all `n ≥ n₀`. An **upper** bound, eventually, up to a constant.
- `f(n) = Ω(g(n))` if `f(n) ≥ c·g(n)` eventually. A **lower** bound.
- `f(n) = Θ(g(n))` if both: same order, up to constants and small n.
- `f(n) = o(g(n))` if `f/g → 0`: strictly smaller order.

Note what each definition does **not** say. `O(g)` does not mean "about g"; `3n + 100` is O(n²) and O(n³) and O(2ⁿ). Big-O is a bound, and a loose one is still true. When you want the tight claim, write Θ, and when someone writes O for a tight bound, it is usually harmless shorthand — except in the two places below.

## The limit test

For positive functions, if `lim_{n→∞} f(n)/g(n)` is:

| Limit | Conclusion |
|---|---|
| 0 | `f = o(g)`, so `f = O(g)` but not `Ω(g)` |
| finite, non-zero | `f = Θ(g)` |
| ∞ | `f = Ω(g)`, and `g = O(f)` |

L'Hôpital's rule handles the awkward ones: `lim (log n)/n = 0`, `lim n²/2ⁿ = 0`, `lim n^0.1 / log n = ∞`. From these: `log n ≺ n^0.1 ≺ n ≺ n log n ≺ n² ≺ 2ⁿ ≺ n!`.

That chain is the entire hierarchy you need to compare anything you will write.

## The three cases, and who cares

- **Worst case:** the maximum over inputs of size n. The only one you can promise a customer, and the one an adversary (or a bad day) will find.
- **Best case:** the minimum. Almost never interesting, except as a bug (insertion sort on sorted input is O(n); that is not a defence).
- **Average case:** the expected cost over a stated distribution. Meaningful only when the distribution is stated and true.

"Average case O(1)" for a hash table is a theorem conditional on a good hash and a bounded load factor. Feed it adversarial keys and the average becomes the worst case, which is a real attack (hash flooding). A senior engineer writes "O(1) expected, O(n) worst" and then says which one applies.

Quicksort is the canonical case study: `Θ(n log n)` expected, `Θ(n²)` worst (sorted input, naive pivot), and the fix is randomisation — which does not change the worst case in theory but makes an adversary unable to trigger it without knowing the seed.

## Lower bounds, and the decision tree

An upper bound is an algorithm. A **lower bound** is a proof that no algorithm can do better. The comparison-sort bound is the example everyone should see once.

Any comparison sort is a binary decision tree: each comparison has two outcomes, and a leaf must correspond to one of the `n!` possible orderings. A binary tree with `n!` leaves has height at least `log₂(n!)`. By Stirling, `log₂(n!) = Θ(n log n)`. So **no comparison sort is better than Ω(n log n) in the worst case** — and merge sort achieves it, so the bound is tight.

Two important consequences:

1. The bound is about **comparisons**, not about sorting. Counting sort achieves O(n) by not comparing — it uses keys as indices. Radix sort the same. When someone claims a comparison sort with O(n), ask what it assumes about keys.
2. A lower bound tells you when to stop looking. If your O(n log n) sort is "too slow", the answer is a different *model* (counting, bucketing, or not sorting), not a cleverer comparison.

## Constants, and when asymptotics lie

Asymptotics ignores constants, and constants are what you feel at n = 100:

- `0.001·n²` beats `1000·n` for n < 1,000,000. A "worse" algorithm is often faster on small inputs, which is why library sorts switch to insertion sort below ~32 elements.
- Memory hierarchy means an O(n) pass over contiguous data can beat an O(log n) search in a tree, because the constant is a cache miss.
- An O(n log n) in C versus O(n log n) in Python differ by 50×; the asymptotics are silent on that.

The correct engineering sentence: "Θ(n log n) with a constant around 20 µs per element on this hardware, so 10⁶ rows is about 20 seconds". Both halves matter.

## Reading a complexity claim

When someone writes O(f) in a design doc, ask:

1. **Which operation?** Build, query, update, or memory? "O(1) lookup" says nothing about insert.
2. **Which case?** Worst or expected, and under what distribution?
3. **What is n?** The number of rows, the number of distinct keys, or the number of bytes? These differ by orders of magnitude.
4. **What is the constant, and at what n does it matter?** A 1 ms constant is fine for a nightly job and fatal per request.

:::box "Four claims that are usually false"
- "HashMap lookup is O(1)" — expected O(1), worst O(n), and O(1) amortised for insert.
- "Binary search is O(log n)" — only on sorted data, and only comparisons; the memory access pattern is not.
- "This sort is O(n log n)" — for comparisons, yes; the bound is tight, so do not look for better without changing the model.
- "The database is slow" — usually an absent index, which changes the complexity of the query plan, not the speed of the machine.
:::

:::practice "Make each claim precise"
1. Prove from the definition that `3n² + 5n + 7 = Θ(n²)`, giving explicit c and n₀ for both bounds.
2. Use the limit test to order `n^1.5`, `n log² n`, `2^n`, `n!`, `log(n!)`. Which two are Θ of each other?
3. Derive the comparison-sort lower bound for n = 10 concretely: how many orderings, how many comparisons must a decision tree have, and what does merge sort actually use?
4. A colleague says an endpoint is "O(1) because it's cached". List three n's that could matter (keys, cache size, tenants) and what the real complexity is when the cache misses.
5. Find an example where `0.01n² + n` is faster than `1000n log n` for a realistic n, and state the crossover.
:::

Precision here is not pedantry. It is the difference between a performance plan and a guess, and it is the first thing a technical interviewer will test when you say the word "complexity".

:::resources
WATCH | Asymptotics, properly: limits, lower bounds, averages — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+asymptotics+limits+lower+bounds+averages | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
