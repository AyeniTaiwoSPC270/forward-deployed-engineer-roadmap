# What you are actually renting

> The cloud is not a place. It is a set of abstractions over someone else's computers, each with a price and a failure mode. Knowing which abstraction you bought is the difference between a $20 month and a $2,000 surprise.

## The four things you can rent

Under every product name — EC2, Droplet, Cloud Run, Lambda, App Service, Vercel — there are four shapes.

**A virtual machine.** A slice of a physical server with a virtual CPU, memory, disk and network card, running a full operating system you administer. You choose the image, patch it, install the runtime, open the firewall. Maximum control, maximum responsibility. Billing is per second or hour while it runs.

**A container platform.** You supply an image; the platform schedules it, restarts it, load-balances it, and often scales it. You still own the image and its dependencies, but not the kernel or the host. Somewhere between a VM and a function.

**A function.** You supply code and an event. The platform runs it on demand, scales to zero, and bills per invocation and per millisecond. Constraints arrive with it: a maximum runtime, a cold start, an ephemeral filesystem, and a hard limit on how much you can assume about the previous invocation. Nothing.

**A managed service.** A database, queue, cache, object store, or email API that someone else operates. You get a connection string and a bill; they get the pager. This is usually the right trade for anything with a state machine you do not want to own, and it is the one that most often goes wrong on cost, not on function.

The mistake is choosing by fashion. A function is excellent for a webhook that runs twice a minute and terrible for a nightly job that takes forty minutes. A VM is excellent for a stateful thing you understand and terrible for a service that should scale to zero overnight. Write down which of the four you bought, and what it implies.

## Regions, zones, and the geography bill

A **region** is a geographic area (Frankfurt, Virginia, Mumbai). A **zone** is an independent datacentre or group of them inside a region, with separate power and network.

Three facts follow. Latency is distance: a user in Lagos talking to a server in Virginia pays roughly 100–150 ms per round trip, and no amount of caching fixes the first one. **Data leaves a region at a price**, usually called egress, and it is the single most common cloud bill surprise: putting the database in one region and the app in another turns every query into billable traffic. And **zones fail independently**, which is why "multi-zone" is the minimum for anything that must stay up, and why "multi-region" is a much larger engineering project than the sales page implies.

For a small product, one region close to the users beats two regions far away. For a customer with a data-residency clause, the region is not a performance decision at all; it is a legal one, and it belongs in the contract.

## The bill, decoded

Cloud pricing is designed to be legible per line and opaque in total. Four lines do most of the damage.

**Compute hours.** The instance size you chose, running while you forgot it. A development VM left on for a month often costs more than the production service.

**Storage.** Cheap per gigabyte, expensive when you keep every log, every snapshot and every build artefact forever. Lifecycle rules — delete after 30 days, move to cold storage after 90 — are the cheapest engineering you will ever do.

**Egress.** Bytes leaving the provider's network. Serving 10 GB of images a month to customers is a bill; serving them from the same provider's CDN is usually a smaller one. This is why "put the CDN in front" is both a performance and a finance decision.

**Requests and operations.** Per-million charges on queues, functions, storage operations and managed databases. Individually fractions of a cent; multiplied by a retry loop, real money.

Two habits control all of it. **Tag everything** with an owner and an environment, so the bill can be attributed. And **set a budget alert on day one**, at a number that would make you look twice, not at a number that would ruin you. The alert is not there to save money; it is there to tell you that something is looping.

## The free tier is a specification

Every provider offers a free tier, and almost every beginner misreads it as "free". It is a quota: this much compute, this much storage, this many requests, this many egress bytes, per month, often only for twelve months.

Read three numbers for any free tier before you build on it: the **request limit**, the **egress limit**, and the **idle behaviour**. A database that sleeps after inactivity is fine for a portfolio and wrong for a demo during an interview. A function tier that allows 100,000 invocations is generous until a retry storm turns one bad client into a million calls. The free tier is a great place to learn and a poor place to promise an uptime.

For this programme the budget is zero, which is a constraint and a gift. Everything you build can run on the laptop, in a container, or on a free static host. When a course asks you to deploy, it will name a free option and tell you what its limits are, so that the deployment is a decision rather than a surprise.

## The laptop is a region

Your 8 GB machine is a small datacentre with no network latency, and it teaches the right instincts. Docker Desktop gives you containers locally. `localhost` gives you a service discovery story with zero configuration. SQLite gives you a database with no server. A static site on a free host gives you a real deployment with a real URL.

The point of learning locally is not to avoid the cloud; it is to make the cloud legible. When you eventually pay for a managed Postgres, you will know what it is: a server you do not administer, with a connection limit you must respect, a backup schedule you should verify, and a price per gigabyte-month. None of that is mysterious if you have run the same thing in a container and watched it fail.

## A checklist before you click "create"

1. **Which of the four shapes is this?** VM, container platform, function, or managed service.
2. **Which region, and why?** Users, data residency, or a dependency that lives there.
3. **What happens when it is idle?** Does it scale to zero, sleep, or bill?
4. **What is the egress path?** Which bytes leave, and to where?
5. **What is the backup and restore story?** "The provider handles it" is an answer only if you have read how.
6. **What is the delete story?** Can you destroy it completely, and have you?
7. **What is the monthly ceiling?** A number, with an alert at half of it.

Seven questions, two minutes, and most of the surprise invoices never happen.

:::practice "Price your own deployment"
1. Draw your last project as four boxes: compute, database, storage, network. Label each with the shape you would rent.
2. Pick a real provider's pricing page. Estimate the monthly cost for 1,000 daily users, 10 GB stored, 50 GB egress. Write the arithmetic down.
3. Identify the line most likely to grow tenfold. Explain what you would do about it.
4. Deploy something free — a static site, a container on a free tier, or a function — and note its limits, cold-start behaviour and idle policy in a README.
5. Set a budget alert on the account, even at a trivial amount, and confirm you received a test notification.
6. Find one resource in your account you no longer need. Delete it, and check the bill next cycle.
:::

:::resources
WATCH | What you are actually renting — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+renting | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the four shapes and the trade-off each makes.
- I know which region my thing is in and why, and what egress costs.
- Every project I deploy has a budget alert and a delete plan.
:::
