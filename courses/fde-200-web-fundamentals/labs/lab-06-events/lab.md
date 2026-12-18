# Lab 6 — Simulate event propagation

**4 hours · 16 hidden tests · pass 70**

## Goal

Build `events.py`: given a parent tree, a target and listeners with phases and flags, produce the order in which handlers run, and whether the default was prevented or propagation stopped.

## Required interface

```
python events.py <input.json>
```

```json
{"nodes": {"root": {"parent": null}, "row": {"parent": "root"}, "button": {"parent": "row"}},
 "listeners": [{"id": "root-capture", "node": "root", "phase": "capture", "order": 1},
               {"id": "button", "node": "button", "order": 1},
               {"id": "row", "node": "row", "phase": "bubble", "order": 1}],
 "target": "button"}
```

Output: `{"order": ["root-capture", "button", "row"], "default_prevented": false, "propagation_stopped": false, "path": ["root", "row", "button"]}`.

Traversal: capture listeners from the root down to the target's parent, then all listeners on the target (registration order), then bubble listeners from the parent up to the root. Listeners on the same node run in `order` ascedning.

Flags: `prevent` sets `default_prevented` and does not stop anything; `stop` lets the rest of the current node's listeners run, then stops the journey; `immediate` stops at once, including the rest of the current node.

## Rules

- `phase` defaults to `bubble`; `order` defaults to 0.
- `stopCapturePropagation` does not exist as a separate concept here: `stop` in a capture listener halts before the target.
- Exit `0` ok, `64` usage, `65` bad input (unknown node or target, cycle in parents, bad phase).

## Errors

Missing args → 64. Unknown target, unknown listener node, bad phase, parent cycle, non-object nodes → 65. stdout empty on failure.

## Acceptance criteria

1. Order is capture, target, bubble.
2. `path` is root → target inclusive.
3. `stop` on the target still runs that node's later listeners, then stops ancestors.
4. `immediate` stops even the node's later listeners.
5. `prevent` never changes the order.
6. Exit codes exact.

## Marking

Phase ordering 30 · path 10 · stop vs immediate 30 · prevent 15 · validation 15.

## Hint ladder

1. Build `path` by walking parents, then reverse it.
2. Sort each node's listeners by `order` once.
3. Capture loop over `path[:-1]`; target loop; bubble loop over `reversed(path[:-1])`.
4. `stop`: finish the node's loop, then return a "halt" flag.
5. `immediate`: return from inside the loop.
6. Detect parent cycles with a `seen` set.

## Fixtures

`fixtures/nested.json` — four levels with a capture listener at the root and bubble listeners at the list and root.

## Professional detail

Delegation works because of bubbling; modal close bugs are `stopPropagation` errors. This simulator is the model you should carry into every `addEventListener`.
