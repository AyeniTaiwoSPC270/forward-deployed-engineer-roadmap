# How this lab manual works

## What you are building

Four stdlib Python modules that make discovery evidence-based.

- **Lab 1 — Interview coding.** Themes counted per participant, patterns, unexpected signals, quotes.
- **Lab 2 — Experiments.** Sample size, z-test, decision, peek check.
- **Lab 3 — Prioritisation.** RICE, ranking, MoSCoW with capacity, cost of delay.
- **Lab 4 — Stories.** Story spine, Given/When/Then validation, edge coverage, readiness.

61 hidden tests. No dependencies.

## The rules

1. **Fixed interface.** Exact names and signatures from each `lab.md`.
2. **Validate at the boundary.** `ValueError` naming the argument.
3. **No silent coercion.** A theme outside the set raises; a count outside the sample raises.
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
| Discovery pack | 25% | Problem statement, 8 interviews, coded themes, 3 assumptions, 1 experiment |
| Prioritisation memo | 15% | 8 items scored, weights agreed, 2 rejections written |
| Story set | 10% | 5 stories with criteria and all six edges |
| Public artefact | 10% | One discovery artefact published, anonymised |

## What "done" looks like

- Tests green.
- The problem statement has a cost with a source.
- At least one assumption was proven wrong and the decision changed.
- The top-priority item has a RICE score you can defend line by line.
- A story has an offline and a permission-denied criterion.
