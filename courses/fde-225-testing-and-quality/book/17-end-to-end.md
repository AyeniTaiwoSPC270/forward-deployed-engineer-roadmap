# End-to-end: few, slow, and worth it

> An end-to-end test proves the system works as a system. It is also slow, flaky, and expensive, which is why the correct number of them is small and their selection is the whole skill.

## What only an E2E test can catch

Unit and integration tests verify components against their own contracts. E2E verifies the wiring:

- routing and authentication actually configured
- the migration applied in the deployed environment
- the environment variables the service needs
- CORS, cookies, redirects, TLS
- the queue consumer is running and subscribed
- the feature flag is set for the right cohort

These are configuration and wiring failures, and they are disproportionately common in deployment. They are also invisible to every faster test.

## The pyramid, adjusted

The classic pyramid says many unit, some integration, few E2E. That is roughly right, with two corrections.

**The middle is heavier than the pyramid suggests.** Integration tests — real database, real HTTP between two services, real queue — catch most wiring bugs at a fraction of E2E cost. Invest there first.

**The base is not "unit tests for everything".** A unit test on a trivial getter costs maintenance and finds nothing. The base is unit tests where logic is dense.

A practical distribution for a service: 60% unit, 30% integration, 10% E2E. The percentages matter less than the rule: **every E2E test must justify why a cheaper test cannot cover it.** Write that reason in a comment above the test.

## Choosing the critical paths

Five criteria for promotion to E2E.

1. **Revenue or safety**: login, checkout, the main create/read flow, anything that pages someone.
2. **Crosses three or more components**: browser, API, database, queue.
3. **Has broken in production before.** The best predictor of a regression is a prior regression.
4. **Cannot be verified by a contract test**: browser rendering, redirects, cookies.
5. **Is a contract with an external system you do not control**: payment provider, SSO.

Five to fifteen tests for a typical product. If you have two hundred, they are mostly integration tests wearing a browser, and they will be quarantined within a quarter.

## Making them survive

E2E tests fail for reasons unrelated to the product: a slow animation, a network blip, a shared test account, a fixed date. Four defences.

**Deterministic data.** Each run creates its own user with a unique email and cleans up. Never rely on a shared seeded account; parallel runs will collide.

**Stable selectors.** `data-testid` attributes, not CSS classes or text that marketing will change.

```python
page.get_by_test_id("checkout-submit").click()
page.get_by_test_id("order-total").wait_for()
```

**No arbitrary sleeps.** Wait for a condition — an element, a network response, a state — not for 2 seconds. Every `sleep` is both too slow and too fast.

**Control time and randomness.** Freeze the clock at the API, seed the data, stub the third party. An E2E test that calls a real payment sandbox will fail when the sandbox does.

## Debugging a failure

When an E2E test fails in CI and passes locally, the artefact is everything. Capture on failure:

- a screenshot
- the browser console log
- the network log (HAR)
- the server logs for the request ID
- a trace file if the framework supports it

```python
@pytest.fixture
def page(browser, request):
    ctx = browser.new_context()
    p = ctx.new_page()
    yield p
    if request.node.rep_call.failed:
        p.screenshot(path=f"artifacts/{request.node.name}.png")
        (request.node.name + ".console.log").write_text("\n".join(logs))
    ctx.close()
```

Without artefacts, the failure is unreproducible and the team's response is a retry, which is how flaky suites are born. With them, most failures are diagnosed in minutes.

## Retries: the honest position

Retrying a flaky E2E test is a painkiller. It is acceptable only with a hard constraint: **the flake is recorded, and the retry count is visible.** A suite with 5% retries and no record is a suite that has stopped measuring anything.

Better: quarantine. A test that fails intermittently moves to a quarantine job that runs on a schedule and does not block merges, with an owner and a deadline. The main suite stays trustworthy, and the flake is not forgotten.

## E2E in CI without the cost

Techniques that keep the suite fast enough to run on every pull request.

**Parallelise by shard**, with isolated data per shard. Four shards turn 20 minutes into 6.

**Run the smoke subset (3 tests) on every PR, the full suite on merge to main.** The smoke subset covers login and the primary flow.

**Reuse the built artefact** rather than rebuilding per shard.

**Run against an ephemeral environment** created per PR, destroyed after. Shared staging accumulates state and drift.

**Cache browser binaries and dependencies**; the install is often longer than the tests.

## What E2E cannot do

It cannot tell you why something failed, only that it did. It cannot cover the combinatorial space of inputs; that is what unit and property tests are for. It cannot be the primary safety net for business logic. And it cannot run fast enough to be the inner loop.

Use it as the final gate: the thing that says "the assembled system works", run after the fast tests have localised any logic problems.

:::practice "Build a suite of five"
1. List every flow in a product you know. Rank by revenue or safety impact.
2. Choose the top five that cross at least three components.
3. Write one E2E test with `data-testid` selectors and a unique test user.
4. Add failure artefacts: screenshot, console log, server request ID.
5. Introduce a deliberate wiring bug and confirm the test catches it with a readable failure.
6. Measure the runtime; shard it and measure again.
:::

:::resources
WATCH | End-to-end: few, slow, and worth it — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+end+end+few+slow+worth | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Each E2E test has a written reason why a cheaper test cannot cover it.
- Tests create their own data, use stable selectors, and never sleep arbitrarily.
- Failures produce artefacts, and flakes are quarantined with an owner.
:::
