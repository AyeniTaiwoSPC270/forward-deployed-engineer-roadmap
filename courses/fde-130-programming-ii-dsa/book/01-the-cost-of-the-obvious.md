# The cost of the obvious

> The customer's script was nine lines. It took eleven minutes. Nothing in it was wrong, and that is the point.

You have written Python for a term. You can read a traceback, validate a CSV and ship a tested command-line tool. What you cannot yet do is look at a loop and know whether it will finish before lunch. That is the subject of this book, and it starts with a failure.

## A ticket, in full

The support team exports two files every morning: `yesterday.csv` with about 40,000 rows, and `all-time.csv` with about 200,000. They want a list of email addresses that appear in yesterday but never before. The script they wrote is below, and it is the script most people write first.

```python
import csv

def read_emails(path):
    with open(path, encoding="utf-8") as fh:
        return [row["email"].strip().lower() for row in csv.DictReader(fh)]

yesterday = read_emails("yesterday.csv")
history = read_emails("all-time.csv")

new = []
for email in yesterday:
    if email not in history:
        new.append(email)

print(len(new))
```

Eleven minutes on a laptop. The fix takes one line and four seconds. Between the two versions is the whole content of this book: not a trick, but a way of seeing that the program does about four billion comparisons when it needs to do about two hundred thousand.

## Why it is slow, exactly

`email not in history` is a linear search. To answer "no", the interpreter compares `email` against history[0], history[1], and so on, until it reaches the end. On average that is 100,000 comparisons per query. There are 40,000 queries. That is 4,000,000,000 string comparisons, each one walking two strings character by character until they differ.

The fix:

```python
history = {row["email"].strip().lower() for row in csv.DictReader(...)}
```

A set membership test does not scan. It hashes the string — a fixed amount of work proportional to the length of the email — and looks in one bucket. Forty thousand lookups, each roughly constant time. The program now spends its time reading 240,000 rows of CSV, which is the work it actually has to do.

:::box amber "The shape, not the speed"
The old program and the new one both contain the phrase `email not in history`. The difference is the type of `history`. Performance work in Python is almost never about writing faster loops; it is about choosing the container whose operations have the cost you need.
:::

## Three kinds of slow

Not every slow program is an algorithmic problem, and confusing the three wastes days.

**Machine slow.** The laptop has 4 GB of RAM and the file does not fit, so the OS pages to disk. The same script on a bigger machine is fine. This is a capacity problem. You fix it by streaming or chunking, not by changing the algorithm.

**Constant-factor slow.** The algorithm is right but each step is expensive: parsing the same date 40,000 times with `datetime.strptime`, or building a formatted string that nobody prints. This is a hot-loop problem. `cProfile` finds it, and the fix is usually caching or moving work out of the loop.

**Shape slow.** The number of steps grows much faster than the amount of data, because of a nested loop, a linear search inside a loop, or repeated list concatenation. This is the problem this book is about, and no amount of faster hardware rescues it. Double the input and it does not take twice as long; it takes four times, or forty.

Most real tickets are shape slow with a constant-factor garnish. Learn to name which one you have before you touch the code.

## Measuring, honestly

Wall-clock timing is the ground truth, and it is also the worst first tool, because it varies with the machine, the load, the file cache and whether the laptop is charging. Two measurements of the same function on the same machine can differ by 30 per cent.

You still need it. Do it in a way that tells you something:

```python
import time

def timeit(fn, *args, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        fn(*args)
        best = min(best, time.perf_counter() - start)
    return best
```

Report the **minimum** of several runs, not the mean. The minimum is the run least disturbed by the operating system, the fan and the antivirus scanner; the mean is polluted by every hiccup. And always time **two sizes** — 1,000 and 2,000 rows — because a single number cannot distinguish "slow" from "growing badly". If the second run is four times the first, you have found a quadratic.

:::box green "The one-question test"
Run it at n and at 2n. Twice the time means linear. Four times means quadratic. Eight times means cubic. Barely any change means constant or logarithmic — and that is the answer you want when the input grows.
:::

## The model in your head

We need a way to reason about cost without running anything, because on a customer call you will not have their data. The model is deliberately crude: pretend each basic operation — a comparison, an addition, an index, an assignment — costs one unit, and ignore how fast the machine executes a unit. Then count units as a function of n.

This throws away real effects we care about later: cache locality, string length, the cost of allocating. It keeps the thing that decides whether the program finishes: how the count grows.

```python
def count_pairs(rows):          # n = len(rows)
    total = 0                   # 1
    for a in rows:              # n iterations
        for b in rows:          # n iterations each
            total += 1          # 1 each
    return total                # 1
```

The count is 1 + n² + 1. For n = 1,000 that is about a million units; for n = 10,000, a hundred million. The 1s do not matter. The n² does.

## What this book asks of you

Every chapter follows the same shape:

1. **A concrete failure** — code that looks reasonable and is not.
2. **The mechanism** — what the structure actually does in memory, drawn or tabulated.
3. **The cost** — counted, then measured, then stated in the notation of chapter 2.
4. **An implementation** — because you do not understand a structure until you have broken one.
5. **The standard library answer** — what you should actually ship, and what it costs.

The labs are not exercises in leetcode. Each one is a small tool with a contract, a test suite and a failure mode, in the same style as FDE-120. Lab 1 measures growth. Lab 4 builds a hash map with tombstones. Lab 7 runs Dijkstra over a service dependency graph and reports the slowest path. By the end you will have implemented the things you are about to trust.

:::practice "Find the shape"
Each of these takes a list `rows` of dicts. Say whether it is linear, quadratic or worse, and name the line responsible.

1. `for a in rows: for b in rows: if a["id"] == b["id"]: ...`
2. `seen = []; for r in rows: if r["id"] not in seen: seen.append(r["id"])`
3. `out = ""; for r in rows: out = out + r["name"]`
4. `for r in rows: rows.remove(r)` while iterating forward
5. `pairs = [(a, b) for a in rows for b in rows if a["id"] < b["id"]]`

Then rewrite 1, 2 and 3 so each is linear, and explain what changed about the *types*, not the loops. Item 4 is not about complexity at all — say what is wrong with it.
:::

## What good looks like

Good performance work starts with a measurement and a hypothesis about shape, not with a rewrite. It can say "this is quadratic because of the membership test inside the loop" and point at the line. It knows that the fix is often a different container, not a faster loop, and that the second-best fix is usually to sort once instead of searching many times.

The professional habit is to ask, before writing the loop: **how many times will this run, and what does each run cost?** Two questions, ten seconds, and it would have saved the support team eleven minutes a morning for a year.

:::resources
WATCH | The cost of the obvious — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+cost+obvious | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
