# How this lab manual works

## What you are building

Three stdlib Python modules for the parts of AI-assisted work that can be checked.

- **Lab 1 — Prompt contracts.** Variables, rendering, lint, injection scan.
- **Lab 2 — Evals.** Accuracy overall and per category, release gate, refusal rate, confusion matrix.
- **Lab 3 — Context budget.** Token estimates, dedupe, priority packing, line-boundary chunking.

43 hidden tests. No model API required, no network.

## The rules

1. **Fixed interface.** Exact names from each `lab.md`.
2. **Validate at the boundary.** `ValueError` naming the argument.
3. **Deterministic.** No clocks, randomness, or model calls in the modules.
4. **Build in `solution/`, copy to `submission/`.** Do not edit the tests.

## Running

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | Evidence |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% passes |
| Verified change | 25% | A real task specified, generated, tested, reviewed, with the prompt and diff |
| Eval report | 15% | 30 cases, accuracy by category, baseline, gate |
| Review record | 10% | A generated diff reviewed with findings and fixes |
| Public artefact | 10% | The eval set or prompt library published |

## What "done" looks like

- Tests green.
- Every generated line in your project was read and can be defended.
- The eval has a baseline and a threshold, and a prompt change was rejected by it at least once.
- No secret or customer record ever entered a prompt.
- The instruction file is current and under a page.
