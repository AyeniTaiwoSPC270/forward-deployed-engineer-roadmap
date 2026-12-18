# Tries, heaps, and choosing the right structure

> A hash map answers "is this exact key here". A trie answers "is anything here that starts with this", which is the question an autocomplete box actually asks.

This chapter adds two structures — the trie and the heap — and then steps back to the decision that matters more than either: given a problem, which structure is the answer, and what is the cost of the wrong one.

## The trie

A trie stores strings by their characters: each node is a character, each path from the root is a prefix, and a flag marks where a word ends.

```python
class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True            # end-of-word marker

    def __contains__(self, word):
        node = self.root
        for ch in word:
            if ch not in node:
                return False
            node = node[ch]
        return "$" in node
```

Each node is a dict from character to child. Lookup costs O(len(word)) — independent of how many words are stored. That is the trie's selling point: 10 or 10 million words, a lookup is 8 steps for an 8-character query.

Prefix search is the operation a hash map cannot do cheaply:

```python
    def starts_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        out = []
        self._collect(node, prefix, out)
        return out

    def _collect(self, node, prefix, out):
        if "$" in node:
            out.append(prefix)
        for ch, child in node.items():
            if ch != "$":
                self._collect(child, prefix + ch, out)
```

The traversal from the prefix node enumerates a subtree; the cost is proportional to the number of matches, not the number of words.

**Costs.** Space is the catch: a trie over 100,000 words of average length 8 has up to 800,000 nodes, each a dict object with the Python object overhead — tens of megabytes. A compressed trie (radix tree) collapses single-child chains and is what real autocomplete services use, alongside a sorted array with `bisect` for the prefix range, which is often faster because it is cache-friendly and has no pointer chasing.

**Where tries appear.** Autocomplete, type-ahead search, IP routing tables (longest-prefix match on bits), spell check, and the Aho–Corasick string-matching automaton. For "give me everything starting with X" over a static word list, `bisect` on a sorted list is a legitimate and often better answer — say so rather than reaching for the clever structure.

## The heap

A binary heap is a complete binary tree stored in a flat list, with the property that each parent is ≤ its children (min-heap). It gives you:

- peek the smallest in O(1),
- push in O(log n),
- pop the smallest in O(log n),
- build from a list in O(n) (`heapq.heapify`).

Python's `heapq` is a min-heap on a plain list. There is no max-heap; negate the values.

```python
import heapq

heap = [5, 1, 9, 3]
heapq.heapify(heap)          # O(n)
heapq.heappush(heap, 0)      # O(log n)
smallest = heapq.heappop(heap)

# top-k largest, streaming, O(n log k) time, O(k) space
def top_k(stream, k):
    heap = []
    for value in stream:
        if len(heap) < k:
            heapq.heappush(heap, value)
        elif value > heap[0]:
            heapq.heapreplace(heap, value)
    return sorted(heap, reverse=True)
```

The top-k pattern is the one to internalise: keep a min-heap of size k, so the smallest of the current best k sits at the root and can be evicted in one comparison. Sorting the whole stream is O(n log n) and O(n) memory; for a stream of 10⁸ events and k = 10, the heap wins by an order of magnitude in time and by 10⁷ in space.

The other heap pattern is **merge k sorted streams**: push the head of each stream, pop the smallest and push the next from that stream. That is how a log aggregator merges 200 sorted files, and it is O(n log k).

## Choosing, with numbers

| Question | Structure | Cost |
|---|---|---|
| exact key lookup | dict / hash map | O(1) average |
| ordered keys, range scan | sorted list + `bisect`, or a B-tree | O(log n) |
| prefix completion | trie, or sorted list + `bisect` | O(len) / O(log n) |
| smallest repeatedly | heap | O(log n) per op |
| top-k from a stream | heap of size k | O(n log k) |
| first-in first-out | `deque` | O(1) |
| most-recently-used eviction | dict + `OrderedDict` / `dict` move-to-end | O(1) |
| membership in a huge set | `set` / Bloom filter | O(1) / O(k), no false negatives |
| "everything reachable from here" | graph + BFS | O(V + E) |

The wrong choice is usually not a wrong answer but a wrong cost, and it shows up as a timeout under real data rather than a failing test. A `list` used as a queue is O(n²) and passes every test with 100 items.

:::box amber "The structure that passes tests and dies in production"
`if x in my_list` on 10,000 items is 10,000 comparisons, 1 ms — invisible in a test, 100 seconds when the endpoint is called 100,000 times an hour. Ask "what does this cost per call, and how many calls" before shipping a linear scan inside a loop.
:::

## A worked decision

**Problem:** a log-processing service receives 50,000 events/second and must report the top 20 error codes in the last 5 minutes, on demand.

- Exact counts → dict of code to count, O(1) update.
- Top 20 from 200 distinct codes → a heap of size 20, or just `sorted(counts.items(), key=..., reverse=True)[:20]` — at 200 codes, sorting is 200 log 200, which is nothing. The clever heap is unnecessary here, and saying so is the correct engineering.
- The window → timestamps and eviction; a `deque` of (time, code) with per-code counters decremented on expiry.

The lesson: the numbers decide. A heap matters at 10⁶ candidates; at 200, a sort is clearer and fast enough. Choosing the structure is a cost calculation, not a fashion decision.

:::practice "Pick, then measure"
1. Implement `Trie` with `insert`, `__contains__` and `starts_with`. Load 50,000 words (use `/usr/share/dict/words` or generate from a word list) and time a lookup against a `set` of the same words.
2. Time `starts_with("pre")` on the trie against `[w for w in words if w.startswith("pre")]` on a list. At what word count does the trie win by 10×?
3. Implement `top_k` and compare with `sorted(stream)[-k:]` on 1,000,000 random numbers with k = 10, 1,000 and 100,000. Report both time and memory.
4. Use a heap to merge 20 sorted lists of 50,000 items each. Verify the result is sorted and count the comparisons.
5. For each of these, name the structure and justify it in one sentence: deduplicate 10⁸ URLs; find the 5 slowest endpoints from 1,000 samples; autocomplete 20,000 product names; keep the last 1,000 log lines.
:::

## What good looks like

Good engineers pick the simplest structure whose cost is adequate for the real size, and they write the size in the comment. They know a trie's space cost, a heap's k-dependence, and that a sorted list plus `bisect` beats both for static data.

The habit: before reaching for a data structure, write down n, the operation, and the acceptable cost. The structure follows from those three numbers, and so does the review comment that saves the next person a week.

:::resources
WATCH | Tries, heaps, and choosing the right structure — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+tries+heaps+choosing+right+structure | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
