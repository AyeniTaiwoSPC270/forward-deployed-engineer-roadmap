# How this lab manual works

## What you are building

Five standard-library Python modules that turn design claims into arithmetic you can check.

- **Lab 1 — Capacity.** Peak QPS, Little's law, storage, queueing latency, instances.
- **Lab 2 — Contracts.** Error responses, opaque cursors, pagination, idempotency.
- **Lab 3 — Consistency.** Tiers per data type, freshness checks, monotonic reads, replica choice.
- **Lab 4 — Resilience.** Retryable failures, jittered backoff, circuit breaker.
- **Lab 5 — SLOs.** Error budgets, burn rate, alert levels.

87 hidden tests. No dependencies.

## The rules

1. **Fixed interface.** Use the exact names in each `lab.md`.
2. **Validate at the boundary.** `ValueError` naming the argument; booleans are not numbers.
3. **State the unit.** A number without units does not pass review.
4. **No third-party libraries.** `math`, `time`, `base64`, `json` are enough.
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
| Written design | 25% | A two-page design with requirements, estimates, API, data model, failures |
| Design review | 15% | 20 minutes defending your decisions to a peer |
| Decision record | 10% | One page: context, options, choice, consequence, revisit trigger |
| Public artefact | 10% | The design and its arithmetic published |

## What "done" looks like

- Tests green.
- Every number has units and an assumption beside it.
- Each data type has a consistency tier and a stated stale window.
- Each dependency has a timeout, a retry policy, and a user-visible failure.
- Someone else can read the design and find the first bottleneck without asking you.
