# How this lab manual works

## What you are building

Seven standard-library Python modules for the parts of infrastructure work that can be checked without a cloud account.

- **Lab 1 — Permissions.** Mode strings, umask, the access check, path containment.
- **Lab 2 — Log triage.** Two log formats, counts, ratios, the window before an incident.
- **Lab 3 — Network math.** Masks, networks, containment, overlap, longest-prefix routing.
- **Lab 4 — Probes.** curl timing, failure stages, retryable statuses, backoff, SLO check.
- **Lab 5 — Policy.** Wildcards, deny-wins evaluation, explanations, risk flags.
- **Lab 6 — Retention.** Growth, rotation, RPO, chain validation, restore selection.
- **Lab 7 — Timeline.** Normalise, merge, gaps, changes before the incident.

185 hidden tests. No network, no cloud credentials, no third-party libraries.

## The rules

1. **Fixed interface.** Use the exact names in each `lab.md`.
2. **Validate at the boundary.** `ValueError` naming the argument; booleans are not numbers.
3. **Deterministic.** No clocks, no randomness, no `time.time()` in the modules.
4. **UTC everywhere.** A naive datetime is an error, not a guess.
5. **Build in `solution/`, copy to `submission/`.** Do not edit the tests.

## Running

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | Evidence |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% passes |
| Host map | 20% | A real Linux host mapped with the seven read-only commands and a drawing |
| Incident drill | 20% | One of the five classic outages caused and fixed, with a timeline |
| Runbook | 10% | One service, tested by someone who did not write it |
| Cost finding | 10% | Idle resources found and priced, with a risk statement |

## What "done" looks like

- Tests green.
- You can map an unfamiliar host in under fifteen minutes, with evidence.
- Every claim in your incident report has a command and an output behind it.
- Your runbook was followed by someone else without help.
- Nothing you changed is still temporary.
