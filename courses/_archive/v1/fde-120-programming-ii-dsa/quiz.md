# FDE-120 · Quizzes & Exam

**Rules:** 20 minutes each, closed book, no AI. Hand-write answers in `work/FDE-120/<ID>/answers.md`. Key in `quiz-key.md`.

---

## `Q1` · Complexity and containers · 10 pts · W15

1. Give the average time complexity of: list append, list `in` (unsorted), dict lookup, dict insertion, `sorted()` on a list of n elements.
2. Why is `x in some_set` faster than `x in some_list`?
3. What is the space complexity of a function that builds a new list of the same length as the input?
4. Two loops: one over `n` items, and inside it one over `n` items, but only when a condition holds less than 1% of the time. What is the honest complexity, and why is it not simply O(n²)?
5. `dict` keys must be hashable. Why can a list not be a key but a tuple can?
6. What is the difference between O(n log n) and O(n²) at n = 1,000, roughly?
7. Why does `sorted()` return a new list while `.sort()` does not?
8. For "find the top 10 largest of 1,000,000 values", name the structure and the complexity of your approach.

---

## `Q2` · Recursion, sorting, searching · 10 pts · W17

1. Write the base case and the recursive case for a function that computes the sum of a list.
2. What happens if you forget the base case? Name the error.
3. Binary search requires two properties of the input. Name both.
4. Why is merge sort O(n log n) in all cases while quicksort can degrade to O(n²)?
5. What does "stable sort" mean, and when does it matter?
6. In binary search, why is `mid = (low + high) // 2` potentially a bug in other languages, and what is the fix?
7. Give one realistic case where a linear scan beats a binary search.
8. What is memoisation, and what two conditions make a problem suitable for it?

---

## `E1` · Exam · 15 pts · W20

60 minutes · closed book.

**Part A — Complexity (5 pts).** For each snippet, give time and space complexity with a one-line reason.

```python
# 1
def f(xs):
    return [x for x in xs if x % 2 == 0]

# 2
def g(xs):
    out = []
    for x in xs:
        out.insert(0, x)
    return out

# 3
def h(xs):
    seen = set()
    for i, x in enumerate(xs):
        for y in xs[i+1:]:
            if x + y == 0:
                return True
    return False
```

**Part B — Choose and justify (5 pts).** A log file has 5 million lines. You must answer: (a) how many lines contain `ERROR`, (b) the 20 most frequent error messages, (c) whether a specific request ID appears. Name the structure or approach for each and why.

**Part C — Implement (5 pts).** On paper: `def two_sum(nums, target) -> tuple[int,int] | None` in O(n) time. Include the empty and duplicate cases in your reasoning.
