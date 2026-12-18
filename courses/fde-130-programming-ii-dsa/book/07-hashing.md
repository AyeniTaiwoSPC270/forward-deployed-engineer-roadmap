# Hashing: the dictionary under the dictionary

> A dict is not a magic box with O(1) lookup. It is an array, a hash function and a collision rule — and the day one of those three fails, you will be the person who knows why.

Chapter 1's ticket was fixed by changing a list to a set. This chapter explains that fix at the level of memory: how a key becomes an index, what happens when two keys want the same slot, why the table resizes, and the two failure modes that produce security bugs rather than slow programs.

## The idea in three steps

A hash table stores key–value pairs in an array of slots. To look up a key:

1. Compute `h = hash(key)` — an integer derived from the key's value.
2. Reduce it to a slot: `i = h % capacity` (CPython uses a mask on a power-of-two size).
3. Look in slot i. If it holds this key, return the value.

Insertion is the same, storing into the slot when empty. Deletion clears the slot. That is the whole design, and everything else is about step 3 going wrong.

## A hash map in forty lines

```python
class HashMap:
    def __init__(self, capacity=8):
        self.slots = [None] * capacity      # list of (key, value) or None
        self.size = 0

    def _index(self, key):
        return hash(key) & (len(self.slots) - 1)

    def put(self, key, value):
        i = self._index(key)
        while self.slots[i] is not None:
            if self.slots[i][0] == key:
                self.slots[i] = (key, value)     # overwrite
                return
            i = (i + 1) & (len(self.slots) - 1)  # linear probe
        self.slots[i] = (key, value)
        self.size += 1
        if self.size * 2 >= len(self.slots):
            self._resize(len(self.slots) * 2)

    def get(self, key, default=None):
        i = self._index(key)
        while self.slots[i] is not None:
            if self.slots[i][0] == key:
                return self.slots[i][1]
            i = (i + 1) & (len(self.slots) - 1)
        return default

    def _resize(self, capacity):
        old, self.slots = self.slots, [None] * capacity
        self.size = 0
        for entry in old:
            if entry is not None:
                self.put(*entry)
```

This is **open addressing with linear probing**: on a collision, look at the next slot, then the next. It is the design CPython uses (with a more sophisticated probe sequence), and it is what Lab 4 asks you to build with proper deletion.

## Collisions, and the two ways to handle them

Two keys can hash to the same index. There are two families of fix:

**Chaining.** Each slot holds a list of entries; collisions append to the list. Deletion is trivial, the load factor can exceed 1, and the table degrades gracefully. Java's `HashMap` works this way. The cost is a pointer per entry and a second allocation.

**Open addressing.** All entries live in the table itself; a collision probes for another empty slot. Better cache behaviour and no per-entry allocation, but deletion is subtle — clearing a slot would break the probe chain for later keys, so you need a **tombstone**: a marker that says "was occupied, continue probing, may be reused". Lab 4 tests exactly this: insert a, insert b (collides), delete a, then look up b. Without tombstones, b becomes unreachable.

The probe sequence also matters. Linear probing (`+1, +2, ...`) creates **clusters**: a run of occupied slots grows and swallows neighbouring indices, so probe lengths rise. CPython uses a perturbed sequence — `i = (i * 5 + 1 + perturb) & mask`, with `perturb >>= 5` — which spreads probes across the table. Any sequence that visits every slot when the table is not full is correct; the good ones just keep clusters short.

## Load factor and resizing

The **load factor** is size / capacity. As it rises, probes get longer: at 0.5 the average probe is short, at 0.9 it is long, and at 1.0 an open-addressing table is full and lookups can loop forever.

CPython resizes when the table is two-thirds full (for dicts, when `fill * 3 >= size * 2`), doubling the capacity and reinserting every entry — O(n). Amortised over the insertions since the last resize, insertion stays O(1). This is the same geometric argument as `list.append`, with the same consequence: a single insert can pause.

| Load factor | Expected probes (linear) | Expected probes (random) |
|---:|---:|---:|
| 0.25 | 1.2 | 1.1 |
| 0.50 | 1.5 | 1.3 |
| 0.75 | 2.5 | 1.8 |
| 0.90 | 5.5 | 3.2 |

