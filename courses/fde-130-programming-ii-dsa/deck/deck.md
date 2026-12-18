# Programming II: Data Structures & Algorithms
!!! title

---

# Part One
!!! section Cost

---

# The nine-minute script
- 180,000 payments × 40,000 invoices: 7.2 billion comparisons
- Not a slow machine; a quadratic
- One dict, one pass, under a second
- The fix is the algorithm, not the line
> note: Open with the customer ticket from chapter 18. Ask the room how long 7.2 billion comparisons takes in Python — then show that the answer is "nine minutes", and that the machine was never the problem.

---

# Counting beats timing
- Wall-clock time varies by laptop, by load, by the weather
- Operation counts are reproducible and assertable
- Growth rate decides whether the next 10× of data fits
- Time once, at the end, to convert counts to seconds
> note: This is the frame for the whole course. If a learner remembers one thing, it should be that the question is "how does the cost grow", not "how many milliseconds was it".

---

# The table you will memorise
- n = 1,000: O(n log n) is 10,000 steps, O(n²) is 1,000,000
- n = 100,000: O(n²) is 10¹⁰ — eight minutes, not a slow function
- Roughly 10⁷ simple operations per second in Python
- Say the input size with every claim
> note: Point at the 100,000 row. Almost every "performance ticket" is this row, and almost every wrong fix is micro-optimisation of the inner line.

---

# Why the list index is O(1) and the insert is not
- A list is a contiguous block of pointers: index arithmetic
- `append` is amortised O(1): capacity doubles, occasionally copying
- `insert(0, x)` shifts every element: O(n)
- The container's cost is the access pattern, not the name
> note: Demo with lab 2's vector: print the capacity after each push, then time 10,000 `insert(0, ...)` calls against 10,000 appends.

---

# Part Two
!!! section Structures

---

# The hash table, in one picture
- Hash the key, probe from that slot
- Load factor above ~0.5: resize and rehash
- Delete leaves a tombstone, not a hole
- Without it, a later key in the same cluster becomes invisible
> note: Lab 4 makes this concrete: `alpha` and `theta` collide at slot 11, delete `alpha`, and a naive delete would make `theta` unfindable. The tombstone is the lesson.

---

# What costs the most in the wild
- `if x in some_list` inside a loop: the accidental O(n²)
- `list.pop(0)` as a queue: O(n) per dequeue
- A dict of 10 million entries: hundreds of megabytes
- A structure that passes 100-item tests and dies at 100,000
> note: Ask for examples from their own scripts. There is always one. The point is that the tests never catch it, because the tests use small data.

---

# Part Three
!!! section Order

---

# Stability is a requirement, not a detail
- "Sort by date, keep the existing order within a date"
- That is a stable sort, or a composite key
- `sorted` is stable (Timsort); heapsort and quicksort are not
- In lab 5 the tags make an unstable sort visible
> note: Tie this to a real report: two sorts applied in the right order give the answer, and the wrong order gives a plausible-looking wrong list.

---

# Quicksort's bet
- Split around a pivot; balance depends on the pivot
- Sorted input with a last-element pivot: O(n²)
- All-equal input with two-way partitioning: O(n²)
- Three-way plus a middle pivot: both cases back to O(n log n)
> note: Use the depth numbers from lab 5: 19 levels on 5,000 sorted records with a middle pivot, versus a stack overflow with the naive pivot at 5,000.

---

# Binary search is an invariant
- "Everything before lo is below the target"
- Half-open range [lo, hi), `mid + 1` on one side
- `bisect_left` is that function, in C
- The most useful version searches a predicate, not an array
> note: Emphasise the predicate form: first rate at which p99 exceeds the threshold, smallest container that fits. Same ten lines, no array in sight.

---

# Part Four
!!! section Graphs

---

# Anything with connections is a graph
- Services, packages, migrations, people, routes
- Adjacency list: O(V + E), the default
- BFS: fewest hops; DFS: reachability and order
- Always: mark visited, and decide directed or undirected
> note: Draw the service graph on the board and run BFS by hand. Then add one back edge and ask what happens without a visited set: the program hangs, and the bug is data-shaped.

---

# Dijkstra, and the assumption that carries it
- Settle the cheapest node; relax its edges
- Correctness rests on non-negative weights
- `heapq` has no decrease-key: push again, skip stale pops
- Negative weights need Bellman–Ford
> note: The stale-entry trick is the practical detail. Show the queue with two copies of a node and explain why the `done` set makes it harmless.

---

# Dynamic programming is recursion with memory
- State in English, recurrence, base cases, fill order
- Naive fib: 331 million calls for n = 40; memoised: 40
- Edit distance: two rows instead of a matrix
- If the subproblems do not repeat, it is not DP
> note: Write the edit-distance table for kitten/sitting on the board. The table is the explanation, and the traceback is what turns a number into a diff.

---

# Choosing is a cost calculation
- Exact key → dict; prefix → sorted list or trie
- Smallest repeatedly → heap; top-k → heap of size k
- Connections → traversal; choices over prefixes → DP
- Write n, the operation and the budget first
> note: Close the loop with lab 8: at 800,000 product names, `bisect` on a sorted list is usually the right answer, and the trie is the one you build after measuring.

---

# The four questions on every ticket
- What is n, really — the customer's count, not the sample?
- What is the acceptable cost — nightly report or keystroke?
- What does the operation suggest — key, prefix, smallest, path?
- What does it cost in space — does it fit in the container?
> note: These four questions are the exam's section E and the interview. Practise them out loud on the four tickets in chapter 18.

---

# What you can now do
- Count the cost of a loop instead of guessing at it
- Build the six structures the standard library hides
- Name the worst case of a sort, a search and a hash table
- Justify a data structure with numbers, in a review
> note: End on the labs: eight tools, 283 tests, and a habit of attaching a number and an input size to every claim about speed.
