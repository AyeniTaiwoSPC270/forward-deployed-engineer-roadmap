# FDE-330 · Answer Key

## `Q1` (8 × 1.25)

1. It maps declared resources to real infrastructure IDs. Deleting it orphans every resource — Terraform no longer knows they exist and would try to create duplicates.
2. Desired state (config + variables) against current state and the real infrastructure (refresh).
3. Preventing two applies from mutating the same state concurrently, which corrupts it. Without it, two applies can interleave and produce a state that matches neither.
4. `for_each` (keyed map) — removing an element removes only that resource. With `count`, removing a middle element shifts every subsequent index and recreates resources.
5. Real infrastructure differing from declared/state — changed by hand or by another tool. Detect with `terraform plan` (or `terraform plan -detailed-exitcode` on a schedule).
6. Reuse and testability; a module that reads global state is not portable and cannot be planned for two environments.
7. It brings an existing real resource under management. It does not generate the config — you write that yourself.
8. It removes the human review of the plan, so a destructive change is applied silently.

## `Q2` (8 × 1.25)

1. Counter: monotonic total. Gauge: a value that goes up and down. Histogram: distribution in buckets, from which percentiles are computed.
2. A small number of very slow requests disappears in the average; users experience the tail.
3. A trace is the whole request path across services; a span is one timed operation inside it.
4. To tie log lines and spans from one request together. Generate it at the edge (the first entry point) and propagate it downstream.
5. Symptoms are what the user feels ("error rate > 2%"). Causes are internals ("CPU 80%"). CPU can be at 80% with no user impact; a 2% error rate is always a user problem.
6. Too many distinct label values (user IDs, request IDs) explode the index and cost; aggregate or use logs for the per-request detail.
7. Logs — what happened, exactly. Metrics — how much/how many, over time. Traces — where the time went.
8. An SLI (a measurable ratio), a target (e.g. 99% over 28 days), and a window (the measurement period) — plus an error budget.

---

## `E1` (20)

1. **(8)** Must name the resource (`aws_instance.app` will be replaced), the action (`-/+` destroy then create), the consequence (downtime, lost instance-local data, changed IP), and ideally the trigger (a changed `user_data`/`ami` forcing replacement).
2. **(6)** 2 per panel: a panel with no question behind it, and one where mean latency hides p95/p99 — must say *what* it hides.
3. **(6)** 3 for a symptom-based metric and threshold, 2 for the window, 1 for an actionable first step.

**Total 20.** Below 14 → redo `A1` evidence section and revisit SRE ch. 4–5.
