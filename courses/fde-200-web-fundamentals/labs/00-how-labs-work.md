# How this lab manual works

> Eight tools that make the browser's rules executable: render, box, cascade, select, flex, events, cache, audit.

## The shape of a lab

```
lab-05-flex/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  fixtures/         input files the tests and you both use
  submission/       you create this; it is the only thing marked
```

Every lab is a command-line tool with a JSON or file contract, one JSON object on stdout, and documented exit codes. The contract is the specification: read it before writing code, and test the error paths, because half the marks are there.

## The loop

```bash
cd lab-03-cascade
mkdir -p submission
# write submission/cascade.py
python -m pytest tests/ -v
```

Read `lab.md`, not `tests/`, until you can say which acceptance criterion is failing. The tests are the contract; reading them first turns the exercise into transcription.

## The order

| Lab | What you build | What it proves about the browser | Hours |
|---|---|---|---|
| 1 — Render | semantic HTML from JSON, escaped | the document tree and its guarantees | 4 |
| 2 — Box model | occupied widths, margin collapsing | why layout overflows | 4 |
| 3 — Cascade | specificity, tiers, source order | why a rule wins | 4 |
| 4 — Selectors | compounds, descendant and child matching | which rules apply at all | 5 |
| 5 — Flex | grow and shrink distribution | how `flex: 1` becomes pixels | 4 |
| 6 — Events | capture, target, bubble, stop, immediate | why handlers fire in that order | 4 |
| 7 — Cache | fresh, revalidate, fetch | when no request is made | 4 |
| 8 — Audit | a11y rules and contrast | what a review catches first | 6 |

Labs 1–3 are the document and the cascade; 4–5 are matching and layout; 6–8 are behaviour and delivery. Together they are the pipeline from chapter 1, one stage at a time.

## Marking

Each lab is out of 100 by its hidden tests and rubric; pass 70. Labs are 40% of the course mark. Tests check output, exit codes and reported values, never the shape of the code.

Several labs pin exact strings and numbers — `amount-usd`, `444`, `[1,1,0]`, `["root-capture","button","row"]`, 4.54. That precision is deliberate: "roughly right" is the bug class these tools exist to remove.

## What "done" means

1. Tests pass on a clean `submission/`.
2. You can name the browser rule each lab implements, and one real bug it explains.
3. You deleted `submission/` and rebuilt it once from your notes.
4. You know which failures the tests cannot see — visual design, reading order, whether a focus ring is actually visible.
