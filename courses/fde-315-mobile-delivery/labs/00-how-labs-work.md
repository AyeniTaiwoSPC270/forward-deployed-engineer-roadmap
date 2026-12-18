# How this lab manual works

## What you are building

Five standard-library Python modules that implement the mobile logic most likely to fail on a real device. The React Native screens are your project work; these modules are the parts you can test without an emulator.

- **Lab 1 — Deep links.** Parse, match, build, and fall back safely.
- **Lab 2 — Outbox.** Durable writes, idempotency keys, ordered drain, dead letters.
- **Lab 3 — Push payloads.** Validation, routing, channels, collapse keys.
- **Lab 4 — Version gate.** Semver comparison, forced/optional update, runtime compatibility.
- **Lab 5 — Images.** Variant selection and a bounded LRU cache.

86 hidden tests across the five. All offline, all deterministic.

## The rules

1. **Fixed interface.** Use the exact names and signatures in each `lab.md`.
2. **Validate at the boundary.** Bad input raises `ValueError` naming the argument; booleans are not numbers.
3. **No device required.** These modules are pure logic. The device work is in the project and the manual drills.
4. **No third-party libraries.** `urllib`, `copy`, `collections` are enough.
5. **Do not edit the tests.** Build in `solution/`, copy to `submission/`.

## Running

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | Evidence |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% passes |
| Device drill | 25% | Airplane mode, kill during sync, cold-start deep link, push tap — with notes |
| Performance report | 15% | 1,000-row list on a throttled mid-range device, before/after |
| Release runbook | 10% | Version bump, build, internal release, rollback |
| Public artefact | 10% | One module published with a README |

## What "done" looks like

- Tests green.
- The primary task completes offline and syncs exactly once.
- A cold-start deep link and a terminated-app push both land correctly.
- You have measured jank on a throttled device, not a simulator.
- The client's engineer has built and installed a preview without you.
