# 27 · Release engineering with no budget

> Most of the world's software is built by small teams with free tiers. Design for them, because that is also the constraint you will be handed.

## The free-tier reality

A free CI tier gives you roughly 2,000 minutes a month. A private registry is free for a small number of repos. A managed Kubernetes control plane costs money per hour, which is not free.

With 2,000 minutes: ten builds a day, each four minutes, already uses 1,200. There is no room for a build on every branch, a nightly full matrix, or a six-hour soak test.

Design for the constraint, in this order:

**1. Run only what is needed.** Pull requests get the fast checks. Main gets the full set. A nightly job runs the slow ones. That is three shapes from one test suite, using markers or tags.

**2. Cache aggressively.** A remote cache or a cache mount turns a four-minute build into ninety seconds. That is the single largest saving, and it is free.

**3. Keep a single machine.** A small VM with Docker and Compose costs less than a managed cluster, and for a project with one service and a database it is the correct architecture, not a compromise. Write it down: one host, one compose file, restart policies, backups off the host.

**4. Use the platform you can operate.** A managed container host with a free tier, or a PaaS that takes a Dockerfile. Avoiding Kubernetes is not a failure of ambition; it is a judgement about who fixes it at 03:00.

## The budget architecture

For a small client, this is a defensible stack:

| Concern | Free or cheap choice | Cost |
|---|---|---|
| build | hosted CI free tier | $0 |
| registry | the platform's registry, private | $0 |
| runtime | one small VM, Docker + Compose, or a PaaS | $5–20/month |
| database | the platform's managed free tier, or Postgres on the VM | $0–15 |
| backups | object storage, 30 days | cents |
| monitoring | uptime check plus the platform's metrics | $0 |
| secrets | CI's secret store, files at runtime | $0 |
| TLS | automatic certificates | $0 |

Total: under $35 a month, and every piece is replaceable. The hidden cost is your time, which is why every choice must be one a stranger can operate from a README.

## What not to skip, even with no budget

| Temptation | Why you cannot skip it |
|---|---|
| "we do not need staging" | then production is the test environment, and the client pays for the testing |
| "rollback is redeploying the last commit" | a rebuild is not a rollback; it can produce a different artefact |
| "backups later" | the cheapest thing in the list and the most expensive to lack |
| "we will add tests when it settles" | it never settles; the first untested change is the one that breaks a client |
| "no alerts, they will notice" | they notice by cancelling |

Every one of those has a free implementation: a second compose stack for staging, digests and a recorded rollback command, a nightly `pg_dump` to object storage, five tests, one uptime check.

## The one-host deployment, done properly

```yaml
services:
  api:
    image: registry.example.com/team/app@sha256:...
    restart: unless-stopped
    env_file: /etc/app/prod.env
    ports: ["127.0.0.1:8000:8000"]
  db:
    image: postgres:16
    restart: unless-stopped
    volumes: ["pgdata:/var/lib/postgresql/data"]
  proxy:
    image: caddy:2
    restart: unless-stopped
    ports: ["80:80", "443:443"]
    volumes: ["/etc/caddy/Caddyfile:/etc/caddy/Caddyfile:ro", "caddy:/data"]
volumes: { pgdata: {}, caddy: {} }
```

Four decisions worth naming:

- **Image by digest.** The deploy script changes one line, and the rollback changes it back.
- **Ports on loopback.** Only the proxy is public, which removes a whole class of exposure.
- **`unless-stopped`.** A reboot brings the service back; a manual stop stays stopped.
- **Named volumes plus an off-host backup.** The host is disposable; the data is not.

## The deploy script that fits in your head

```bash
#!/usr/bin/env bash
set -euo pipefail
DIGEST="${1:?usage: deploy.sh sha256:...}"
cd /srv/app
cp docker-compose.yml "docker-compose.$(date +%F-%H%M).bak"
sed -i "s|app@sha256:[a-f0-9]*|app@${DIGEST}|" docker-compose.yml
docker compose pull api
docker compose up -d --no-deps api
for i in $(seq 1 30); do
  curl -fsS http://127.0.0.1:8000/healthz >/dev/null && { echo "up"; exit 0; }
  sleep 2
done
echo "verification failed, see logs" >&2
exit 1
```

Thirty lines, with a backup of the file, a pull, a rolling replacement of one service, and a verification loop. The rollback is the same script with the previous digest, which is in the backup file.

This is not as elegant as a cluster. It is also debuggable by one person at 03:00, which is the requirement that actually applies.

## When to grow up

Move to a cluster or a managed platform when one of these is true:

- more than one host is genuinely needed for capacity or availability;
- a second service needs independent scaling;
- the team has someone who can operate the platform, not just use it;
- the client requires it for compliance or procurement.

Absent those, a single well-run host serves thousands of users. Choosing it is engineering judgement; defending it with numbers is professional. The number to bring to that conversation is uptime and time-to-recover, both measured.

## The client conversation

> The stack runs on one small host with automatic restart, a proxy with automatic TLS, and a nightly
> database backup to object storage. A deploy is one command with a verification loop and takes
> about 40 seconds; rollback uses the same command with the previous digest. Total running cost is
> under $30 a month, and the runbook covers the five failures we are likely to see.

Five sentences, no apology, no buzzwords. That is what competence sounds like when it is not compensating.

:::resources
WATCH | Docker compose production deployment | https://www.youtube.com/results?search_query=docker+compose+production+deployment+single+server+reverse+proxy | 30 min; the one-host pattern
WATCH | Caddy automatic HTTPS | https://www.youtube.com/results?search_query=caddy+automatic+https+reverse+proxy+tutorial | 15 min; certificates without work
READ | Compose in production | https://docs.docker.com/compose/how-tos/production/ | the limits, stated by the vendor
:::

:::practice "The whole thing for $0"
1. Deploy a service on one host with a proxy, automatic TLS, a digest-pinned image and a health check.
2. Write `deploy.sh` and `rollback.sh`, and time both.
3. Back up the database to object storage, restore it into a second volume, and record the restore time.
:::

:::checklist
- I can run a service on one host with a proxy and TLS, and say what each piece does.
- My deploy script verifies after deploying and fails loudly.
- Backups leave the host, and I have restored one.
- I know the three conditions under which I would move to a cluster.
:::
