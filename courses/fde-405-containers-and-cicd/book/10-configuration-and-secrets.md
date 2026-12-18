# 10 · Configuration and secrets in a container

> One image, many environments. The moment a value is baked into an image, you have two builds to test and one of them is a lie.

## The line between config and secret

**Configuration** is anything that differs between environments and does not grant access: a URL, a feature flag, a log level, a timeout, a bucket name.

**A secret** is anything that grants access: a password, an API key, a private key, a token.

The handling differs in four ways: secrets must not be in git, must not be in the image, must not be in logs, and must be rotatable without a rebuild. Configuration may live in git, and should, because a configuration change that lives only in someone's memory is a future outage.

## Config: environment variables, files, or flags

| Method | Good for | Trouble |
|---|---|---|
| environment variables | small scalars: URLs, flags, timeouts | awkward for multi-line values, visible in inspect, inherited by child processes |
| config files | many values, nested structure, reviewed diffs | need a mount and a restart policy |
| command-line flags | values that must be visible in `docker ps` | awkward beyond three or four |
| config service / platform | values that change while running | one more dependency that can be down |

The rule of thumb: **environment for deployment-specific scalars, a mounted file for anything with structure, and a secret store for anything that grants access.**

## How env vars leak

They leak constantly, and every leak vector is boring.

- `docker inspect` shows the environment of every running container.
- A crash handler that prints the environment writes it to your log store.
- A child process, a shell, or a diagnostic tool inherits them.
- A `ps e` on the host shows them on some platforms.
- `docker history` shows any `ENV` set at build time.

That is why a secret in an environment variable is a compromise waiting for log access, and why "we put it in an env var, so it is fine" is not an answer a security review accepts.

## The four ways secrets actually reach a container

**1. A mounted file from a secret store.** The orchestrator injects a file at `/run/secrets/db_password`. The application reads it at start. Nothing appears in `inspect`, and audits can see the mount.

```yaml
# compose, development only
services:
  api:
    secrets: [db_password]
secrets:
  db_password:
    file: ./secrets/db_password.txt   # gitignored
```

```python
def read_secret(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read().strip()
```

**2. The platform's secret objects.** Kubernetes `Secret` volumes, mounted as files, ideally with a short-lived token from an external provider rather than a static value committed to the cluster.

**3. Workload identity, so there is no secret.** The container's identity is attested by the platform, and a cloud role is assumed for a short period. Nothing to leak, nothing to rotate. This is the correct answer for cloud access and worth the setup.

**4. An external secret manager read at startup.** Vault, SOPS, or a cloud secret service. Costs a dependency; buys central rotation and audit.

What is not on the list: an env var in the compose file, a value in the Dockerfile, a `.env` committed by accident, a secret in a CI variable marked "hidden" but printed by a debug flag. Every one of those has been in a real incident.

## Rotation, and why it changes the design

A secret you cannot rotate is a secret you will keep for years, and a secret kept for years is in more places than you know.

Rotatable secrets need three properties:

- **Two keys valid at once** during the change, so nothing breaks mid-rotation.
- **A reload path** that does not need a rebuild — a restart, a signal, or a file watch.
- **A recorded procedure** with the person, the date, and the proof it worked.

Write the rotation procedure in the runbook. The test is: can someone other than you rotate this while you are on holiday?

## The configuration review

Five questions when you meet a new service:

1. What differs between environments, and where is each difference stored?
2. Is any secret in git history, now or ever? (`git log -S 'password' --oneline` is a two-second start.)
3. Which secrets reach the app, by which mechanism, and who can read them?
4. Can each one be rotated, by whom, and how fast?
5. If the app logs its environment on a crash, what would leak?

Answers four and five are the ones that separate a deployment you would trust from one you would not.

## A safe configuration loader

```python
import os
from dataclasses import dataclass

def required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"missing required configuration: {name}")
    return value

def secret_file(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip()
    except FileNotFoundError:
        raise SystemExit(f"missing secret file: {path}")

@dataclass(frozen=True)
class Config:
    database_url: str
    log_level: str
    db_password: str

def load() -> Config:
    return Config(
        database_url=required("DATABASE_URL"),
        log_level=os.environ.get("LOG_LEVEL", "info"),
        db_password=secret_file("/run/secrets/db_password"),
    )
```

Fail at start, loudly, with the name of what is missing. A service that starts with an empty password and fails at the first request has moved a configuration error into a production incident.

## What to say to a client

> The image is the same in every environment. Configuration arrives as environment variables; the
> three secrets arrive as files from the secret store and are never written to disk or logs. All
> four can be rotated without a rebuild; the runbook has the procedure and the test.

One paragraph, and it answers the question their security review will ask, in their words.

:::resources
WATCH | Docker secrets and environment variables | https://www.youtube.com/results?search_query=docker+secrets+vs+environment+variables+best+practice | 20 min; why files beat env
WATCH | Kubernetes secrets explained | https://www.youtube.com/results?search_query=kubernetes+secrets+external+secrets+operator+explained | 25 min; mounted files, and the better options
READ | Secrets in Compose | https://docs.docker.com/compose/how-tos/use-secrets/ | the file-mount pattern, concretely
:::

:::practice "One image, two environments"
1. Make an app read `DATABASE_URL` from the environment and the database password from `/run/secrets/db_password`.
2. Run it twice with different environment files and the same image. Prove with `docker image ls` that the digest is identical.
3. Add a startup log line that prints the config keys and never the values, and check the log.
:::

:::checklist
- I can say which of my values are config and which are secrets.
- No secret is in my Dockerfile, my compose file, or my git history.
- Secrets arrive as files or via workload identity.
- Every secret I own has a rotation procedure someone else could follow.
:::
