# Lab 2 — Reconcile, and preserve the right state

**5 hours · 17 hidden tests · pass 70**

## Goal

Build `reconcile.py`: given the previous child list and the next one, decide which instances are mounted, updated, unmounted, and **which keep their state**. This is the algorithm behind every "my input text jumped to another row" bug.

## Required interface

```
python reconcile.py <input.json>
```

```json
{"prev": [<node>], "next": [<node>]}
```

A node: `{"type": "Row", "key": "a", "state": {"note": "x"}, "props": {...}}`. `key` is a string or `null`; `state` and `props` default to `{}`.

stdout:

```json
{"children": [<node>], "mounted": ["a"], "unmounted": ["#0"],
 "updated": ["b"], "warnings": []}
```

`children` is in the **next** order, with preserved or fresh state. `mounted`/`unmounted`/`updated` use the child's key, or `"#<index>"` when unkeyed.

## Matching rules

1. A keyed next child matches the prev child **with the same key**.
2. An unkeyed next child matches the prev child **at the same index** if that child is also unkeyed and unused.
3. A match with the same `type` keeps the previous `state` and takes the next `props`. If the props differ (canonical JSON), the child is `updated`.
4. A match with a different `type` unmounts the old instance and mounts a new one with the next `state`.
5. An unmatched prev child is unmounted; an unmatched next child is mounted with its `state`.
6. If a child list mixes keyed and unkeyed children, add the warning `"mixed keyed and unkeyed children: unkeyed children match by position"`.

## Errors (exit 65, empty stdout)

Missing `prev`/`next`, either not a list, a node that is not an object, a missing or empty `type`, a non-string non-null `key`, a duplicate key among siblings, `state` or `props` not an object. `64` for the wrong number of arguments.

## Acceptance criteria

1. Keyed reorder and prepend preserve state exactly; unkeyed prepend shifts it by position.
2. Removals report unmounted; additions report mounted with their initial state.
3. A type change at the same key resets state.
4. `updated` reflects canonical prop inequality, not identity.
5. Mixed keys warn; duplicate keys fail.
6. Exit codes and empty stdout on failure.

## Marking

Matching 25 · state preservation 25 · mounted/unmounted/updated 20 · warnings and validation 20 · exit codes 10.

## Hint ladder

1. Build `by_key` from prev, and a `used` set. Iterate `next`; decide match or mount per child.
2. Keep `children` in next order; do not try to reorder prev.
3. Canonicalise state and props with `json.dumps(..., sort_keys=True)` before comparing.
4. The unkeyed branch must check `prev[index]` exists **and** is unused **and** is unkeyed.
5. A type change is not an in-place update; it is unmount plus mount, which is why the state resets.
6. Test the unkeyed prepend early. It is the one that looks wrong and is correct.

## Professional detail

React's reconciler is more complex than this — fragments, portals, suspense — but the identity rule is exactly rule 3: same type and same position (or key) means the same instance. Every list bug you will debug in your career is a violation of it.
