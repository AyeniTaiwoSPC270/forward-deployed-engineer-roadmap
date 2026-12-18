# Control flow, and the shape of a program

> A program is a sequence of decisions and repetitions. Python gives you two ways to repeat and one way to decide, and that is nearly enough.

By the end of this chapter you can write any program that processes a list of things: filter, transform, count, summarise, stop early. That covers more of professional work than any other single skill, and it is the foundation the rest of the book assumes.

## `if`, and the shape of a guard

```python
if status >= 500:
    log.error("server error: %s", status)
elif status >= 400:
    log.warning("client error: %s", status)
else:
    log.info("ok: %s", status)
```

Three rules that keep conditionals readable:

1. **Handle the unusual case first and return.** Guard clauses beat nesting.

```python
def charge(amount, card):
    if amount <= 0:
        raise ValueError("amount must be positive")
    if card is None:
        raise ValueError("no card")
    return gateway.charge(amount, card)
```

2. **Name the condition if it is not obvious.** `if user.is_active and not user.is_locked and order.total > 0:` is a sentence; `if can_place_order(user, order):` is a sentence you can test.
3. **Do not nest more than two deep.** Three levels means the function is doing three things; split it.

Python has no `switch` statement (until 3.10's `match`, covered below) and does not need one for simple cases: a dictionary of handlers is clearer than a ladder of `elif`.

```python
HANDLERS = {
    "csv": load_csv,
    "json": load_json,
}
loader = HANDLERS.get(extension)
if loader is None:
    raise ValueError(f"unsupported format: {extension}")
rows = loader(path)
```

## `for`, and what it actually iterates

`for` iterates over anything iterable: lists, strings, dictionaries, files, ranges, generators.

```python
for item in items:
    process(item)

for index, item in enumerate(items, start=1):
    print(index, item)

for name, value in config.items():
    print(f"{name}={value}")

for line in open("app.log"):        # one line at a time, memory-flat
    if "ERROR" in line:
        print(line.rstrip())
```

Prefer `enumerate` to `range(len(...))`. Prefer iterating the object to indexing it. The file example matters: reading a 5 GB log with `.readlines()` loads it into memory, while iterating streams it. On a 4 GB laptop that is the difference between working and being killed.

`zip` walks two sequences together and stops at the shorter:

```python
for name, score in zip(names, scores):
    print(name, score)
```

If the lengths differ, you will silently lose data. `zip(..., strict=True)` (3.10+) raises instead — use it whenever the lengths are supposed to match.

## `while`, and the three ways to get it wrong

```python
attempts = 0
while attempts < 3:
    if try_login():
        break
    attempts += 1
else:
    raise RuntimeError("login failed three times")
```

`while` is for "until a condition changes", not for "over a collection". The mistakes:

- **Forgetting to change the condition** — an infinite loop. If the loop body has no `break` and does not modify anything the condition reads, stop and check.
- **`while True:` without a break on every path** — acceptable for servers, dangerous for scripts.
- **`while` where `for` would do** — harder to read and easier to get wrong.

The `else` on a loop runs when the loop finishes without `break`. It is worth knowing, because it removes a flag variable:

```python
for user in users:
    if user.email == target:
        found = user
        break
else:
    raise LookupError(target)
```

## `break`, `continue`, and the cost of cleverness

`continue` skips to the next iteration; `break` leaves the loop. Both are fine in small loops and both make large loops hard to follow. A loop longer than about fifteen lines with three `continue`s is a function that should be split.

One specific anti-pattern to recognise, because you will see it in code you inherit:

```python
found = False
for row in rows:
    if row.id == target:
        found = True
        result = row
        break
if found:
    use(result)
```

The `found` flag exists only to work around not having the loop `else`. Either use `else`, or write a function `find_row(rows, target)` that returns `row | None`.

## `match`, sparingly

Python 3.10 added structural pattern matching:

```python
match command.split():
    case ["load", path]:
        load(path)
    case ["save", path]:
        save(path)
    case ["quit"]:
        raise SystemExit
    case _:
        print("unknown command")
```

It is excellent for parsing small command languages and for destructuring data with several shapes. It is not a replacement for polymorphism, and a 40-line `match` on a type code is usually a sign that the data should have been classes. Use it where the shape of the data is the thing you are branching on.

## Building a program out of these

A useful program has the same skeleton every time:

```python
def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: report.py <csv>", file=sys.stderr)
        return 64
    rows = load(argv[1])
    summary = summarise(rows)
    print_summary(summary)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
```

Read, compute, report, and an exit code. The pieces are functions because each has a name and can be tested. The exit code is there because this program will eventually run in a pipeline, where silence is ambiguous and `0` means success.

That `if __name__ == "__main__":` line means: run `main` only when the file is executed, not when it is imported. Without it, importing your module for its functions would also run the program. It is the cheapest testability decision in Python.

## Loops and data: the pattern that pays

Most data work is one of four operations, and Python has a built-in for each:

| Operation | Tool |
|---|---|
| transform each item | list comprehension or `map` |
| keep some items | comprehension with `if`, or `filter` |
| reduce to one value | `sum`, `min`, `max`, `any`, `all`, or a loop |
| group by a key | `dict` or `itertools.groupby` after sorting |

```python
errors = [line for line in lines if "ERROR" in line]
counts = {}
for line in errors:
    service = line.split()[2]
    counts[service] = counts.get(service, 0) + 1
top = max(counts.items(), key=lambda kv: kv[1])
```

That is a log summary in seven lines, and it is the shape of the first lab. The one subtlety is `counts.get(service, 0) + 1`: it handles the first occurrence without a separate `if service in counts` branch. `collections.Counter` does the same in one line, and you should use it once you know what it is doing — which is why the lab asks you to write it by hand first.

Comprehensions are for expressing a transformation, not for cramming logic:

```python
# yes
names = [user.name for user in users if user.active]

# no
result = [f(x) if x else g(x) for x in items if h(x) and not k(x)]
```

If it does not fit on one line comfortably, use a loop. Readability is not a style preference; it is the cost of the next change.

:::practice "Rewrite the loop"
Given `rows`, a list of dictionaries with `service`, `status` and `ms`, write four versions:

1. every row with `status >= 500`;
2. the mean `ms` of those rows, or `None` if there are none;
3. the count per service, using a plain dict;
4. the same count with `collections.Counter`.

Then write the version that streams a 2 GB log file and produces the same counts without loading it. Post the streaming version; the other three are warm-up.
:::

## What good looks like

Good control flow reads top to bottom, handles the exceptional case first, and has no flag variables. Loops iterate over data rather than indexes, use `enumerate` and `zip` where they belong, and are short enough to see whole.

The professional difference is not knowing `match` or the loop `else`. It is choosing the boring construct the next reader will understand, and knowing which of these patterns streams and which loads everything into memory.

:::resources
WATCH | Control flow, and the shape of a program — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+control+flow+shape+program | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
