# How this lab manual works

## What you are building

Five small Python modules, one per block of the book. No frameworks, no notebooks, no NumPy. The point is that you can compute each result by hand and then make the machine agree, so that when a library gives you a number in Term 5 you know what it did.

- **Lab 1 — Probability.** The rules, Bayes, counting, expectation.
- **Lab 2 — Distributions.** Binomial, Poisson, normal, and a dispersion check.
- **Lab 3 — Estimation.** Standard errors, confidence intervals, Wilson, bootstrap.
- **Lab 4 — Linear algebra.** Vectors, matrices, inverse, 2×2 systems.
- **Lab 5 — Regression.** Least squares, R², normal equations, gradient descent.

132 hidden tests across the five. All standard library, all deterministic, all run offline.

## The rules

1. **The interface is fixed.** Each `lab.md` lists the exact function names and signatures. The hidden tests import your module and call those names. A function with the right behaviour and the wrong name scores zero.
2. **Validate at the boundary.** Every lab requires `ValueError` for bad input, with a message naming the argument. Booleans are not numbers: `True` must be rejected wherever a number is expected.
3. **Hand calculation first.** Before you run the tests, work the worked example in the lab by hand and write the number down. Then run the code. If they disagree, one of you is wrong and it is usually the code.
4. **Determinism.** The bootstrap takes a seed. The tests run twice and expect the same interval. Do not use global `random`.
5. **No copying a library.** `statistics.NormalDist` is allowed only where the lab says so; NumPy and SciPy are not available. The constraint is the lesson.

## Running the tests

From inside a lab directory:

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

`submission/` is what the marker runs. Build in `solution/`, copy across, and never edit the tests.

## Marking

| Component | Weight | What earns the marks |
|---|---|---|
| Hidden tests | 40% | All tests green is full marks; 70% of tests is the pass line |
| Written solutions | 25% | The hand calculations and short proofs in the lab notebook |
| Oral defence | 15% | You can derive one result on a whiteboard without notes |
| Code review | 10% | Naming, validation, no dead code, no clever tricks |
| Public artefact | 10% | One lab published as a clean module with a README |

A lab that passes the tests but cannot explain why the formula is correct is capped at 60.

## What "done" looks like

- Tests green.
- Your hand calculation for the worked example is in your notebook, dated.
- You can state the assumption behind each formula and what happens when it fails.
- You can point to one place where the obvious implementation would have been wrong.
