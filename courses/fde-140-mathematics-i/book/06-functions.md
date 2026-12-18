# Functions, injections, and the pigeonhole principle

> A hash function maps a million keys into a table of a thousand slots. Something has to give, and the pigeonhole principle tells you exactly what: at least a thousand keys per slot on average, and collisions no matter how good the function is.

A **function** `f : A → B` assigns to each element of A exactly one element of B. The word "exactly" is doing work: every input has an output, and no input has two. That is the difference between a function and a relation, and it is why "lookup" can be a function while "search" sometimes is not.

## Injective, surjective, bijective

- **Injective (one-to-one):** `f(a) = f(b)` implies `a = b`. Different inputs give different outputs. Losing an input is what injection prevents.
- **Surjective (onto):** every element of B is hit by something. A surjective function loses no output.
- **Bijective:** both, so the function is a perfect renaming, and an inverse exists.

For finite sets, sizes settle everything:

| Property | Consequence |
|---|---|
| injective | `|A| ≤ |B|` |
| surjective | `|A| ≥ |B|` |
| bijective | `|A| = |B|` |

So an injective function from 10,000 users into 256 possible values is impossible — which is the pigeonhole principle, stated as a fact about sizes. That one line explains hashing collisions, UUID truncation, and why your 8-bit status column cannot hold 300 statuses.

## Composition and identity

Function composition is `(g ∘ f)(x) = g(f(x))`, and it is associative but not commutative — `strip(lower(x))` is not `lower(strip(x))` in general, although in that particular case it happens to be, which is exactly the kind of accidental agreement that makes bugs survive review.

The identity function `id(x) = x` is the unit. In code, `id` shows up as the default transform in pipelines, and "applying the identity is free" is why a list of transformations can be empty.

`f` is invertible exactly when it is bijective. Truncating a UUID to 64 bits is not invertible, and no amount of cleverness makes it so — the information is gone. That is a mathematical fact, not an implementation detail, and it is the correct answer to "can we shorten the ids and still look them up?".

## The pigeonhole principle

**If n items are placed in m boxes and n > m, at least one box contains two items.**

Three forms, in increasing usefulness:

1. **Basic.** 13 people, 12 months: two share a birthday month.
2. **Generalised.** n items in m boxes: some box has at least `⌈n/m⌉` items. A million keys in a 1,000-slot table: at least 1,000 keys per slot on average, and with a good hash the maximum is around `ln n / ln ln n ≈ 5` times the average — but it is never zero collisions.
3. **Contrapositive, for impossibility.** If every box must hold at most one item, you need at least as many boxes as items. This is how you prove a data structure cannot work.

The classic application: **any hash table must handle collisions**, because the domain is larger than the codomain. Open addressing, chaining, cuckoo hashing — all of them are answers to the same theorem. "Use a perfect hash" means "find a function that is injective on your specific key set", and it is possible only because the key set is fixed and smaller than the slot count.

The other application is testing: if your test matrix has 300 accounts and the feature combinations number 500, you cannot cover them all. Either reduce the combinations or accept documented gaps — but say so, rather than claiming coverage.

:::box "The pigeonhole principle in one sentence"
If you put more things into fewer places, some place gets more than one. Everything else is arithmetic.
:::

## Sizing, with the pigeonhole as a tool

**How many bits for 1,000,000 distinct ids?** `2^20 = 1,048,576`, so 20 bits suffice for the *count*, and 20 bits is exactly one million possible values — a bijection only if ids are dense. This is why a 20-bit id space and a million users is a collision machine: any allocation scheme that reuses ids will collide, and the birthday bound makes it happen sooner than intuition suggests.

**The birthday bound.** With m slots and n random insertions, the chance of at least one collision is about `1 - e^{-n²/(2m)}`. For 50% collision probability, `n ≈ 1.177·√m`. A 64-bit hash has `m = 1.8 × 10^19`, so 50% collision needs about `5 × 10^9` items — which is why 64-bit ids are "safe" and 32-bit ids (about 77,000 items for 50%) are not. Chapter 9 returns to this with actual numbers.

**Sampling and coverage.** If you have 12 edge cases and 5 test environments, some environment exercises at least `⌈12/5⌉ = 3`. That is the argument for pairing edge cases across environments rather than testing all of them everywhere.

## Lossy maps are still functions

A hash is a function from keys to a small set of integers. It is not injective, by pigeonhole. A checksum is a function from files to 32 bits; not injective. A `dict` from id to row is not injective if two rows share an id — and the dict will silently keep the last one, which is why "the join produced duplicates" is a data-quality bug rather than a code bug.

When you write a mapping in a specification, state which of the three properties you need:

- "Every order has exactly one customer" — a function, and you should check it is well defined.
- "Every customer with orders has at least one" — surjectivity onto the set of customers with orders.
- "Customer ids are unique" — injectivity of the id-to-customer map.

Those three sentences are database constraints: foreign key, not-null and uniqueness. The maths and the schema are the same statement in two notations, and knowing that saves you from arguing about which layer "should" enforce it.

:::practice "Count the boxes"
1. Classify `f(x) = x²` on integers as injective, surjective, bijective (to which codomain?). Do the same for `f(s) = s.lower()` on strings, and `f = len` on strings.
2. Prove that no function from a 300-element set to a 256-element set is injective. Which pigeonhole form did you use?
3. A service generates 40-bit ids. How many ids until a 50% chance of collision, using `1.177·√m`? At 10,000 ids per day, how many years is that?
4. Your test matrix has 8 features with 3 states each and 40 test accounts. How many combinations can each account cover at best, and what does that mean for "full coverage"?
5. A `dict` is built from a query that returns duplicate ids. What does the dict contain, which function property has failed, and where should the constraint live?
:::

The reflex worth keeping: whenever you map a large set into a small one, ask what property you need and what the pigeonhole principle says you cannot have. It will tell you, before you write the code, that the collision handling is not optional.

:::resources
WATCH | Functions, injections, and the pigeonhole principle — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+functions+injections+pigeonhole+principle | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
