# Lists, tuples, and iteration

> A list is an ordered collection you can change; a tuple is an ordered collection you should not. The difference matters more than it looks.

Lists appear in every program: rows from a file, results from an API, arguments to a command. This chapter covers how they actually behave — including the aliasing and mutation traps that produce bugs in year three — and the iteration tools that replace hand-written index loops.

## Creating and changing

```python
empty = []
numbers = [3, 1, 4]
mixed = [1, "two", 3.0]        # allowed; usually a design smell
nested = [[1, 2], [3, 4]]
repeated = [0] * 5             # [0, 0, 0, 0, 0]
```

Adding and removing:

```python
numbers.append(5)         # end
numbers.insert(0, 9)      # front — O(n)
numbers.pop()             # remove and return last
numbers.pop(0)            # remove and return first — O(n)
numbers.remove(3)         # remove first equal value; ValueError if absent
del numbers[1]            # by index
numbers.extend([7, 8])    # append many
numbers.clear()
```

`append` is amortised O(1); `insert(0, x)` and `pop(0)` are O(n) because every later element moves. A list used as a queue with `pop(0)` is quadratic — `collections.deque` is the fix, and FDE-130 explains why.

## Indexing, slicing, and the fencepost

```python
letters = ["a", "b", "c", "d", "e"]
letters[0]        # 'a'
letters[-1]       # 'e'
letters[1:3]      # ['b', 'c']   — start included, end excluded
letters[:2]       # ['a', 'b']
letters[2:]       # ['c', 'd', 'e']
letters[::2]      # ['a', 'c', 'e']
letters[::-1]     # reversed copy
```

Slices never raise for out-of-range bounds (`letters[10:]` is `[]`); indexing does (`IndexError`). Slices copy; that can be expensive on a large list and is silent.

## Sorting, and the two ways

```python
numbers.sort()                    # in place, returns None
ordered = sorted(numbers)         # new list
names = ["Ada", "grace", "Alan"]
sorted(names, key=str.casefold)   # ['Ada', 'Alan', 'grace']
rows.sort(key=lambda r: r["ms"], reverse=True)
```

Two rules:

- `list.sort()` returns `None`. `x = items.sort()` sets `x` to `None` — a bug everyone writes once.
- `key` is called once per element. Use it instead of `cmp`-style comparisons, which Python 3 removed from `sort` deliberately.

Sorting is stable: equal keys keep their original order. That is how you sort by two fields — sort by the secondary key first, then by the primary:

```python
rows.sort(key=lambda r: r["service"])
rows.sort(key=lambda r: r["ms"], reverse=True)
```

## Aliasing, again — with pictures

```python
grid = [[0] * 3] * 3         # WRONG: three references to one inner list
grid[0][0] = 1
grid                          # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]

grid = [[0] * 3 for _ in range(3)]   # right: three separate lists
```

`[x] * n` repeats the reference, so mutable elements are shared. For immutable elements (`0`, `"a"`) the repeat is fine; for lists and dicts it is a trap. This is the same rule as `b = a` in chapter 2, one level deeper.

Copying:

```python
shallow = rows.copy()          # new outer list, shared inner objects
import copy
deep = copy.deepcopy(rows)     # fully independent
```

Most code needs shallow copies. Deep copies are slow and often a sign that two parts of the program are sharing a structure they should not.

## Iteration patterns worth memorising

```python
for item in items:                       # values
for index, item in enumerate(items):     # index and value
for a, b in zip(xs, ys):                 # pairs, stops at shortest
for key, value in mapping.items():       # dict
for row in rows:                         # list of dicts
```

And the collection-level reductions:

```python
sum(values)
min(values), max(values)
any(flag for flag in flags)
all(flag for flag in flags)
len(items)
max(rows, key=lambda r: r["ms"])
```

`any` and `all` short-circuit, which matters when the generator has side effects or is expensive. `sum([])` is `0`, but `min([])` raises `ValueError` — with no elements there is no minimum. Handle the empty case explicitly; a crash at the boundary is better than a lie.

## Comprehensions and generators

```python
squares = [n * n for n in range(10)]
actives = [u for u in users if u.active]
by_service = {r["service"]: r for r in rows}      # dict comprehension
unique = {r["service"] for r in rows}             # set comprehension
pairs = [(a, b) for a in xs for b in ys]          # nested loops
```

A generator expression looks the same with parentheses and produces values lazily:

```python
total = sum(r["ms"] for r in rows)
first_error = next((r for r in rows if r["level"] == "ERROR"), None)
```

The `next(..., None)` idiom is a clean "find first or default". It works because the generator stops at the first match.

When to use which:

| Need | Use |
|---|---|
| the whole list, more than once | list comprehension |
| one pass, streamed | generator expression |
| huge file, memory matters | generator, and iterate |
| side effects | a plain loop, not a comprehension |

A comprehension with a side effect (`[log(x) for x in xs]`) builds a list nobody wants and confuses the reader. Use a loop.

## `enumerate` beats `range(len(...))`

```python
# no
for i in range(len(rows)):
    print(i, rows[i])

# yes
for i, row in enumerate(rows):
    print(i, row)
```

`range(len(...))` is a tell that the author learned another language first. There is one legitimate use: when you need to modify the list at the index you are visiting — and even then, building a new list is usually clearer.

## Slicing for batches

```python
def batches(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]
```

That is how you send 10,000 rows to an API that accepts 100 at a time. It is also the place where the last batch is smaller and the code that assumes `size` breaks — the exam asks about exactly this.

## Lists vs tuples vs sets

| Structure | Ordered | Mutable | Duplicates | Use |
|---|---|---|---|---|
| `list` | yes | yes | yes | a sequence you build |
| `tuple` | yes | no | yes | a fixed record, a key, a return value |
| `set` | no | yes | no | membership, de-duplication |
| `dict` | yes (insertion) | yes | keys unique | lookup by key |

A tuple is not a "read-only list"; it is a record. `(lat, lon)` is a pair with meaning by position. Returning a tuple from a function is fine for two or three values; beyond that, a dataclass (chapter 11) names the fields.

Sets are the right tool for "have I seen this?":

```python
seen = set()
for event in events:
    if event.id in seen:      # O(1)
        continue
    seen.add(event.id)
```

A list membership test is O(n), so the same loop with a list is O(n²). On 100,000 events that is the difference between instant and a minute.

:::practice "Rewrite three loops"
Given `rows` (dicts with `service`, `ms`, `level`):

1. Build a list of `(service, ms)` for rows where `level == "ERROR"`, sorted by `ms` descending, using one comprehension and one `sorted`.
2. Print the index and service of the first five error rows with `enumerate`, stopping early with `break`.
3. Split the rows into batches of 50 and print the size of each batch, including the last.

Then explain why `zip(a, b)` can silently drop data and how `strict=True` changes that.
:::

## What good looks like

Good list code iterates over values, uses `enumerate` and `zip` where they clarify, sorts with `key`, and never mutates a list while iterating it. It knows which operations are O(n) and avoids `pop(0)` in a loop.

The professional habit is noticing aliasing: when two names can reach the same mutable object, ask whether that is intended. Usually it is not, and the bug is silent until a customer sees their row change twice.

:::resources
WATCH | Lists, tuples, and iteration — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+lists+tuples+iteration | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
