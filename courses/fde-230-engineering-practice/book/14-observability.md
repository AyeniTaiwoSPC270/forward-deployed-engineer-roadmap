# Observability: logs, metrics, and traces

> A system you cannot see is a system you can only guess about. Observability is the property that lets you ask a new question about production without shipping code to answer it.

## Three signals, three jobs

**Logs** are discrete events with context: one line per request, error, or state change. They answer "what happened in this specific case?"

**Metrics** are aggregated numbers over time: request count, error rate, latency percentiles, queue depth. They answer "is the system healthy, and how does it compare with an hour ago?"

**Traces** are the path of one request through many services, with timing per hop. They answer "where did this request spend its time?"

The mistake is using one for all three jobs. Logs are too expensive to aggregate at scale; metrics cannot explain an individual failure; traces are sampled and do not give you a complete count. A working system has all three, joined by a request ID.

## Logs that are worth the disk

Most logs are noise. The useful ones share four properties.

**Structured.** JSON, not prose. A line like `{"ts":"...","level":"error","event":"payment_failed","order_id":"...","code":"card_declined","duration_ms":412}` can be filtered and aggregated; `Payment failed for order 123` cannot without a regex per question.

**Levelled.** `debug` for development, `info` for business events, `warn` for something recoverable, `error` for something that needs a human. If everything is `error`, nothing is.

**Correlated.** Every log line in a request carries the request ID, and ideally the user or tenant ID. Without it, you cannot assemble the story of one failure across services.

**Bounded.** No full request bodies, no secrets, no unbounded user input, and a retention policy. Logs are the easiest way to leak a password and the easiest way to fill a disk.

```python
import logging, json, uuid, contextvars

request_id = contextvars.ContextVar("request_id", default="-")

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "ts": self.formatTime(record),
            "level": record.levelname,
            "event": record.getMessage(),
            "request_id": request_id.get(),
        })

log = logging.getLogger("app")
log.setLevel("INFO")
handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log.addHandler(handler)
```

Then set `request_id` in middleware for each request. That single field is the difference between a log file and a debugging tool.

## Metrics: the four that catch most incidents

**Rate.** Requests per second, by endpoint and status class. A sudden drop is as interesting as a spike.

**Errors.** The proportion of responses that are 5xx, and the proportion of business operations that failed. Keep them separate: a 200 with `"status": "failed"` is an error the HTTP layer does not see.

**Duration.** p50, p95, p99 — never the mean alone. A mean of 100 ms can hide a p99 of 4 seconds.

**Saturation.** The resource closest to its limit: CPU, memory, connection pool, queue depth, disk. This is the metric that predicts the next incident rather than describing the last one.

Add a fifth for anything with a queue: **age of the oldest item**. Queue length is misleading when items are slow; age tells you how long a customer has been waiting.

Cardinality is the practical constraint. A label per user ID will destroy your metrics backend. Keep labels bounded: endpoint, status class, region, version — not raw URLs with IDs in them.

## Traces, and the one thing they solve

A trace is a tree of spans. Each span has a name, a start, a duration, and a parent. The root is the incoming request; children are the calls it made.

The thing traces solve that nothing else does: **the distributed wait**. Your service took 30 ms; the page took 2 seconds. The trace shows 1.8 seconds in a payment provider call, and the argument about whose fault it is ends.

Implementing it needs context propagation: the trace ID travels in a header (`traceparent` is the standard) from the edge through every service. Libraries do this automatically if you use one; doing it by hand across five services is a project, which is why adopting OpenTelemetry early is cheaper than retrofitting.

Sampling matters. You cannot keep every trace at scale, so keep: all errors, all slow requests, and a small percentage of the rest. Head-based sampling (decide at the start) is simple; tail-based (decide after seeing the whole trace) is better and needs a collector.

## Alerts that people answer

An alert is a request for a human to stop what they are doing. Four rules make that request legitimate.

**Alert on symptoms, not causes.** "Checkout error rate above 2% for 5 minutes" is a symptom. "CPU above 70%" is a cause that may be harmless. Page on what users feel; graph the rest.

**Use multi-window conditions** to avoid flapping: error rate above threshold for both 5 minutes and 1 hour, or a burn-rate condition on an error budget.

**Every alert has a runbook link and an owner.** An alert nobody owns is an alert nobody answers.

**Review alerts that fired.** If an alert fired and nothing was wrong, fix or delete it. A noisy pager trains people to ignore it, and the ignored page is the one that matters.

A starting set for a small service: error rate, p95 latency, queue age, and a synthetic check of the critical user journey. Four alerts, each actionable, beats forty dashboards.

## Dashboards that answer a question

A dashboard is a document with a title. "Checkout health" is a title; "Grafana dashboard 7" is not. The first panel should answer the question in the title: is checkout working, right now, compared with an hour ago?

Then decompose: rate by step, errors by type, latency by dependency, saturation of the shared resource. Put the version or deploy marker on the timeline — the first question in every incident is "what changed?", and the answer should be visible.

Keep it to one screen. A dashboard that requires scrolling is a dashboard nobody reads during an incident.

## Instrumenting a feature you ship

Before the feature goes live, decide what you will need to know:

- **Did it work?** A counter for success and failure, with the failure reason.
- **How long did it take?** A timer around the operation, reported as percentiles.
- **Who used it?** A counter by tenant, not by user.
- **What did it depend on?** A span for each outbound call, and a timeout metric.

This takes twenty minutes and pays back the first time a customer says "it's not working". Without it, the answer is a code change to add logging, deployed to find out what the old code was doing.

## In a customer's environment

You often cannot install your observability stack on a customer's network. Three patterns that work.

**Export what they allow.** A metrics endpoint they can scrape, or a daily summary pushed to object storage they own.

**Ship a diagnostics bundle command.** `app diagnose > bundle.zip` collecting versions, config (redacted), recent errors and timings. One command, documented, that support can ask for.

**Log to a file with rotation**, and tell them where it is and what it contains. The customer's ops team is your first responder; make their job possible.

And agree in writing what telemetry leaves their environment, if any. That is a contract question, not a technical one, and it belongs in the security review.

:::practice "Instrument one endpoint properly"
1. Add structured JSON logging with a request ID to a service you own. Make one request and read the log.
2. Add three metrics: request count, error count, duration histogram. Expose them on `/metrics`.
3. Add a trace span around the database call and one around the outbound HTTP call. Confirm the parent-child relationship.
4. Write four alerts with thresholds and a runbook link for each. Explain why each is a symptom, not a cause.
5. Build a one-screen dashboard titled with a question. Add a deploy marker to the timeline.
6. Break the service deliberately and use only the logs, metrics and trace to find the cause. Time yourself.
:::

:::resources
WATCH | Observability: logs, metrics, and traces — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+observability+logs+metrics+traces | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My logs are structured, levelled, correlated, and free of secrets.
- I track rate, errors, duration percentiles and saturation, not just CPU.
- Every alert is a symptom with an owner and a runbook.
:::
