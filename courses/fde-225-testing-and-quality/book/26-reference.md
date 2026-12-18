# Checklists and glossary

> The test suite is a product. These are its acceptance criteria.

## The pre-merge checklist

Run this before you ask for review, on every change that touches behaviour.

:::checklist
- Every new branch has at least one test for each side.
- Every test name is a sentence: subject, condition, expected outcome.
- Every failing assertion prints expected and actual without extra prints.
- No test reads the clock, random, the network, or a fixed path.
- No test depends on another test having run first; the file passes alone.
- No mock of a third-party SDK; adapters are faked instead.
- Every exception test names the type, and the message where it is a contract.
- Money is asserted in integer cents; floats use a tolerance.
- New integration seams have one test against the real dependency.
- The fast layer still runs in under a minute.
:::

## The suite review checklist

Run this monthly, or before you tell a client the code is tested.

:::resources
WATCH | Checklists and glossary — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+checklists+glossary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Branch coverage read in the last month, uncovered lines triaged.
- Mutation testing run on the highest-risk module; survivors explained.
- Flake rate measured; top offenders named and owned.
- Quarantine list reviewed; nothing older than a month.
- No test exists only to raise a percentage.
- Pipeline artifacts are enough to diagnose a failure without local reproduction.
- One end-to-end test per critical journey, and no more.
- Every migration tested against a database with data.
:::

## The failure triage tree

When a test goes red, answer in order:

1. **Does it fail alone?** No → order or shared state. Isolate and fix the contaminating test.
2. **Does it fail every time?** No → flake. Chapter 9 taxonomy, reproduce with `--count`.
3. **Does the failure message name the behaviour?** No → rewrite the assertion first; you cannot fix what you cannot read.
4. **Is the expected value right?** Check against the requirement, not against the implementation. If the test computed its expectation with the same code, it proved nothing.
5. **Then** fix the code.
6. If the requirement genuinely changed, delete the test in the same commit and say so in the message.

Never: change the assertion until green, add a retry, skip with a bare `@pytest.mark.skip`, or delete without a replacement claim.

## Commands worth memorising

:::terminal
$ pytest -q                                  # whole suite, quiet
$ pytest -q tests/unit -x                    # stop at first failure
$ pytest -q -k "refund and not slow"         # select by name
$ pytest -q --lf                             # last failed only
$ pytest -q --count=100 tests/test_queue.py  # repeat to expose a flake
$ pytest -q -p randomly --randomly-seed=1234 # replay an order
$ pytest -q -n auto                          # parallel workers
$ pytest --cov=src --cov-branch --cov-report=html
$ mutmut run --paths-to-mutate src/pricing
$ diff-cover coverage.xml --fail-under=80
:::

## Glossary

**Arrange–act–assert** — the three-part test body: build the world, do the one thing, check the consequence.

**Branch coverage** — the fraction of conditional branches where both outcomes executed at least once.

**Contract test** — a test written by a consumer that the provider runs, pinning the shape both sides agreed to.

**Double** — any substitute for a real collaborator: stub, spy, fake, or mock.

**Equivalent mutant** — a mutation that does not change program behaviour, and so cannot be killed.

**Fake** — a working but simplified implementation, e.g. an in-memory repository.

**Flake rate** — the share of test runs that fail and then pass on retry.

**Fixture** — named, composable setup provided to a test, with optional teardown.

**Humble object** — a pattern that pushes untestable detail (I/O, framework) to the edge and keeps logic in a pure core.

**Integration test** — a test that exercises a real seam: database, HTTP, filesystem, queue.

**Mock** — a double with pre-set expectations that fails if interactions differ.

**Mutation score** — the fraction of deliberate code faults that the suite detects.

**Property test** — a test that asserts an invariant over generated inputs, shrinking failures to a minimal example.

**Smoke test** — the smallest test proving a journey is wired end to end.

**Spy** — a double that records calls so the test can assert on them afterwards.

**Stub** — a double that returns canned values and nothing else.

**Test pyramid** — the default distribution: many fast low-scope tests, few slow high-scope ones.

**Test trophy** — an alternative distribution weighting integration tests above unit tests, popular for web apps.

**Tautological test** — a test whose expected value is computed by the code under test; it cannot fail.

## What comes next

You now have the vocabulary to judge a suite, which is the entry ticket to reviewing other people's work — the subject of the next course. The two habits worth carrying forward: when you see a green build, ask what it measured; and when you see a red one, read it before you re-run it.

:::newpage

*End of FDE-225. The labs are in `labs/`, the exam in `exams/`.*
:::
