# Problem solving when someone is waiting

> An interview, an incident, a customer on a call: the algorithm is only half the job. The other half is making progress visible while you think, and knowing when to stop optimising.

## The shape of a timed problem

Every timed algorithmic problem, whether an interview or a production incident, gives you four resources: time, information, a listener, and a way to check. Strong candidates are not the ones who see the answer fastest. They are the ones who use all four deliberately.

A workable sequence for a 35-minute problem:

1. **Restate the problem in one sentence, with inputs and outputs.** Two minutes. This catches half of all misunderstandings before any code exists.
2. **Ask the three questions that change the solution.** Size of input, range of values, and what "best" means. Bounds decide the algorithm.
3. **Work a tiny example by hand.** Three to six elements. Where the pattern hides, the example finds it.
4. **State a brute force, and its complexity.** This guarantees a correct answer exists, and it gives you the baseline to beat.
5. **Improve one thing at a time.** Identify the wasted work, name the structure that removes it, state the new complexity.
6. **Code the improved version.** Narrate what you are doing, not what you hope.
7. **Test on the example, then on an edge case.** Empty, one element, duplicates, maximum.

That is not a performance. It is a checklist that prevents the two failure modes: silence, and coding before thinking.

## Bounds decide the algorithm

The single most useful question is "how big is the input?" Because it eliminates most options immediately.

| Input size | Acceptable complexity | Structures that fit |
|---|---|---|
| n ≤ 10 | O(n!), O(2^n · n) | brute force, permutations |
| n ≤ 20 | O(2^n · n) | bitmask DP, meet in the middle |
| n ≤ 500 | O(n³) | Floyd–Warshall, triple loops |
| n ≤ 5,000 | O(n²) | pairwise comparisons, DP tables |
| n ≤ 10^5 | O(n log n) | sort, heap, binary search, BFS |
| n ≤ 10^7 | O(n) | one pass, hashing, counting |
| n ≥ 10^9 | O(log n), O(1) | arithmetic, matrix power, binary search on answer |

If the interviewer says n ≤ 100,000, an O(n²) solution is wrong regardless of how clean it is. If they say n ≤ 20, an O(n log n) solution may be over-engineering and slower in practice. Asking the bound is not a stall; it is the first engineering decision.

## Recognition cues, not memorised answers

You cannot memorise enough problems. You can memorise the cues that map a problem to a family.

**"Contiguous subarray, maximum/minimum sum or length"** → sliding window, or prefix sums. If the array has negative numbers, a sliding window usually breaks; prefix sums plus a hash map survive.

**"Sorted array, find a pair or a boundary"** → two pointers. Opposite ends for a pair sum; same direction for deduplication.

**"Top k, kth largest, merge k lists"** → heap. O(n log k), which beats sorting when k is small.

**"Shortest path, unweighted"** → BFS. **"Weighted, non-negative"** → Dijkstra. **"Negative edges"** → Bellman–Ford. **"All pairs"** → Floyd–Warshall.

**"Dependencies, ordering, cycles"** → topological sort, and a cycle exists if the sort cannot consume every node.

**"Count the ways, or the best value, with choices at each step"** → dynamic programming. Define the state first: what does `dp[i]` mean? If you cannot say it in one sentence, you cannot write the recurrence.

**"Are these connected, with merges arriving"** → union-find.

**"Prefix, range sum, or repeated queries on a static array"** → prefix sums, then a Fenwick or segment tree if updates arrive.

**"Matching strings, many patterns"** → trie, or Aho–Corasick if the patterns are numerous.

The cue-to-family table is worth more than any single solution, because it generalises and it lets you say something intelligent when you do not know the answer.

## Narrating without rambling

In an interview, silence is the enemy. The interviewer cannot evaluate thinking they cannot hear, and they cannot help if they do not know where you are stuck.

Useful sentences:

- "The brute force is O(n²): for each element, scan the rest. The wasted work is the repeated scan, so I want a structure that answers 'have I seen this value' in O(1)."
- "I am choosing a hash map over sorting because I only need membership, not order, and that saves the log factor."
- "This edge case worries me: duplicates. Let me decide whether the window should include equal values."
- "I have a solution that is correct but O(n²). With the stated bound of 10^5, that will not pass, so I want to spend the next five minutes on the heap version."

That last one is the highest-value sentence in the room. It shows you know the bound, you know your solution's cost, and you are making a deliberate trade-off rather than hoping.

## When you are stuck

Four moves, in order, and each is better than staring.

**Shrink the problem.** Solve it for n = 3 by hand. Then n = 4. The pattern usually appears.

**Change the representation.** Sort it. Negate it. Prefix-sum it. Draw it as a graph. Turn the array into a hash map of value to index. Many "hard" problems are easy once the representation matches the structure.

**Solve a related problem.** Find the maximum instead of the count. Allow one violation instead of none. The relaxed solution often contains the insight.

**Say what you would look up.** "I know this is a shortest-path variant; I would check whether the weights can be negative before choosing Bellman–Ford." Honesty plus a decision procedure beats a confident wrong answer.

What not to do: silently abandon the plan, write code that you have not explained, or argue that the brute force is fine when the bound says otherwise.

## The production version of the same skill

At 2 a.m. the problem is not an interview, but the checklist is the same shape.

**Restate the symptom.** "Checkout is slow for 5% of users since 14:00" is a different problem from "the site is down".

**Ask the bound.** How many users, how slow, since when, which region. The answers eliminate most hypotheses.

**Find the cheapest discriminating test.** A query on the slow path, a log line, a metric by dimension. One test that splits the hypothesis space in half is worth ten guesses.

**State the hypothesis and the prediction.** "If it is the missing index, the query plan will show a sequential scan and the latency will be proportional to table size." Then check.

**Fix the cause, not the symptom, unless the house is on fire.** Restart to stop the bleeding, then fix. Write down both.

This is the same discipline as the interview: make your reasoning visible, choose the test that discriminates, and do not code before you know what you are coding.

## Practice that actually transfers

Solving 300 random problems builds pattern matching and nothing else. A better loop, and the one this course uses:

1. Pick one problem. Set a 25-minute timer.
2. Talk aloud for the whole 25 minutes, even alone. Record it if you can bear it.
3. If you finish, write the complexity and three edge cases you tested.
4. If you do not, stop at 25 minutes and read the solution. Then, with it closed, rewrite it from scratch.
5. Two days later, solve it again cold. If you cannot, you did not learn it; you recognised it.
6. Keep a one-line log: problem, family, the insight, the mistake.

The log is the asset. After fifty entries you will see that your mistakes cluster — off-by-one in windows, forgetting duplicates, choosing the wrong state — and you can fix a cluster in an afternoon. That is deliberate practice, and it is why ten problems solved this way beat a hundred skimmed.

:::practice "Run the checklist under a timer"
1. Take three problems you have never seen. For each, spend two minutes restating, bounding and working a tiny example before writing anything.
2. Write the brute force and its complexity for all three.
3. Improve one, narrating aloud. Record yourself and count how many seconds of silence there were.
4. For one problem you cannot solve in 25 minutes, read the solution, close it, and rewrite from memory.
5. Two days later, solve one of the three cold. Note what you forgot.
6. Start the log with five entries: problem, family, insight, mistake.
:::

:::resources
WATCH | Problem solving when someone is waiting — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+problem+solving+someone+waiting | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I ask for the input bound before choosing an algorithm.
- I can name the family from the cue, not from having memorised the answer.
- I narrate my reasoning and my complexity, and I stop to re-plan when stuck.
:::
