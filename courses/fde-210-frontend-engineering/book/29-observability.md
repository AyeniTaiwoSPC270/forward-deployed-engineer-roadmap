# Knowing what the frontend is doing

> A backend engineer sees logs and metrics. A frontend engineer ships a bundle to a million devices and hears nothing until someone complains. Observability is how you close that gap.

## What to collect

Four streams, and each answers a different question.

**Errors**: what broke, for whom, on which release. Every uncaught exception, every failed request that the user saw.

**Performance**: LCP, INP, CLS, and slow API calls, segmented by device and route.

**Behaviour**: which flows complete, where people abandon, which feature is used. Product analytics, with a strict event schema.

**Release health**: errors and vitals per deploy, so a bad release is attributable within minutes.

The mistake is collecting everything. Each stream has a cost in bundle size, privacy, and attention. Pick the questions you will actually ask.

## Error reporting that is usable

```ts
Sentry.init({
  dsn: import.meta.env.VITE_SENTRY_DSN,
  release: import.meta.env.VITE_RELEASE,
  environment: import.meta.env.MODE,
  tracesSampleRate: 0.1,
  ignoreErrors: [/ResizeObserver loop/, /Failed to fetch/],
  beforeSend(event) { scrubPii(event); return event; },
});
```

Five settings that matter:

**Release** ties an error to the deploy, so "when did this start" is a query.

**Environment** separates staging noise from production.

**Ignore list** for the errors that are not yours: browser extension noise, `ResizeObserver` loops, cancelled requests. Without it, real errors drown.

**PII scrubbing** before send: emails, tokens, and query strings in URLs. A crash reporter is not a place for customer data.

**Source maps uploaded per release**, or every stack is minified noise.

## Context: the tag that makes it actionable

An error without context is a stack trace; with context it is a bug report.

```ts
Sentry.setUser({ id: hashedId });                 // not email
Sentry.setTag("route", location.pathname);
Sentry.setContext("order", { id, status, itemCount });
Sentry.addBreadcrumb({ category: "ui", message: "clicked Export", level: "info" });
```

Breadcrumbs are the underrated part: the last twenty actions before the error explain it.

**Never** send the whole state object. Send the identifiers and the shape.

## Logging failures the user saw

A request that failed and was handled still matters.

```ts
function reportRequestFailure(res: Response, url: string) {
  if (res.status >= 500) captureMessage("api_5xx", { extra: { url, status: res.status, requestId: res.headers.get("x-request-id") } });
}
```

The `requestId` links to the backend's logs, which turns "the save failed" into a specific server trace.

## Analytics with a schema

Untyped `track("clicked")` calls produce a warehouse of strings nobody can query.

```ts
type EventMap = {
  order_created: { totalCents: number; itemCount: number };
  filter_applied: { field: string; value: string };
  export_started: { format: "csv" | "xlsx"; rowCount: number };
};

export function track<K extends keyof EventMap>(name: K, props: EventMap[K]) { ... }
```

Rules: **one namespace per feature**, **no PII in properties**, **no free-text values** (they explode cardinality), and **a version on the schema** so a rename does not silently break a dashboard.

## Funnels and abandonment

The useful analysis is a funnel: start, complete, and the drop between.

```
/form/new  opened 1,000
/form/new  submitted 620
/form/new  succeeded 598
```

22 failures after submit is an error-handling bug, not a conversion problem. That distinction is only visible if you track the failure step too.

## Feature flags and gradual rollout

A flag is an operational tool, and it has to be evaluated client-side without a request per flag.

```ts
const flags = await fetch("/api/flags").then(r => r.json());   // one call at boot
if (flags.newCheckout) return <NewCheckout />;
```

Rules: **one place to read flags**, **a default for every flag**, **a cleanup date** (a flag older than two releases is technical debt), and **the flag value in error reports**, so a bug can be correlated with the variant.

Test the flag's on and off paths in CI, or the off path rots.

## Experiments

An A/B test is a flag plus an assignment.

- **Stable assignment** by user id hash, so the same user sees the same variant.
- **One metric, decided in advance**; a dashboard of twenty metrics will always find a "win".
- **Sample size before you start**, or the test runs forever.
- **Guardrail metrics** (errors, latency, revenue) that can stop the test.
- **No flicker**: assign server-side or before first paint, not after a second request.

## Dashboards for a frontend

Three views are enough for a team.

1. **Release health**: errors per minute, new issues, LCP p75, INP p75, by release.
2. **Route performance**: the ten slowest routes, with their p75 vitals.
3. **Core funnels**: signup, create, export — with failure steps.

Percentiles, not averages. An average LCP of 2 s hides the 10% of users at 9 s, and those users are the ones churning.

## Privacy and consent

- **Consent before analytics**, in the jurisdictions that require it, and do not let a consent banner block LCP.
- **No PII in events**, ever, including in URLs and error messages.
- **Retention limits** on session replays; a replay can capture a customer's data on screen. Mask inputs by default.
- **A data processing agreement** with each vendor, and a documented list of them.

## Alerts that get answered

An alert that fires daily is ignored within a week.

- **Error rate above a threshold** for five minutes.
- **A new issue type** at high volume.
- **p75 LCP regression** above 20% after a deploy.
- **Checkout failure rate** above baseline.

Each with an owner and a runbook line: what to check first, and how to roll back.

:::practice "Instrument one release"
1. Add an error reporter with release, environment, and PII scrubbing.
2. Upload source maps and confirm a production error shows your code.
3. Tag every event with the route and correlate one error with a `requestId` in the backend logs.
4. Typed analytics for three events, with no PII.
5. Add a funnel with a failure step and read the drop-off.
6. Ship a flag at 10% and compare error rate between variants.
:::

:::resources
WATCH | Knowing what the frontend is doing — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+knowing+frontend+doing | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Errors carry release, environment, route, and a scrubbed user id; source maps are uploaded per release.
- Analytics events are typed, namespaced, and free of PII.
- Alerts exist for error rate, new issue volume, and a vitals regression, each with an owner.
:::
