# The shape of a suite

> The right number of end-to-end tests is the smallest number that proves the system is wired together.

Every team eventually draws a triangle. Three bands labelled unit, integration, end-to-end, with "many" at the bottom and "few" at the top. The triangle is useful as a reminder and misleading as a plan, because it describes types of tests rather than the thing you are actually trading: **how much of the system a test exercises against how fast and how specifically it fails.**

## Two axes, not three bands

Every test sits somewhere on two continua.

**Scope** — how much real machinery is inside the test. A pure function: no machinery. A function plus a real SQLite file: some. A browser driving a live server and a real database: a lot.

**Fidelity** — how much of that machinery is genuine rather than substituted. A fake clock has low fidelity and high determinism. A recorded HTTP response has low fidelity and high speed.

The pyramid says "few high-scope, many low-scope". That is a reasonable default because cost grows faster than scope. It is not a law. A JSON-schema validator has a hundred fast tests over real input files and nobody calls it wrong.

:::figure ""

```
        /\        end-to-end     slow · brittle · proves wiring
       /  \       (5–15)         one per critical journey
      /----\
     /      \     integration    medium · real db, real http
    /        \    (30–80)        proves the seams
   /----------\
  /            \  unit           fast · precise · proves logic
 /              \ (200+)         milliseconds each
```

:::

## The question each layer answers

Do not choose a layer by counting. Choose it by asking what question the failure needs to answer.

**"Is the logic right?"** — unit. Pure inputs and outputs, no I/O. Fast enough to run on save. These are the tests you write while designing.

**"Do these two pieces agree?"** — integration. The seam is where bugs live: a serializer that writes `user_id` and a reader that expects `userId`; a migration that renames a column while a query still uses the old name. Mock both sides and the seam is invisible.

**"Does the product work for a person?"** — end-to-end, one per journey that generates revenue or prevents a lawsuit. Sign in, add to cart, pay, see the receipt. Nothing more. Every additional end-to-end test costs minutes per run and, worse, multiplies flake probability.

:::box warning "The inverted pyramid"

The failure mode is a suite where most tests are end-to-end because "that's the real thing". It feels rigorous. It runs in forty minutes, fails for reasons unrelated to the change, and reproduces only on CI. The team responds by disabling tests, then by not trusting any of them. Scope crept up because each individual test was easier to justify.

:::

## What a unit test may not do

If a test touches the filesystem, the network, the clock, or a random number generator, it is not a unit test no matter what folder it lives in. It may still be a good test. It is just not the fast layer, and it should not be counted as one when you decide whether the fast layer is fast enough.

The practical rule from the previous course: **a unit test must be able to run ten thousand times in a row, in random order, on an airplane, and give the same answer.** If it cannot, it belongs one layer up.

## Contract tests: the seam that pays for itself

When two services or two teams share a shape, neither side's unit tests can catch a disagreement. A consumer-driven contract test does: the consumer writes down what it needs — fields, types, status codes — and the provider runs that expectation against its real output in its own pipeline.

This is worth naming because it is the only test that survives an organisational boundary. When the provider team refactors, their tests pass, the consumer's tests pass with mocks, and production breaks. The contract test is the one that goes red in the right place.

:::practice "Map your own suite"

Take the last project you built and list every test file. For each, write one of: logic, seam, journey. Count them. Most beginners find the list is 90% journey or 90% logic and no seams. The missing band is where your next bug will be.

:::

## Cost is not just runtime

Four costs, and only the first is visible in CI:

1. **Runtime.** Minutes per run, multiplied by runs per day, per developer.
2. **Flake surface.** Every external dependency adds a way to fail for the wrong reason. An end-to-end test with a browser, a server, a database, and a queue has four.
3. **Coupling.** A test that knows about internal structure must be edited whenever that structure changes, even when behaviour is identical.
4. **Ownership.** Someone must fix it at 2 a.m. A test nobody owns is worse than no test: it is a false negative generator.

The pyramid is really a statement about these four costs growing with scope. When you break the pyramid deliberately — say, a large suite of schema tests — you are claiming the costs are low for that particular case. Sometimes you are right. Say why in the PR.

## A default that works

For an application of the size you are building in this programme:

- **Unit tests for every branch of pure logic**, including the ugly ones. If a function has an `if`, it has a test for each side.
- **One integration test per seam**: database access, HTTP client, file parsing, auth.
- **One end-to-end test per journey a client would notice**, and no more. If the journey breaks, you want to know; if it is slow, you want few of them.
- **A contract test wherever two teams share a schema.**

That is a shape, not a quota. The numbers follow from the code, not the other way round.

:::resources
WATCH | The shape of a suite — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+shape+suite | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Can every test in your fast layer run offline, in any order, ten thousand times?
- Does each seam in the system have at least one test that uses the real thing on both sides?
- Is there an end-to-end test for each journey whose failure a client would call an outage?
- Can you name one test you could delete today without losing any information?
:::
