# 23 · The things you watch

> Monitoring is not a wall of graphs. It is a small number of questions you want answered automatically, plus the discipline to delete the rest.

## Four signals, one page

Google's SRE book names four golden signals: **latency**, **traffic**, **errors**, **saturation**. They are enough for almost any service.

| Signal | Measure | Alert when |
|---|---|---|
| Latency | p50, p95, p99 of request duration | p99 above the promise for 5 minutes |
| Traffic | requests per second | a drop or spike beyond the usual band |
| Errors | 5xx rate, and unhandled exceptions | above 1% for 5 minutes |
| Saturation | CPU, memory, connections, queue depth | above 85% for 10 minutes |

Percentiles, not averages. An average of 200 ms hides the 5% of users waiting 4 seconds, and those are the ones who complain.

```promql
histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))
sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))
```

## Symptom, not cause

Alert on what the user experiences. A dashboard may show "database CPU high" and the user may see nothing wrong; a page at 02:00 for a busy database teaches people to ignore pages.

The hierarchy:

1. **Page** — users are affected, or will be in minutes. Someone must act now.
2. **Ticket** — a trend that needs action this week: disk growth, certificate expiring in 14 days, a queue that is not draining.
3. **Dashboard** — for investigation, not for waking anybody.

Most teams have too many pages and too few tickets. Moving alerts from the first category to the second is one of the highest-value changes you can make on an engagement, because it converts noise into work.

## The checklist every service needs

- Uptime from outside the network (a synthetic check).
- Error rate and latency from the application.
- The health of each dependency, from the app's point of view.
- Disk and memory of each host.
- Certificate expiry.
- Backup success (the job's own output).
- Queue depth and oldest message age.
- A heartbeat: "this service is alive and reporting".

That last one is subtle. If the metrics pipeline dies, the absence of alerts looks like health. A dead-man's-switch alarm — "page if no metrics for 10 minutes" — catches the monitoring outage itself.

## The log-measure gap

Metrics answer "how many", logs answer "which one". You need both, and they must share an id (chapter 7).

```python
from prometheus_client import Counter, Histogram

REQUESTS = Counter("http_requests_total", "requests", ["route", "code"])
LATENCY = Histogram("http_request_duration_seconds", "latency", ["route"])
```

Label cardinality is a trap: putting a user id or a raw URL in a label creates millions of series and takes down the metrics system. Label by route template (`/orders/{id}`), not by the actual path.

## Traces, in one paragraph

A trace follows one request across services, with a span per step. It is the only tool that answers "where did these 800 ms go" in a distributed system. If the customer already has tracing, use it; if not, do not introduce it during an incident. Start with correlation ids in logs, which are cheap and get you 70% of the value.

## Dashboards that earn their place

Three dashboards per service, no more:

1. **Service overview** — the four golden signals, one screen, last 6 hours.
2. **Dependencies** — latency and error rate per downstream, so you can see who is hurting you.
3. **Capacity** — disk, memory, connections, growth trend, with the limit drawn as a line.

Anything else is a graph someone made during an incident and never deleted. A dashboard with 40 panels is a sign that nobody decided what matters.

## On-call, honestly

If you carry a pager for a customer system:

- Every page needs a runbook link in the alert body.
- Every page that did not need a human gets its threshold changed that week.
- Two pages in one night for the same cause is an incident, not bad luck.
- Acknowledge fast, investigate calmly, communicate often. "I am looking, next update in 20 minutes" is worth more than silence.

## Writing the alert

```yaml
- alert: ApiErrorRateHigh
  expr: sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.01
  for: 5m
  labels: {severity: page}
  annotations:
    summary: "API error rate above 1% for 5 minutes"
    runbook: "https://wiki/runbooks/api-errors"
```

The `runbook` field is not decoration. An alert without a next step is a puzzle handed to a tired person.

:::resources
WATCH | Prometheus and Grafana Tutorial | https://www.youtube.com/results?search_query=prometheus+grafana+tutorial+beginners | 60 min; metrics, queries, dashboards
WATCH | The Four Golden Signals | https://www.youtube.com/results?search_query=four+golden+signals+sre | 20 min; why these four and not forty
READ | Google SRE Book — Monitoring Distributed Systems | https://sre.google/sre-book/monitoring-distributed-systems/ | the source of the practice
:::

:::practice "Instrument something small"
1. Add a request counter and latency histogram to a small service; expose `/metrics`.
2. Write three PromQL queries: p99 latency, error ratio, requests per second.
3. Write one page alert and one ticket alert, with runbook links.
4. Break the metrics endpoint and add a dead-man's-switch alarm for it.
:::

:::checklist
- I instrument latency as percentiles.
- I alert on symptoms, and I have fewer pages than last month.
- My series labels are bounded.
- Every alert links to a runbook.
- My monitoring can detect its own failure.
:::
