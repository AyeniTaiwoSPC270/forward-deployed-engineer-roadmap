# Mutation testing

> Coverage asks whether the test ran the code. Mutation testing asks whether the test would notice if the code were wrong.

The idea is almost embarrassingly direct. Take the source. Introduce one small fault — flip a `<` to `<=`, delete a `return`, change `+` to `-`, replace a constant with `0`. Run the test suite. If the suite fails, the fault was *killed*: your tests noticed. If the suite still passes, the fault *survived*: you have code that can be broken without any test complaining, whatever coverage says.

The percentage of faults killed is the mutation score. It is the closest thing to a direct measurement of test strength that exists, and it is expensive enough that you use it deliberately.

## The mutant operators

You do not write the faults; the tool does. The common operators, and what they simulate:

- **Comparison** — `<` becomes `<=`, `==` becomes `!=`. Catches missing boundary tests.
- **Arithmetic** — `+` becomes `-`, `*` becomes `/`. Catches tests that only check shape, not value.
- **Boolean** — `and` becomes `or`, `not` removed. Catches untested combinations.
- **Constants** — `100` becomes `101` or `0`; `""` becomes `"mutant"`. Catches tests that ignore the value.
- **Return values** — `return x` becomes `return None`. Catches tests that call without asserting.
- **Statement deletion** — a line is removed entirely. Catches the side effect nobody checks: the audit log, the cache invalidation.

A surviving mutant is a precise, actionable statement: *this line can change and your suite will not care.*

:::figure ""

```
source          if total > limit:  reject()
mutant          if total >= limit: reject()
tests           test_total_over_limit_rejected      PASS  (equal case untested)
                test_total_under_limit_accepted     PASS
                → mutant SURVIVES: boundary untested
```

:::

## Reading the score

A mutation score of 65% means a third of the deliberate faults went unnoticed. That sounds bad, and often is. But the number is not comparable across projects, and a target like "80% mutation score" is as gameable as a coverage target if you chase it blindly. Use it to find weak spots, not to win a league.

Two adjustments before you panic at a low score:

**Equivalent mutants.** Some faults do not change behaviour. Changing a logging string, or `i += 1` to `i = i + 1`, produces a mutant no test can kill because the program is identical. Tools cannot always detect these; experienced readers learn to ignore them. Budget roughly 5–15% of survivors as equivalent.

**Trivial survivors.** Mutants in configuration, `__repr__`, or generated code are noise. Restrict mutation to the modules that contain logic.

## The cost, and how to make it affordable

Mutation testing is slow by construction: *n* mutants times the suite runtime. A thousand-line module with three hundred mutants and a ten-second suite is fifty minutes. That does not go in the pre-commit hook.

Three practical strategies:

**Scope to the diff.** Mutate only files changed in the PR, and only lines that changed. A typical PR touches two files and produces forty mutants: a few minutes in CI, one comment on the PR listing survivors. This is how most teams actually use it.

**Scope to the risky module.** Money, permissions, scheduling, and state machines — the code where a silent fault costs the most. Run full mutation there nightly.

**Raise the speed of the suite first.** Mutation testing punishes a slow suite ruthlessly. If the unit layer runs in four seconds instead of forty, everything downstream gets ten times cheaper.

:::box warning "Do not gate on the score until the suite is fast"

Teams that gate on mutation score before fixing suite speed end up disabling the gate. The order is: fast unit layer, then diff-scoped mutation, then a threshold on the diff, then (maybe) a repo-wide floor. Skipping steps wastes the tool.

:::

## A workflow that finds real bugs

1. Run mutation testing on one module — the one that has caused the most incidents.
2. Sort survivors by operator: constant mutants and comparison mutants first, they usually point at missing boundary tests.
3. For each survivor, ask: is this fault possible in reality? If yes, write the test that kills it.
4. If not (equivalent), ignore it and move on.
5. Re-run. Note the score. Do not chase 100%.

The third step is where the value is. A surviving constant mutant often reveals a test that asserts `result is not None` where it should assert `result == 4200`.

:::practice "Run it on one file"

Install `mutmut` (`pip install mutmut`). Pick a single module with a few branches. Configure it to mutate only that file. Run it. Read every survivor and write down, in one sentence each, why the test suite did not notice. You should find at least one missing boundary test in the first ten minutes.

:::

## What mutation testing does not do

It does not check that your tests assert the *right* behaviour — only that they assert *some* behaviour that changes when the code does. A test that asserts the wrong thing consistently will kill mutants of the wrong thing. Mutation testing raises the floor; only thinking raises the ceiling.

It also does not replace coverage. Coverage tells you where you have not looked; mutation tells you where looking did not help. Use both, in that order.

:::checklist
- Can you name the module where a silent fault would cost the most, and its mutation score?
- Is mutation scoped to the diff in CI, so it finishes in minutes?
- Do you distinguish equivalent mutants from missing tests, or do you treat all survivors as failures?
- Have you written at least one test because a mutant survived?
:::

:::resources
WATCH | "Mutation testing" — a practical demo with mutmut | https://www.youtube.com/results?search_query=mutation+testing+python+mutmut+demo | 25 minutes; follow along on your own repo
READ | mutmut documentation | https://mutmut.readthedocs.io/ | note `--paths-to-mutate` and `--runner`
READ | "Mutation Testing" — Pitest concepts, language-agnostic | https://pitest.org/quickstart/mutators/ | the list of operators is the clearest explanation anywhere
:::
