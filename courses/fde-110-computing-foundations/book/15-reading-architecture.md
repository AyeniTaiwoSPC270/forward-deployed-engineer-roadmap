# Reading someone else's architecture

> A diagram is a claim about how a system works. Your first job on a new engagement is to find out which parts of the claim are true.

Within a week of starting at a customer you will be handed a diagram — a slide, a whiteboard photo, a Visio file last edited in 2021 — and told "this is the architecture". Some of it will be accurate. Some of it will describe the system as designed rather than as built. The difference is where the incidents live.

This chapter teaches you to read that diagram in four passes, and to leave with a list of questions rather than a list of assumptions.

## Pass one: name every box

Every box is a process or a service; every arrow is a protocol. Write the name of each box and, next to it, what you think it runs on. If a box says "API", you do not yet know whether that is a Python process on a VM, a Lambda function, or a vendor's SaaS endpoint. That distinction changes everything about how you debug it.

Then label each arrow:

- **Protocol** — HTTP, SQL, AMQP, gRPC, a file share?
- **Direction** — who initiates?
- **Synchronous or asynchronous** — does the caller wait?

A diagram with unlabelled arrows is a diagram of intentions. The labels are the architecture.

:::box blue "The arrow test"
For every arrow, ask: "if this arrow is broken, what does the user see?" If the answer is "nothing, for hours" the arrow is asynchronous, which means failures are invisible, which means you need a queue-depth metric. If the answer is "an error immediately", it is synchronous and the failure is at least honest. Half of production reliability work is converting silent async failures into visible ones.
:::

## Pass two: find the boundaries

Draw a line around each **failure domain**: the set of things that die together. A single server running the app, the database and a cron job is one failure domain: disk full, and all three are down. A managed database and an app server are two.

Then find the boundaries that are not technical:

- **Trust boundaries** — where does data cross from one team's control to another's? Those are where authentication lives, and where it is most often missing.
- **Data boundaries** — which store is the source of truth for each fact? If two boxes both look authoritative for "customer", there is a sync job somewhere, and sync jobs are where data disagrees.
- **Network boundaries** — where does traffic cross a firewall, a VPC peering, a VPN? Every crossing is a place where a change on someone else's side breaks you.

The last one is worth an example: a service that calls a database across a VPN works until the VPN's MTU disagrees with the path, and then large responses hang. The diagram had one arrow; the failure was in a layer the diagram did not show.

## Pass three: count the ways it can be slow

For each synchronous path, count the round trips: client → proxy → app → database → app → client is four, and each has latency. Then find the path with the most hops, because that is the one the customer will complain about.

Ask three questions about each:

1. **What is cached, and for how long?** No cache means every request pays full price; a cache with no expiry means stale data and confusing bugs.
2. **What happens when a dependency is slow?** Timeouts, retries, circuit breakers, or nothing (the worst answer).
3. **Where is the queue?** Every system has one; if it is not in the diagram, it is in the database, in the load balancer, or in the user's patience.

## Pass four: ask the five questions

The output of reading a diagram is not understanding; it is a better set of questions. Five that earn their place in the first meeting:

1. **What is the busiest path, and how many requests per second does it serve at peak?** Numbers, not adjectives.
2. **What breaks first when traffic doubles?** Forces a bottleneck answer.
3. **Where does the data live, physically, and is it allowed to?** Residency and backups.
4. **Who gets paged when this fails at 03:00, and what do they look at?** Reveals whether observability exists.
5. **What was the last incident, and what did it teach?** The most informative question in the list, and the one nobody asks.

If the answers are "we don't know", you have found the real project: not building the feature, but making the system legible enough to operate.

## The diagram you should draw back

Within the first two weeks, draw your own version of the diagram — the one you believe — and show it to the customer. Three things happen:

- They correct you, which is the fastest way to learn the system.
- They discover parts they had forgotten, which is the second fastest.
- You establish that you are the kind of engineer who checks, which changes how they treat your estimates.

Label it with what you verified and how: "confirmed via `curl`", "from the runbook", "assumed". An assumption labelled as an assumption is a professional artefact; the same assumption unlabelled is a future incident with your name on it.

## A worked example

A customer describes: "a dashboard that reads from a data warehouse, refreshed nightly, with a web app in front". Four boxes, three arrows. What the first pass produces:

| Box | Probably | Verified? |
|---|---|---|
| Dashboard (browser) | React SPA, served from a static host | no |
| API | Python service, 2 instances behind a load balancer | no |
| Warehouse | Snowflake or BigQuery | no |
| Nightly job | cron on a VM, or an orchestrator | no |

Pass two finds a failure domain: both API instances are in one region, and the warehouse is in another, so a regional outage takes the dashboard down while the data is fine. Pass three counts six round trips per page load, and finds no cache. Pass four asks the five questions, and the answer to "what breaks first when traffic doubles" is "the API's database connection pool, which is 20".

That last answer is worth more than the whole diagram: it names the next bottleneck precisely, and it came from one question. Capacity arithmetic is the next chapter, because "the pool is 20" is only useful if you know how many requests per second 20 connections can serve.

:::practice "Diagram something you use"
Pick a service you use daily — a bank app, a university portal, your email. Draw the boxes you believe exist, label the arrows with protocols, and mark every box you are guessing about. Then write the five questions you would ask its owner. This is the same exercise you will do on day one of a real engagement, and doing it on something familiar makes the guessing visible.
:::

## What good looks like

A good architecture diagram has: named components, labelled protocols, the data store marked as the source of truth, the queue drawn explicitly, and the failure domains outlined. It fits on one page. If it needs three, the system has three diagrams' worth of problems, and the first deliverable is separating them.

You will build these diagrams for the rest of your career. The skill is not drawing; it is noticing which arrow has no label, and asking about it before it becomes the incident.

:::resources
WATCH | Reading someone else's architecture — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+reading+someone+else%27s+architecture | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
