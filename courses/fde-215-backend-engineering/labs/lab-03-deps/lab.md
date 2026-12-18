# Lab 3 — Dependency resolution

**4 hours · 23 hidden tests · pass 70**

## Goal

Build `deps.py`: resolve a graph of providers for one request — each dependency built once, shared dependencies reused, overrides honoured, cycles reported with the loop. This is `Depends()` with the framework removed. Everything that makes it subtle is graph reasoning, not HTTP.

## Required interface

```
python deps.py <input.json>
```

```json
{
  "providers": [
    {"name": "db", "deps": [], "value": "conn"},
    {"name": "repo", "deps": ["db"], "value": "repo"},
    {"name": "app", "deps": ["repo"], "value": "handler"}
  ],
  "target": "app",
  "overrides": {"db": "fake-conn"}
}
```

stdout:

```json
{"order": ["repo", "app"], "values": {"db": "fake-conn", "repo": "repo", "app": "handler"},
 "calls": 2, "hits": 0}
```

or, on a cycle (exit `70`):

```json
{"error": "cycle", "path": ["a", "b", "a"]}
```

A provider's `value` is opaque JSON — a string here, in reality the object returned by a factory. You are simulating the call; you never execute it.

## The rules

1. **Post-order.** A provider appears in `order` only after all of its dependencies, and `order` holds only providers actually built — `calls == len(order)`.
2. **Dependencies are visited in declared order**, not alphabetically. Same input, same order, every run.
3. **Build once per request.** The first visit builds and caches; every later request for that name increments `hits` and reuses the value. A shared database connection opened twice in one request is the bug this models.
4. **An override replaces the provider entirely.** Its own dependencies are **not** resolved, it does not appear in `order`, and it does not count in `calls`. Every consumer sees the same override value.
5. **Reachability only.** Providers the target cannot reach are never validated for cycles, never in `order`, never in `values`.
6. **`values` covers everything reachable**, overrides included. Overriding the target itself yields `order: []`, `calls: 0`.
7. **Cycle detection is about the stack, not the cache.** A name already in `values` is a hit; a name currently on the DFS stack is a cycle. Confusing the two is the failure mode the diamond tests are looking for.

## Cycle path

The path starts at the **first occurrence** of the repeated name on the stack, and ends with that name again:

```
app → a → b → a        path: ["a", "b", "a"]
a → a                  path: ["a", "a"]
```

stdout carries exactly one JSON line and the process exits `70`.

## Bad input (`65`)

- `providers` missing or not a list; an entry that is not an object, or has no non-empty string `name`;
- duplicate provider names;
- `deps` not a list of strings; a dependency on a provider that does not exist;
- `target` not a string or not a declared provider; `overrides` not an object, or naming a provider that does not exist.

None of these is a cycle, and none of them may exit `70`.

:::practice "Make the cache visible"
Add a temporary `print` to stderr inside the build branch and run a diamond graph. Count the lines against `calls` and `hits`. Then work out what breaks if you move the `values[name] = value` line *before* the recursion — that one-line change turns a legal diamond into a false cycle.
:::

:::box warn "Why the override must skip sub-deps"
It is tempting to resolve the real provider and discard the result — instructions say "skip", so skip. Resolving it opens a connection, runs a migration check, or hits the network during a test. The point of an override is that the subtree does not exist for this request.
:::

## Definition of done

- 23 tests green.
- You can draw the diamond case and state `order`, `calls`, `hits` without running anything.
- You can explain the difference between "already built" and "currently being built", and which one a cycle is.

## Solution notes

The reference keeps `values` (finished), `order` (invocation log), and the `stack` (in progress) as three separate things, which is why the checks read plainly: `in values` → hit, `in stack` → cycle, else build. Depth-first from the target, and the graph never needs to be stored inverted.
