# A strategy, not a pile of tests

> A test suite is a budget allocation. You have finite time, finite CI minutes and finite patience, and the strategy is the argument for why this allocation is the right one.

## Start from risk

Not every part of a system deserves the same coverage. Rank the system by:

**Impact** if it fails: money, safety, data loss, customer trust.

**Likelihood** of failing: complexity, change frequency, number of dependencies, history of incidents.

**Detectability** if it fails: does a monitor catch it, or does a customer?

The product of the first two, discounted by the third, is where the testing effort goes. A payment path with weekly changes and no monitor gets everything. A stable date formatter with a unit test gets nothing more.

```python
def priority(impact, likelihood, detectability):
    # impact and likelihood 1-5, detectability 1 (easy) to 5 (invisible)
    return impact * likelihood * detectability
```

The arithmetic is crude and the conversation it forces is the point. Teams that rank their modules discover they have been polishing the easy parts.

## The four questions a strategy answers

1. **What must never break?** The handful of paths that get E2E and monitoring.
2. **What changes most?** The modules that get fast unit tests and contract tests.
3. **What is expensive to test?** The parts where you invest in testability (seams, fakes) rather than tests.
4. **What do we accept as untested?** Written down, with a reason and a monitoring substitute.

The fourth is the one teams avoid. A strategy without an explicit accepted risk is a wish, not a plan.

## Test doubles: the policy

Mocking is a design decision, not a convenience. A policy that works:

**Mock at process boundaries only**: HTTP clients, queues, clocks, file systems, third-party APIs. Never mock your own domain objects.

**Use fakes over mocks for anything with behaviour**: an in-memory repository, a fake queue. Fakes test more and couple less.

**Never assert on call sequences** unless the sequence is the contract. `assert_called_once_with` is usually a test of implementation, and it breaks on every refactor.

**One integration test per mocked boundary** that exercises the real thing, so the fake cannot drift.

The last rule is what keeps a mocked suite honest. Without it, you have tested that your code calls a function the way you believe the function works.

## Coverage as a diagnostic, not a target

Coverage tells you which lines ran. It does not tell you whether the assertions were meaningful, and it is trivially gamed by executing code without checking anything.

Useful ways to use it:

**Find untested hot spots**: cross coverage with change frequency and incident history.

**Find dead code**: lines never covered in a mature suite are candidates for deletion.

**As a floor, not a goal**: 60% on new code, with an explicit exemption mechanism, prevents a decline without rewarding assertion-free tests.

Useless ways: a target of 100%, a gate that blocks a PR for 0.2%, a dashboard ranking teams.

Mutation testing is the honest version: it measures whether the assertions would notice a change. Use it on the critical modules, not the whole codebase — it is slow.

## The suite's own health

Three numbers to track monthly:

**Runtime** of the PR suite. Above ten minutes, developers stop running it locally and the feedback loop breaks.

**Flake rate**: failures that pass on retry. Above 1%, trust collapses.

**Change failure rate**: how often a merged PR causes a revert or a hotfix. This is the outcome metric; the others are leading indicators.

If the suite takes 40 minutes and 5% of runs fail for unrelated reasons, the strategy has already failed regardless of coverage. Fix that before adding tests.

## Making the business case

A test suite is an insurance policy with a premium (writing time, CI cost, maintenance) and a payout (fewer incidents, faster changes). The argument that lands with a client:

- Incidents per quarter, and their cost in hours and reputation.
- The share attributable to regressions in previously working code.
- The cost of the tests that would have caught them.
- The change in deployment frequency after the suite existed.

Numbers, not principles. "We shipped 3× more often with half the rollbacks" is a strategy argument. "Testing is important" is not.

## The strategy document

One page, five sections.

**Scope**: the systems covered, and the ones explicitly not.

**Risk ranking**: the top five paths and why.

**Layers**: what is tested at which layer, and the rule for promoting a test upward.

**Gates**: what blocks a merge, what blocks a deploy, what is advisory.

**Accepted risks**: what is untested, why, and what monitoring substitutes.

Review it twice a year, or after an incident that the strategy should have prevented. An incident review that ends with "add a test" without asking why the strategy missed it will produce the same incident again.

## Anti-patterns

**The coverage target.** Produces assertion-free tests and resentment.

**The 4-hour suite.** Nobody runs it; it becomes a nightly ritual that everyone ignores.

**The retry culture.** Failures are re-run until green; the suite stops being evidence.

**Testing the framework.** Asserting that the ORM saves a row, that the router routes. Tests of other people's code.

**The shared staging environment.** Tests interfere, failures are unattributable, and the environment drifts from production.

**Tests written after the incident, never before the feature.** A suite that only grows reactively never covers the next risk.

## A worked allocation

A small SaaS with 40k lines, 3 services, 6 developers, 15 deploys a week.

- **Unit** (fast, dense logic): pricing, permissions, parsing, 1,200 tests, 90 seconds.
- **Integration** (real database, two services): repositories, API handlers, queue consumers, 180 tests, 4 minutes.
- **Contract**: 6 consumer-provider pairs, 30 tests, 40 seconds.
- **E2E**: login, signup, checkout, invite, 8 tests, 6 minutes, parallelised to 2.
- **Performance**: nightly, 1 scenario, 20 minutes.
- **Security**: dependency and secret scans on every push, authorisation matrix, 60 tests.

Merge gate: unit + integration + contract + E2E smoke (3 tests), under 8 minutes. Full E2E on main. Strategy reviewed after each incident.

That is a real allocation, with numbers, that someone could argue with. Which is what a strategy is for.

:::practice "Write your strategy"
1. List the five paths in a system you know that must never break.
2. Rank the top ten modules by impact × likelihood × detectability.
3. Map current tests onto the ranking. Where is the mismatch?
4. Write the mocking policy in four bullet points.
5. Set the merge gate and measure the PR suite runtime.
6. Write the accepted-risks section, including the monitoring substitute for each.
:::

:::resources
WATCH | A strategy, not a pile of tests — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+strategy+pile+tests | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The strategy names what is deliberately untested and why.
- Effort follows impact × likelihood, not convenience.
- The PR suite is under ten minutes and the flake rate is measured.
:::
