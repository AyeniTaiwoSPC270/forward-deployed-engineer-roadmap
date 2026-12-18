# Dictionaries and sets: the lookup structures

> A list answers "what is at position 3?". A dictionary answers "what is the value for this key?" — and that question is most of programming.

Dictionaries are Python's most important data structure, and not only because JSON maps onto them directly. They are how you count, group, index, cache, configure, and dispatch. If you understand the hash table underneath, you also understand why some keys work and some do not.

## The basics

```python
user = {
    "id": 42,
    "name": "Ada",
    "active": True,
}
user["name"]           # 'Ada'
user["missing"]        # KeyError
user.get("missing")    # None
user.get("missing", 0) # 0
user["email"] = "ada@example.com"
del user["active"]
"name" in user         # True
```

The three access patterns and when to use them:

- `d[key]` when the key must exist; a missing key is a bug and should raise.
- `d.get(key, default)` when absence is normal.
- `key in d` when you only need to know.

Mixing these up is how you get `None` propagating through a program: `d.get` silently turns a typo into a missing value, and the failure surfaces three functions later. Prefer `[]` unless absence is expected.

## Iteration and ordering

```python
for key in user:                 # keys
for key, value in user.items():  # pairs
for value in user.values():      # values
list(user)                       # ['id', 'name', 'email']
```

Dictionaries preserve insertion order since 3.7. That makes them usable for ordered output, but it is not sorted order: `{"b": 1, "a": 2}` iterates `b` then `a`. Sort explicitly when order matters:

```python
for key in sorted(user):
    print(key, user[key])
```

Insertion order is a small thing with a large effect on reproducibility: JSON produced from a dict is stable if you build the dict in a stable order, and chaotic if you build it from a set.

## Counting and grouping

The counting idiom, written by hand:

```python
counts = {}
for row in rows:
    service = row["service"]
    counts[service] = counts.get(service, 0) + 1
```

The same with `Counter`:

```python
from collections import Counter

counts = Counter(row["service"] for row in rows)
counts.most_common(3)     # [('payments', 12), ('search', 9), ...]
```

And grouping, by hand:

```python
groups = {}
for row in rows:
    groups.setdefault(row["service"], []).append(row)

# or
from collections import defaultdict
groups = defaultdict(list)
for row in rows:
    groups[row["service"]].append(row)
```

`defaultdict` removes the `setdefault` dance, but it also creates a key on read — `groups["typo"]` inserts an empty list. That is convenient and occasionally surprising; use a plain dict when absence must stay absent.

`itertools.groupby` is the third way and the one most often misused: it groups **consecutive** equal keys, so you must sort first.

```python
from itertools import groupby

rows.sort(key=lambda r: r["service"])
for service, group in groupby(rows, key=lambda r: r["service"]):
    print(service, sum(r["ms"] for r in group))
```

Forget the sort and you get many small groups; the output looks plausible and is wrong.

## Merging, updating, and copying

```python
a = {"x": 1, "y": 2}
b = {"y": 20, "z": 30}

a | b                 # {'x': 1, 'y': 20, 'z': 30}  (3.9+)
{**a, **b}            # same, older syntax
a.update(b)           # in place
a.copy()              # shallow
```

Merging is shallow: nested dicts are shared. Config merging is where this bites — you merge two configs, change a nested value, and discover you changed both.

## Keys: hashable, and why that word matters

A dictionary key must be **hashable**: its hash must not change while it is in the dictionary. Lists and dicts are not hashable; tuples are, if their contents are.

```python
d = {}
d[(1, 2)] = "point"          # fine
d[[1, 2]] = "point"          # TypeError: unhashable type: 'list'
```

A tuple containing a list is also unhashable. This is why the `(lat, lon)` tuple works as a cache key but `(lat, [lon])` does not.

`__hash__` and `__eq__` come in pairs: if two objects are equal, they must hash the same. Define `__eq__` on a class without `__hash__` and Python makes instances unhashable — a deliberate guard. Chapter 11 shows the right way with `@dataclass(frozen=True)`.

## `defaultdict`, `Counter`, `OrderedDict` — which one

| Need | Use |
|---|---|
| count things | `Counter` |
| group into lists | `defaultdict(list)` |
| accumulate sums | `defaultdict(int)` or `defaultdict(float)` |
| order by insertion and need `move_to_end` | `OrderedDict` (rare in modern Python) |
| LRU cache | `functools.lru_cache` |
| nested config with defaults | a plain dict, or a dataclass |

Do not reach for `defaultdict` when a plain dict plus a check is clearer. Its convenience hides the "did this key exist?" question, and sometimes that question is the point.

## Sets: membership as a data structure

```python
errors = {"ERROR", "FATAL"}
if level in errors:          # O(1)
    alert()

before = {"a", "b", "c"}
after = {"b", "c", "d"}
before & after               # {'b', 'c'} intersection
before | after               # union
before - after               # {'a'} difference
before ^ after               # symmetric difference
before <= after              # subset? False
```

Sets are the answer to "which of these have I seen?" and "which are new?". They are unordered, so never iterate one expecting order — and never build user-visible output directly from one without sorting.

Behind both dicts and sets is a hash table: average O(1) lookup, with the cost of memory and the requirement of hashability. That trade is why a set of a million integers is fine and a set of a million large objects is a memory problem.

## A realistic shape: index then report

```python
def index_by_id(rows):
    index = {}
    for row in rows:
        key = row["id"]
        if key in index:
            raise ValueError(f"duplicate id: {key}")
        index[key] = row
    return index

def totals(rows):
    out = {}
    for row in rows:
        service = row["service"]
        out[service] = out.get(service, 0) + row["ms"]
    return out
```

The first function turns a list into a lookup and refuses ambiguous data. The second aggregates. Almost every report is these two steps: index what you need to look up, aggregate what you need to show.

## A note on JSON

JSON objects become Python dicts, with string keys. That has two consequences worth remembering:

1. `{"1": "a"}` and `{1: "a"}` are different in Python but identical in JSON, because JSON keys are always strings. Convert at the boundary.
2. JSON has no tuple, no set, no date. Dates become strings; you choose the format and you parse it back explicitly.

```python
import json
from datetime import datetime, timezone

payload = {"id": 1, "at": datetime.now(timezone.utc).isoformat()}
text = json.dumps(payload)
back = json.loads(text)
when = datetime.fromisoformat(back["at"])
```

Always include the timezone in stored timestamps. A naive datetime is a bug waiting for a customer in another country.

:::practice "Build two reports"
From a list of rows with `service`, `status`, `ms`:

1. a dict mapping service → count of rows, using a plain loop with `.get`;
2. a dict mapping service → list of status codes seen, using `defaultdict(set)`;
3. the service with the highest total `ms`, using `max` with a key;
4. the set of services that appear in both `today` and `yesterday`.

Then write two lines explaining what `groups["typo"]` does when `groups` is a `defaultdict(list)` and why that is sometimes a bug.
:::

## What good looks like

Good dictionary code chooses deliberately between `[]` and `.get`, uses `Counter` and `defaultdict` where they remove noise, and never relies on iteration order without sorting. It knows that a key must be immutable and that merging is shallow.

The professional skill is spotting when a list should have been a dict: any code that loops over a list looking for a matching id is a dictionary waiting to be built, and it is usually the difference between a report that takes seconds and one that takes minutes.

:::resources
WATCH | Dictionaries and sets: the lookup structures — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+dictionaries+sets+lookup+structures | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
