# Choosing: a table and four real tickets

> Knowing ten algorithms is worth less than being able to answer one question in thirty seconds: what does this input size cost with this structure?

This chapter has no new algorithm. It is the table you will come back to, and four tickets written the way a ticket reaches an FDE — vague, urgent, and with a customer already annoyed.

## The table

| n | O(1) | O(log n) | O(n) | O(n log n) | O(n²) | O(2ⁿ) |
|---|---|---|---|---|---|---|
| 10 | instant | instant | instant | instant | instant | 1,024 |
| 100 | instant | instant | instant | instant | 10⁴ | 10³⁰ — no |
| 1,000 | instant | instant | instant | 10⁴ | 10⁶ — 0.05 s | no |
| 10,000 | instant | instant | 10⁴ | 1.3×10⁵ | 10⁸ — 5 s | no |
| 100,000 | instant | instant | 10⁵ | 1.7×10⁶ | 10¹⁰ — 8 min | no |
| 1,000,000 | instant | 20 | 10⁶ — 0.05 s | 2×10⁷ — 1 s | no | no |

Rules of thumb on a laptop in Python: roughly 10⁷ simple operations per second. So O(n²) is fine below ~2,000 and unacceptable above ~50,000; O(n log n) is fine to ~10⁷; O(n) to ~10⁸ if the body is cheap.

The table is the whole answer to most performance arguments. The skill is measuring `n` — the real `n`, from the customer's data, not the sample.

## Ticket 1: the report that takes nine minutes

> **Customer:** "The monthly reconciliation script used to take 40 seconds. Since we added the new payment provider it takes nine minutes. It's Python. Can you look?"

The shape of the investigation, in order:

1. **Time it before touching it.** `python -m cProfile -s cumtime reconcile.py | head -30`. Guessing is how you spend a day.
2. **Find the hot line.** cProfile says 99% of time is in a nested loop matching payments to invoices.
3. **Count n.** 180,000 payments, 40,000 invoices. 180,000 × 40,000 = 7.2×10⁹ comparisons. That is not a slow machine; that is a quadratic.
4. **Replace the algorithm.** Build a dict from invoice id to invoice once, then loop payments once: O(n + m) instead of O(n·m). Runtime goes to under a second.
5. **Prove it.** Keep a test that the old and new functions return identical output on a fixture, then a benchmark that fails if runtime exceeds 5 seconds.

The mistake to avoid is micro-optimising line 3 of the inner loop — caching an attribute, moving a `len()` out — which buys 20% on a problem that needs 500×.

```python
# before: O(n*m)
for payment in payments:
    for invoice in invoices:
        if invoice["id"] == payment["invoice_id"]:
            ...

# after: O(n + m)
by_id = {inv["id"]: inv for inv in invoices}
for payment in payments:
    invoice = by_id.get(payment["invoice_id"])
```

## Ticket 2: the duplicate detector that eats memory

> **Customer:** "We dedupe 40 million customer records nightly. The job gets OOM-killed on the big tenant. We store the seen records in a list and check `if record in seen`."

Two problems, and both are the same mistake at different scales: `if record in seen` on a list is O(n) per check, so the job is O(n²) — at 40 million that is 10¹⁵ comparisons — and the list holds every full record, so memory is 40 million × maybe 400 bytes.

The fix has two parts:

```python
seen = set()                      # hashes only: ~60 bytes each, not 400
for record in stream:
    key = hashlib.blake2b(record.encode(), digest_size=16).digest()
    if key in seen:
        continue
    seen.add(key)
```

That is 40 million × ~90 bytes ≈ 3.6 GB — still too much for the container. So the second part: a **Bloom filter**, 10 bits per element, 400 million bits = 50 MB, with a 1% false-positive rate and no false negatives. False positives only mean a duplicate is silently dropped, which for this job is acceptable and must be written in the ticket.

The general lesson: the structure's *space* is part of its cost, and the answer to "too much memory" is often a different structure, not a bigger machine.

## Ticket 3: the slow autocomplete

> **Customer:** "The product search box suggests as you type, but each keystroke takes 400 ms on the catalogue."

