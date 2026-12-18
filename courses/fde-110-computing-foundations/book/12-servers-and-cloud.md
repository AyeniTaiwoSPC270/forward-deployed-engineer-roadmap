# Servers, hosting, and the cloud

> "The cloud" is someone else's computer, rented by the hour, with a control panel that hides a data centre. Knowing what is behind the panel is what lets you choose the cheap option instead of the default one.

A server is a computer that answers requests. That is the whole definition; nothing about it requires a rack, a data centre, or a monthly invoice. This chapter is about where that computer lives, what you are really paying for, and how to pick the smallest thing that does the job.

## What a server actually is

Four layers, and you rent a different number of them depending on the product:

```
application      your code
runtime          python, node, jvm, container image
operating system debian, ubuntu, windows
hardware         cpu, ram, disk, network
```

| Model | You manage | Example | Cost profile |
|---|---|---|---|
| Bare metal | everything | Hetzner, OVH | cheapest at scale, slowest to start |
| VPS | OS upwards | DigitalOcean, Hetzner Cloud, Lightsail | $4–10/month |
| PaaS | app + config | Render, Fly.io, Railway, Heroku | free tier, pay per use |
| Serverless | functions only | Cloudflare Workers, Lambda | pay per request, cold starts |
| Managed service | nothing | Neon, Supabase, S3, Cloudflare R2 | free tier with limits |

The right column is the one beginners ignore and engineers care about: not "which is best" but "what does it cost at the scale I am at, and what does it cost when I grow ten times".

## The three numbers on every cloud bill

Cloud pricing looks complicated and is built from three quantities:

- **Compute** — CPU-hours or request count.
- **Memory** — GB-hours, often bundled with compute.
- **Egress** — bytes leaving the provider's network. Ingress is usually free; egress is where the surprises live.

A static site with 10,000 visitors a month costs nothing on a free tier. The same site with a 40 MB video on the homepage can cost real money, because every view is egress. This is why "put the video on YouTube" is engineering advice, not laziness.

## Buying a server, concretely

The cheapest useful server, for this programme, is a $4–6/month VPS with 1 GB of RAM and 20 GB of disk. On it you can run a Python app, a Postgres database (small), Caddy or nginx as a reverse proxy, and a cron job — which is the entire architecture of most real deployments.

The steps to make it useful are always the same:

1. **Create an SSH key** and add the public half to the provider.
2. **Log in** as root once, create a normal user, add your key there, and disable password login.
3. **Firewall**: allow 22, 80, 443; deny the rest.
4. **Update** the system and enable unattended security updates.
5. **Install** the runtime and the proxy.
6. **Point a domain** at the IP (an `A` record), wait for the TTL.
7. **TLS** via Caddy (automatic) or certbot (Let's Encrypt).

That sequence is the same on every provider. Learning it once is worth more than learning any one console.

```bash
$ ssh -i ~/.ssh/fde_ed25519 deploy@203.0.113.10
$ sudo ufw allow OpenSSH && sudo ufw allow 80 && sudo ufw allow 443 && sudo ufw enable
$ sudo apt update && sudo apt upgrade -y
$ curl -fsSL https://caddyserver.com/api/download?os=linux\&arch=amd64 -o caddy && chmod +x caddy
```

:::box amber "Free tiers expire, and that is the lesson"
Every free tier has a catch: a trial period, a sleep-after-inactivity rule, a card on file, or a regional restriction. Read the catch before you build on it, and write it in your notes. "It worked for two weeks and then stopped" is a free tier expiring, not a bug, and it will happen to you at least once.
:::

## Managed services: what you are really buying

A managed database costs more than a database on your VPS. What you get for the money:

- **Backups** that someone else tests.
- **Patching** without downtime.
- **Monitoring** and alerting you did not write.
- **Scale** beyond one machine, when you need it.
- **A support contract**, sometimes.

For a learner, the free tier of a managed Postgres is better than a database on your laptop, because it is *always on* and reachable from anywhere, which is what production feels like. For a customer with one server and no ops team, a managed database is often cheaper than the hours of maintenance.

## Object storage, and why it is not a filesystem

`S3`-style storage stores **objects** (blobs) addressed by key, in **buckets**: no directories, no append, no in-place edit. You `PUT` a whole object and `GET` a whole object.

That sounds limiting and is extremely useful: it is cheap, durable, replicated, and served over HTTP, so it is the right place for user uploads, backups, static sites, and anything big. It is the wrong place for a database file (no random writes) or a working directory (no rename semantics).

The mental model: **a filesystem is a workspace; object storage is a warehouse.** Use each for its purpose.

## Regions and latency, with numbers

Cloud providers sell "regions", which are data centres in different places. Choosing one is a latency decision:

| Where the user is | Where the server is | Typical round trip |
|---|---|---|
| Lagos | Lagos (local ISP/colo) | 5–20 ms |
| Lagos | London | 90–140 ms |
| Lagos | Frankfurt | 100–160 ms |
| Lagos | US East | 180–250 ms |

Now multiply by the number of round trips a page needs. A page that makes ten sequential requests to a server 150 ms away costs 1.5 seconds before any work is done. The same page served from a CDN edge 20 ms away costs 200 ms. This is the single biggest lever on perceived speed, and it is a checkbox on most hosting platforms.

## What "deploy" means

Deployment is a sequence, and it is worth naming because most beginner pain comes from skipping a step:

1. **Build** — turn source into an artefact (a bundle, an image, a wheel).
2. **Test** — the artefact, not the source, if you can.
3. **Ship** — copy the artefact to the server, or push the image to a registry.
4. **Release** — restart or switch traffic to the new version.
5. **Verify** — a health check that actually checks something.
6. **Roll back** — know how, before you need to.

Steps 5 and 6 are the ones learners skip, and they are the ones that separate a demo from a deployment. A health endpoint that returns 200 while the database is unreachable is worse than no health endpoint: it tells the load balancer to send traffic to a broken instance.

## The FDE reality

In customer work you will rarely choose the cloud. The customer already has one, usually with rules: a region for data residency, an approved list of services, a security review, a networking team who must open the firewall. Your job is to fit inside those constraints and to say clearly what they cost.

Two questions to ask early, every time:

- **Where does the data have to live?** (Region, country, on-premise.) It decides the architecture more than any performance number.
- **Who operates this after we leave?** If the answer is "a team of two generalists", the design must not need a dedicated platform engineer. That constraint is why boring technology wins.

:::practice "Price three architectures"
Take the app you will build in FDE-200: a small web app with a database and a few hundred users. Price it three ways: a $5 VPS with everything on it; a free PaaS plus a free managed database; a serverless function plus object storage. Write the monthly cost at 100 users and at 100,000 users. The crossover points are the interesting part, and writing them down is the beginning of architectural judgement.
:::

## The habit to take away

Never say "the cloud" when you can say what you mean: a VPS in Frankfurt, a managed Postgres in the same region, object storage for uploads, and a CDN in front. That sentence is a design, and it can be reviewed, priced and argued with. "The cloud" cannot.

Chapter 13 stops talking and ships something: a page, served from your laptop, reachable from a phone on another network, with the URL to prove it.

:::resources
WATCH | Servers, hosting, and the cloud — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+servers+hosting+cloud | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