The table is worth remembering when someone sets a dict capacity by hand or stores a million entries in a table sized 1,000,001. Pick a power of two and let the library do it.

:::box amber "Worst case is not O(1)"
Every key hashing to the same slot makes every operation O(n), and an attacker who can choose keys — form fields, query parameters, JSON keys — can construct that input deliberately. This is a **hash-flooding** denial of service. CPython defends with SipHash and a per-process random seed, which is why `hash("a")` differs between two runs of Python. Do not disable `PYTHONHASHSEED` in production.
:::

## What makes a key hashable

A key must be hashable: it needs `__hash__` and `__eq__` that agree. The rule is: **if `a == b`, then `hash(a) == hash(b)`**. The converse is not required — unequal keys may share a hash, and the table resolves it by comparing.

Immutable built-ins are hashable: `str`, `int`, `float`, `bool`, `tuple` of hashables, `frozenset`. Mutable ones are not: `list`, `dict`, `set`. That is not arbitrary — a key that changes after insertion would hash to a different slot and become unreachable, so Python refuses at the type level.

```python
d = {}
d[(1, 2)] = "point"     # fine: tuple of ints
d[[1, 2]] = "point"     # TypeError: unhashable type: 'list'
```

For your own classes, `@dataclass(frozen=True)` gives you a correct `__hash__` and `__eq__` for free. A frozen dataclass is the right key type for anything with more than one field. If you define `__eq__` on a mutable class, Python sets `__hash__ = None` and you get the same `TypeError` — a deliberate guard, not an obstacle.

## Sets are the same table

A `set` is a hash table with no values: the key is the element. So `x in s` is O(1) average, `s.add(x)` is O(1) amortised, and iteration order is the table's slot order — which depends on the hash values, and therefore on the seed. Two consequences:

- Never assert on the order of a set in a test. Sort it first.
- Set operations (`|`, `&`, `-`, `^`) are linear in the smaller set and are the fastest way to do bulk membership and deduplication.

```python
before = {r["email"] for r in old_rows}
new = [r for r in new_rows if r["email"] not in before]
```

That is chapter 1's fix, written with the vocabulary of this chapter: one linear pass to build the table, one average-constant lookup per row.

## Dicts keep insertion order, and that is a design feature

Since 3.7, `dict` guarantees insertion order. The table stores an entries array in insertion order plus an index array pointing into it, so iteration walks the compact entries array rather than the sparse slots. This is why iteration is fast, why `popitem()` (LIFO) and `popitem(last=False)`-style patterns exist on `OrderedDict`, and why `dict.fromkeys(xs)` preserves the first occurrence's order while deduplicating.

```python
list(dict.fromkeys(["b", "a", "b", "c"]))   # ['b', 'a', 'c']
```

One line, O(n), ordered dedupe with no import. Keep it.

:::practice "Predict the table"
1. With `capacity = 8` and `hash(k) & 7`, insert keys hashing to 0, 8, 16, 1 in that order. Draw the slots. What is the probe length of the lookup for 16?
2. Delete the key at slot 0 and look up 16 again. What goes wrong without a tombstone?
3. At load factor 0.75 with linear probing, why does the average probe length exceed 3 even though only a quarter of slots are empty?
4. `hash((1, 2)) == hash((1, 2))` — true. Is `hash((1, 2)) == hash((2, 1))`? What does that tell you about tuple hashing and order?
5. Why does `d[[1]] = 1` raise, while `d[frozenset([1])] = 1` is fine?
:::

## What good looks like

Good code uses a dict or set whenever it is about to write a linear search, and it knows the cost of a bad hash: average O(1), worst O(n), and a security problem when keys are attacker-controlled. It never relies on set order, and it uses frozen dataclasses or tuples as composite keys.

The habit: when you write `for x in xs: if x in ys`, stop. One of those two wants to be a set. That single substitution is the highest-return optimisation in ordinary Python, and it is the answer to the ticket in chapter 1.

:::resources
WATCH | Hashing: the dictionary under the dictionary — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+hashing+dictionary+under+dictionary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
