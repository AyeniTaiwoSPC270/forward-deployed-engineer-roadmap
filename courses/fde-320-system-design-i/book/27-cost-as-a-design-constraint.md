# Cost as a design constraint

> Every architecture has a monthly bill, and most of it is decided by four choices made early: where data lives, how much you copy, how chatty the services are, and what you cache.

## The four cost drivers

- **Compute**: instances, containers, serverless invocations and duration.
- **Storage**: databases, object storage, backups, logs.
- **Network**: egress, cross-zone and cross-region traffic, NAT gateways.
- **Managed services**: per-request pricing, seats, licences.

For a typical client system, the database and the logs are the surprise lines, and the network is the hidden one.

## Cost per unit of work

The useful metric is not the total. It is cost per order, per user, per GB, per request:

```text
£1,240/month ÷ 1,800,000 requests = £0.0007 per request
```

Then compare with the value: a support tool at £0.002 per request is fine; a checkout at £0.50 per order is not, if the margin is £2.

Track cost per unit monthly, alongside growth. A rising unit cost usually means a new inefficiency, not more traffic.

## The choices that move the bill

- **One database versus five services**: five services mean five databases, five backups, and five idle minimums.
- **Chatty calls**: a page making 40 API calls costs 40× the compute and network of one aggregated call.
- **Log volume**: verbose logging at scale can cost more than the servers. Sample and set retention.
- **Cross-zone traffic**: a service talking across zones pays per GB, invisibly.
- **Idle capacity**: a replica nobody reads, an environment nobody uses, a staging cluster at production size.
- **Egress**: video, exports, and CDN configuration.

## Right-sizing

- Measure CPU and memory at p95, then set requests and limits to fit.
- Over-provisioning by 3× is common and invisible.
- Under-provisioning causes throttling and latency; find the balance with a load test.
- Serverless is cheap at low volume and expensive at sustained high volume; compute the crossover.

## Storage tiering

- Hot data in the primary; warm in a cheaper store; cold in object storage.
- Retention policies delete what nobody reads: logs after 30 days, events after a year.
- Backups: keep daily for a week, weekly for a month, monthly for a year, with the cost stated.
- Compress and deduplicate where the format allows.

Retention is the cheapest capacity and cost improvement available, and it needs a decision from the client.

## The cost of reliability

Each nine costs money:

- A second region roughly doubles fixed cost.
- Synchronous replication costs latency and capacity.
- More replicas for read scale cost per hour.
- On-call and tooling are real costs, though not on the cloud bill.

Show the client the price of the next nine and let them choose. That is a better conversation than a silent overspend.

## Tagging and attribution

- Tag every resource with environment, service, and owner.
- Review the bill monthly by tag; the biggest line is often a test environment.
- Alert on a sudden increase, not just on a budget threshold.
- Give each team a budget they can see.

Untagged resources are the reason nobody can explain the bill.

## Cost in the design review

Add four lines to the design document:

```text
Estimated monthly cost at launch:   £1,240
At 10× traffic:                     £7,800
Largest line:                       database (68%)
First cost risk:                    egress on video (unbounded)
```

A design with no cost estimate is incomplete, and a review without one cannot compare options.

## Greenfield versus legacy

- Greenfield: choose managed services, minimise copies, and right-size from the start.
- Legacy: the wins are deletion (unused resources), retention, and consolidation, not re-architecture.

A cost review of an existing system usually finds 20% in idle and orphaned resources before any redesign.

## The anti-patterns

- **Choosing a service per feature** without counting the fixed cost of each.
- **Keeping every log forever** because storage is "cheap".
- **A staging environment at production scale**, running all month.
- **Cross-region replication for a system that never fails over.**
- **Caching to save database cost while doubling compute cost.**

Each is measurable in a month, and each is reversible.

:::practice "Build the cost page"
1. Estimate monthly cost with the four drivers.
2. Compute the cost per unit of work.
3. Find one idle or orphaned resource and remove it.
4. Set a retention policy on logs and events.
5. Add the four cost lines to your design document.
:::

:::resources
WATCH | Cost as a design constraint — drivers and unit economics (search: cloud cost optimization architecture unit economics) | https://www.youtube.com/results?search_query=cloud+cost+optimization+architecture+unit+economics | list the four drivers
READ | your provider's pricing page for storage and egress | — | compute one unit cost
:::

:::checklist
- Cost is estimated per unit of work, not just per month.
- The four drivers are listed, with the largest line named.
- Retention and tiering are decided, not defaulted.
- Resources are tagged, and the bill is reviewed monthly.
- The design document has four cost lines, including the first risk.
