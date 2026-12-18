# 9 · Compose: a multi-service environment you can hand over

> Compose is not a production platform. It is a declaration of what a working system looks like on one machine, and that is exactly what a new engineer needs on day one.

## Why it earns its keep

A client's application is rarely one container: an API, a worker, a database, a cache, sometimes a queue and a mail catcher. Getting that running on a laptop without a page of tribal instructions is the difference between a new engineer shipping on day one and spending a week asking questions.

Compose expresses the whole shape in one file: services, networks, volumes, environment, dependencies, health checks. It is readable by a non-engineer and executable by anybody with Docker.

```yaml
services:
  api:
    build: .
    ports: ["8080:8000"]
    environment:
      DATABASE_URL: postgres://app:app@db:5432/app
      REDIS_URL: redis://cache:6379/0
    depends_on:
      db: { condition: service_healthy }
    healthcheck:
      test: ["CMD", "curl", "-fsS", "http://127.0.0.1:8000/healthz"]
      interval: 10s
      timeout: 3s
      retries: 3
  worker:
    build: .
    command: ["python", "-m", "app.worker"]
    environment:
      DATABASE_URL: postgres://app:app@db:5432/app
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app
    volumes: ["db-data:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      retries: 10
  cache:
    image: redis:7-alpine
volumes:
  db-data:
```

Six things are happening here, and each one is a lesson in its own right.

## 1. Names are addresses

`postgres://app:app@db:5432/app` works because Compose creates a network where `db` resolves. No IPs, no host file editing. When you add a service, you add a name.

## 2. `depends_on` is not readiness

By default, `depends_on` waits for the container to start, not to be ready. Postgres takes a second or two to accept connections; the API that starts too early crashes, restarts, and eventually works — which hides the problem until a slower machine appears.

`condition: service_healthy` with a real healthcheck is the fix. It is two lines and removes a whole class of "it works on my laptop".

## 3. Healthchecks are part of the definition

A healthcheck is a small command the runtime runs inside the container. It must be fast, dependency-aware, and honest. `curl -fsS http://127.0.0.1:8000/healthz` is better than "is the process running", because a process can be alive and useless.

What it must not do: check a downstream dependency the service can survive without, or hit a paid API on every check. A healthcheck that fails during a partner outage will restart your service for no reason.

## 4. Environment in the file, secrets somewhere else

For a laptop, inline environment variables are fine, and everyone knows they are not secrets. For anything shared, use an env file that is gitignored:

```yaml
    env_file: .env.local
```

and commit a `.env.example` with the keys and no values. That one file is the difference between a new engineer starting in ten minutes and starting in a day.

## 5. Volumes for anything you would miss

The database volume is named, so `docker compose down` does not destroy data and `down -v` does. Say which one you mean in the README, in bold. People have lost a week of work to the second command.

## 6. One file, three uses

The same file serves development, a demo, and a small single-machine deployment. That is the honest scope of Compose. It is not a scheduler: no multi-node placement, no rolling updates with readiness gates, no self-healing across hosts. Do not let a customer believe otherwise.

## Overrides, so development stays fast

```yaml
# compose.override.yaml — merged automatically in development
services:
  api:
    build:
      context: .
      target: dev
    volumes:
      - .:/app          # live reload
    command: ["python", "-m", "app", "--reload"]
```

The base file stays close to production; the override adds the developer conveniences: a bind mount, a reloader, a debug port. Do not put the reloader in the base file. Someone will deploy it.

## A healthcheck script worth copying

```bash
#!/bin/sh
# /usr/local/bin/healthcheck.sh
set -eu
curl -fsS --max-time 2 http://127.0.0.1:8000/healthz >/dev/null || exit 1
```

Exit 0 means healthy. Anything else marks the container unhealthy, and with `depends_on` conditions, that scheduling decision propagates.

## The Compose audit

Run this on a client's file before you change anything:

1. **Are dependencies gated on health?** Any `depends_on` without a condition is a race.
2. **Is any port published on `0.0.0.0` that should be internal?** A database published to the host is a data breach waiting for a scan.
3. **Are volumes named?** A bind mount for a database is a platform-specific bug.
4. **Is there an `.env.example`?** If not, onboarding is oral tradition.
5. **Does `docker compose up` work from a clean checkout?** Try it. The answer is often no, and it is the most valuable thing you will fix all week.

## What Compose cannot tell you

It cannot tell you how the service behaves when a node dies, how two instances share a session, or what happens when the database is slow. Those are design questions, and they need the platform's real deployment, not a laptop. Compose is the front door; the production design is another document.

:::resources
WATCH | Docker Compose tutorial | https://www.youtube.com/results?search_query=docker+compose+tutorial+multi+container | 30 min; services, networks, volumes, overrides
WATCH | Docker healthchecks and depends_on | https://www.youtube.com/results?search_query=docker+compose+healthcheck+depends_on+condition | 15 min; the readiness gate, demonstrated
READ | Compose file reference | https://docs.docker.com/reference/compose-file/ | every key, with its meaning
:::

:::practice "Make onboarding take ten minutes"
1. Take any two-service project and write a compose file with a healthcheck on the database and a `service_healthy` condition on the app.
2. Write `.env.example`, a `README` quickstart, and a seed script that creates one row of data.
3. Delete every container and volume, then follow your own README from scratch with a timer. Fix whatever made you cheat.
:::

:::checklist
- My `depends_on` waits for health, not for start.
- No database port is published to the world.
- Volumes are named, and the README says which command destroys data.
- `docker compose up` works from a clean checkout, and I have timed it.
:::
