# Lab 3 — Schedule an effect

**6 hours · 18 hidden tests · pass 70**

## Goal

Build `effects.py`: given a dependency array and a sequence of renders, produce the exact run/cleanup schedule React would perform — including StrictMode's double invocation — and report the dependencies the effect reads but does not declare. This is the lab that makes `[]` mean something precise.

## Required interface

```
python effects.py <input.json>
```

```json
{
  "deps": ["items", "status"],
  "reads": ["items", "status"],
  "renders": [{"values": {"items": 1, "status": "open"}}],
  "strictMode": false
}
```

`deps` is a list of names, an empty list, or `null` (no dependency array). `reads` defaults to `[]`; `strictMode` to `false`.

stdout:

```json
{"ops": [{"op": "run", "render": 0}, {"op": "cleanup", "render": 1}],
 "runs": 1, "cleanups": 1,
 "warnings": [{"code": "missing-dependency", "dep": "items", "render": 0}]}
```

## Scheduling rules

- The first render always runs the effect.
- `null` deps: runs after **every** render. Cleanup runs before each re-run and at unmount.
- `[]`: runs once after the first render; cleanup only at unmount.
- Named deps: runs when any listed value differs from the previous render by **deep equality** (object key order does not matter).
- A re-run is always: cleanup (if active), then run.
- At the end of the render sequence, cleanup the active effect once.
- **StrictMode**: on the first render only, after the first run, perform cleanup and run again. Later renders are not doubled.

`render` in each op is the index of the render during which the work happens; the final unmount cleanup uses the last index.

## Warnings

If `deps` is a list (including `[]`) and `reads` contains a name that is not in `deps`, emit one `missing-dependency` warning for that name on every render. With `null` deps there are no warnings: the effect re-runs every time, so it cannot be stale.

## Errors (exit 65, empty stdout)

Missing `deps`; `deps` not a list of strings or null; duplicate names in `deps`; `reads` not a list of strings; `strictMode` not a boolean; `renders` empty or not a list; a frame that is not an object; `values` not an object; a render with no value for a declared dependency. `64` for the wrong argument count.

## Acceptance criteria

1. `[]`, `null` and named dependency arrays produce the right run count and op sequence.
2. Deep equality, including key order, decides re-runs.
3. Cleanups happen before re-runs and exactly once at unmount.
4. StrictMode doubles the mount only.
5. Missing dependencies warn per render; `null` deps never warn.
6. All validation and exit codes are exact.

## Marking

Dependency comparison 25 · op sequence 25 · StrictMode 15 · warnings 15 · validation and exit codes 20.

## Hint ladder

1. Keep `active`, `previous` and the op list; the loop body is six lines once those exist.
2. Compare with canonical JSON, not `==` on dicts (order) or `is` (identity).
3. StrictMode is a special case of `index == 0`, not of "every run".
4. The unmount cleanup is outside the loop; forgetting it is the most common failure.
5. The warning is per read name, per render. Emit the first missing name only if you prefer, but say so in `lab.md` and keep the tests consistent.
6. Write the `[]` test first; it is the one whose expected sequence is shortest and easiest to get wrong.

## Professional detail

Effects fail in production in exactly two ways: they do not clean up, and they close over values they did not declare. This lab makes both visible as data. The lint rule you will use at work is the warning list you just implemented.
