# 18 · Deployment strategies with numbers

> Rolling, blue-green and canary are not three flavours of "safe". They are three different failure modes, and the choice depends on what you can measure and how fast you can undo.

## What "zero downtime" requires

Four conditions, all of them:

1. **More than one instance**, so one can be replaced while another serves.
2. **Readiness checks**, so traffic only reaches a healthy instance.
3. **Graceful shutdown**, so in-flight requests finish.
4. **A compatible schema**, so both versions can run at once.

Miss any one and the deploy has downtime, whether or not the announcement said "zero". Most "rolling deploy" incidents are condition 3 or 4, and both are cheap to test.

## Rolling

Replace instances in batches, with a readiness gate between batches.

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

`maxUnavailable: 0` means capacity never drops; `maxSurge: 1` means one extra instance during the rollout. For four replicas, that is four stops and four readiness waits — typically 40–90 seconds.

**Fails when:** the new version is broken for every request. Half the traffic sees errors for the length of the rollout, and the rollback is another full rollout. A rolling deploy is a slow, visible way to discover a total failure.

**Good for:** small changes, a service with tolerant clients, a team without traffic-splitting infrastructure.

## Blue-green

Two complete environments. Deploy to the idle one, verify it, switch the router, keep the old one for a fast rollback.

```bash
# conceptually
deploy --to blue
verify --against blue
switch-router --to blue
verify-public
# rollback: switch-router --to green   (seconds)
```

**Fails when:** there is shared state. A database migration that the old version cannot read makes the switch one-way. Same for a cache format, a queue message schema, a session store.

**Costs:** double the infrastructure for the duration, and the discipline to keep the idle environment actually deployable rather than a museum of last quarter's config.

**Good for:** a service where a fast, total switch-back matters more than gradual risk, and where the state is compatible both ways.

## Canary

Send a small share of traffic to the new version, watch a metric, then increase.

```
5%  → observe 5 min → 25% → observe 5 min → 50% → observe 5 min → 100%
```

**Needs:** traffic splitting (service mesh, ingress weights, two deployments and a router), a **metric that is stable at 5%**, and an automated decision. Without those, the canary is a manual judgement made at 18:00 by a tired person.

The metric question is the hard part. Error rate at 5% of a low-traffic service is noise. Latency p95 at 5% is noise. What works: a service with enough volume that 5% is thousands of requests, or a smaller share of a high-volume endpoint, or a synthetic check that runs against the canary specifically.

**Fails when:** the decision is manual and nobody is watching, or the metric is not sensitive enough to detect the problem in five minutes.

## Feature flags: the strategy that separates deploy from release

The most powerful technique is not on the list above, because it changes the model rather than the plumbing:

- **Deploy** the new code to everyone, dark.
- **Release** the behaviour to a small set of users by flipping a flag.
- **Roll back** by flipping the flag back — in seconds, without a deployment.

```python
if flags.enabled("new_checkout", user_id=user.id):
    return new_checkout(request)
return old_checkout(request)
```

Costs: the flag is a branch in production code, and flags accumulate. Give each one an owner, a date, and a deletion task. A codebase with 40 permanent flags is a codebase with 40 untested paths.

## Choosing, with three questions

1. **How fast can I undo?** If rollback is 90 seconds, a rolling deploy is acceptable. If it is 15 minutes, you need canary or flags.
2. **Is the state compatible both ways?** If not, fix the migration strategy first; no deployment technique saves you.
3. **Can I measure the difference at the traffic share I am testing?** If not, a canary gives false confidence, and flags with an internal user group are better.

Write the answer down per service. A platform with three services and three different strategies is fine, provided each choice has a sentence.

## The verification that makes any strategy work

A deploy is not done when the rollout reports success. It is done when the service does what the user needed:

```bash
curl -fsS -o /dev/null -w '%{http_code}\n' https://app.example.com/healthz
curl -fsS -H "Authorization: Bearer $TOKEN" https://app.example.com/api/items | jq '.items | length'
```

Two checks: liveness and one real path with real authorisation. Add a third for a critical business action if it can be done safely in a test account. Run them automatically after every deploy and fail the pipeline if they fail; then the rollback is triggered by evidence, not by a customer.

## What to tell the client

> Deploys are rolling, one instance at a time, with a readiness gate and a 30-second drain. A
> deploy takes about 90 seconds. Verification runs three checks automatically; if any fails, the
> previous digest is redeployed in under two minutes. Schema changes are additive and ship one
> release before the code that requires them.

That paragraph is what a client's operations team wants, and it takes ten minutes to write once the deployment is actually built this way.

:::resources
WATCH | Blue green vs canary vs rolling deployment | https://www.youtube.com/results?search_query=blue+green+vs+canary+vs+rolling+deployment+explained | 20 min; trade-offs, with diagrams
WATCH | Kubernetes rolling update and readiness | https://www.youtube.com/results?search_query=kubernetes+rolling+update+readiness+probe+maxUnavailable | 25 min; the knobs that matter
READ | Deployments | https://kubernetes.io/docs/concepts/workloads/controllers/deployment/ | strategy fields, precisely
:::

:::practice "Measure the rollback, not the deploy"
1. Deploy a version and time it from trigger to ready.
2. Deploy a deliberately broken version, watch verification fail, and time the rollback to the previous digest.
3. Write both numbers in the README, and state which strategy you would use if traffic tripled.
:::

:::checklist
- My deployment has a readiness gate and a drain longer than my slowest request.
- I have timed a rollback, and it is under two minutes.
- My schema changes are compatible both ways, or I deploy them a release early.
- I know why I chose rolling, blue-green, canary or flags, in one sentence.
:::