The catalogue is 800,000 product names. The current code, per keystroke:

```python
matches = [p for p in products if p.lower().startswith(prefix)]   # 800,000 startswith per key
```

At 800,000 per key and a user typing 5 keys, that is 4 million string comparisons per query, times 200 queries per second.

Options, with costs:

| Approach | Per-keystroke cost | Notes |
|---|---|---|
| linear scan (current) | O(n·len) | 400 ms |
| sorted list + `bisect` | O(log n + matches) | 5–20 ms, no extra structure |
| trie | O(len + matches) | 1–5 ms, ~200 MB in Python |
| prefix index (prefix → top 10 ids) | O(1) | 2 MB, precomputed, loses rare matches |

For 800,000 static names, the sorted list with `bisect` is usually the right first move: no new data structure, cache-friendly, and it answers "all names ≥ prefix and < prefix+'\uffff'". Build the trie only if measurements say the 10 ms matters; build the precomputed prefix index if the suggestion list is a fixed top-10 per prefix, which is what most real autocompletes are.

The professional detail is the fourth row: most production autocomplete does not search the corpus on every key. It precomputes a prefix table offline, which is O(1) at query time and trades completeness for latency. Naming that trade-off in the ticket is the FDE's job.

## Ticket 4: the dependency order that loops forever

> **Customer:** "Our deploy tool hangs when we add the new billing service. It works if we remove it."

The tool walks the service dependency graph to compute a deploy order and has no cycle check. Adding `billing → ledger` where `ledger → billing` already existed creates a cycle, and the DFS recurses forever (or hits Python's recursion limit and dies with a stack trace nobody reads).

```python
def deploy_order(deps):
    order, visiting, done = [], set(), set()

    def visit(node):
        if node in done:
            return
        if node in visiting:
            raise CycleError(f"cycle through {node}")
        visiting.add(node)
        for dep in deps.get(node, ()):
            visit(dep)
        visiting.remove(node)
        done.add(node)
        order.append(node)

    for node in deps:
        visit(node)
    return list(reversed(order))
```

And because the graph comes from 4,000 services on someone else's data, the recursive version is itself a hazard — convert it to an explicit stack before it meets a chain of 3,000.

The lesson: a hang is a data-shaped bug. The fix is a cycle detector that *says the cycle*, so the customer can act on it, plus a depth-proof traversal.

## The four questions

Before writing code for any of these:

1. **What is n, really?** Ask for the row count, not the sample. The order of magnitude decides the algorithm.
2. **What is the acceptable cost?** A report that runs nightly can take 30 seconds. A keystroke cannot take 400 ms. The budget is a requirement, not a preference.
3. **What structure does the operation suggest?** Exact key → dict. Prefix → sorted list or trie. Smallest repeated → heap. Connections → graph traversal. Choices over prefixes → DP.
4. **What does it cost in space?** 40 million records will not fit in a set in a 512 MB container, and no amount of algorithmic elegance fixes that.

:::practice "Four tickets, four answers"
1. Write the `by_id` fix for ticket 1 and a benchmark that proves the speedup on 10,000 × 5,000 random records. Report both times.
2. Implement the hashed-set dedupe from ticket 2 and measure peak memory with `tracemalloc` for 1,000,000 records. Then estimate at 40 million.
3. Implement the `bisect` autocomplete and time it against the linear scan on 100,000 generated product names, for 1,000 random prefixes. Report p50 and p99.
4. Add `CycleError` with the actual cycle path to the deploy-order function and test it on a three-node cycle. What does the message say?
5. Pick one script you have written, count its n and its nested loops, and write the big-O of its worst line. Fix it if the answer is worse than O(n log n).
:::

## What good looks like

Good engineers answer performance tickets with a measurement, an `n`, and a complexity, in that order. They fix the outer loop before the inner line, they count memory as well as time, and they keep a test that fails if the cost regresses.

The habit this course is built on: no claim about speed without a number, and no number without the input size attached to it.

:::resources
WATCH | Choosing: a table and four real tickets — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+choosing+table+four+real+tickets | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
