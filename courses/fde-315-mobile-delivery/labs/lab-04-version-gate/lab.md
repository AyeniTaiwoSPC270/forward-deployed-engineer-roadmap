# Lab 4 — Version gate

**2 hours · 16 hidden tests · pass 70**

Build `version_gate.py`: parse semantic versions, compare them, decide whether the installed app is supported, classify the update, and check OTA runtime compatibility.

## Interface

```python
def parse_version(value) -> tuple[int, int, int]
def compare(left, right) -> int
def is_supported(current, minimum) -> bool
def update_kind(current, latest, minimum) -> str   # none | optional | forced
def runtime_compatible(binary_runtime, update_runtime) -> bool
def next_build(build) -> int
```

## Rules

- Versions are exactly `MAJOR.MINOR.PATCH`, optional leading `v`; prerelease strings raise.
- `compare` returns −1, 0, or 1 by numeric tuple.
- `update_kind`: `none` when current ≥ latest; `forced` when current < minimum; otherwise `optional`.
- Runtime compatibility is exact string equality; empty values raise.
- `next_build` increments a non-negative integer; booleans rejected.

## Tests check

Parsing and rejects, numeric comparison (1.2.3 < 1.10.0), the support boundary, all three update kinds, runtime equality, and build increment.

:::checklist
- The build number is monotonic and generated in CI.
- The forced-update screen explains why and links to the store.
- An OTA update targets the runtime version of the installed binary.
:::
