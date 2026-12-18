# How this lab manual works

> Six tools, each one a piece of mathematics turned into something with a contract, a test suite and an exit code.

## The shape of a lab

```
lab-04-counting/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  fixtures/         input files the tests and you both use
  submission/       you create this; it is the only thing marked
```

Every lab is a command-line tool. It reads a JSON file, writes one JSON object to stdout, and returns a documented exit code. That shape is not arbitrary: a checker that runs in a pipeline, reports machine-readable results, and distinguishes "the claim is false" from "I could not run the check" is the shape of every audit tool you will write at a client.

There is no `starter/`. You have written Python for twelve weeks; the interface is the specification.

## The loop

```bash
cd lab-04-counting
mkdir -p submission
# write submission/counting.py
python -m pytest tests/ -v
```

Read `lab.md` first. Read `tests/` only after you have used the hint ladder twice and can say out loud which acceptance criterion you think is failing. The tests are the contract; reading them before writing is transcription, not engineering.

Copy `solution/` only when your tests are green, or when you have been stuck for an hour. Then diff, and write one sentence on what the reference does differently — usually it is a validation or a refusal, not an algorithm.

## The order

| Lab | What you build | The mathematics it proves you can use | Hours |
|---|---|---|---|
| 1 — Sets | set algebra + an identity checker that finds counterexamples | De Morgan, powerset enumeration, witnesses | 4 |
| 2 — Logic | a parser, truth tables, satisfiability, equivalence | precedence, material implication, quantifiers | 4 |
| 3 — Relations | property classifier, equivalence classes, closures, topological order | union–find, Warshall, Kahn, partial orders | 5 |
| 4 — Counting | permutations, combinations, distributions, inclusion–exclusion | product rule, binomials, lcm corrections, exact integers | 5 |
| 5 — Modular | modpow, inverse, gcd/egcd, CRT, toy RSA | congruences, Bézout, CRT, one-way functions | 5 |
| 6 — Recurrences | master-theorem classification, exact costs, recursion-tree levels | recurrences, logarithms, floors and floating-point tolerance | 5 |

Labs 1 and 2 build checkers — tools whose output is a judgement, with a witness. Labs 3 and 4 build classifiers — tools whose output is a property of a data set. Labs 5 and 6 build calculators — tools whose output is a number that must be exact.

That progression is the course: from "is this claim true?" to "what does this structure imply?" to "what is the number, and why is it that number?".

## Marking

Each lab is marked out of 100 by the hidden tests plus the rubric in its `lab.md`; pass is 70. Labs are 40% of the course mark. Tests check stdout, exit codes and files. They never check the shape of your code, so a different design that meets the contract passes.

Several labs pin exact strings and exact integers — `n^1 log n`, `467`, `2753`, `[[8,8,8], 8, 32]`. That precision is the point. "About n log n" is not a classification, and "close to 467" is not a count.

## What "done" means

1. Tests pass on a clean `submission/` with no extra files.
2. You can state why each identity or theorem used is true, in one sentence, without looking it up.
3. You deleted `submission/` and rebuilt it once from your notes.
4. You can name the classic bug each lab is designed to catch: a counterexample that is never searched for, an operator precedence that is assumed, a closure that stops at one step, a product where an lcm belongs, an inverse that does not exist, a leaf count left out of the total.
