# 21 · Configuration and secrets

> The same image should run in three environments. Everything that differs belongs in configuration, and everything that must not leak belongs in a secret store.

## Three kinds of setting

| Kind | Example | Where it goes |
|---|---|---|
| Build-time constant | library version, compile flag | the image |
| Environment configuration | database host, log level, feature flag | environment variables or a config file per environment |
| Secret | password, token, private key | a secret store, injected at runtime |

The mistake that causes the most pain is a setting in the wrong row: a database hostname baked into an image means three images and a rebuild to change a hostname; a password in a config file means it is in a repository.

## Twelve-factor, the part that matters

Configuration lives in the environment. That means: no environment names in code (`if env == "prod"`), no config files that are committed with real values, and one artefact promoted through environments.

```bash
# /etc/app/app.env — mode 600, owned by app
DB_HOST=app-db.internal
DB_PORT=5432
LOG_LEVEL=info
FEATURE_NEW_UI=false
```

Read it with a validated loader, not with `os.environ["X"]` scattered through the code:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    db_host: str
    db_port: int = 5432
    log_level: str = "info"

settings = Settings()   # fails at startup, loudly, if db_host is missing
```

Failing at startup is the feature. A service that starts with a missing setting and fails an hour later on the first request has moved a configuration error into an incident.

## Secrets, ranked

1. **A managed secret store with short-lived credentials** — Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager. The application fetches at startup or assumes a role.
2. **An injected file** mounted at `/run/secrets/x`, mode 600.
3. **An environment variable** — acceptable, but visible in `/proc/PID/environ`, in `docker inspect`, and in crash reports.
4. **A config file in the image** — never.
5. **A secret in the repository or in the CI logs** — this is the incident.

Whatever you choose, the secret must be rotatable without a code change. If rotating a password requires a rebuild and a deploy, it will not be rotated.

## The three rules that stop leaks

**Rule one: never log a secret.** Redact at the logger (chapter 7), and test the redaction.

**Rule two: never put a secret in a command line.** It appears in `ps`, in shell history, and in the process table for every user on the host.

```bash
# wrong
mysql -u app -p'Hunter2!' db
# right
mysql --defaults-extra-file=/etc/app/mysql.cnf db   # mode 600
```

**Rule three: rotate on any suspicion.** A secret in a screenshot, a pastebin, a support ticket, or a colleague's laptop is already compromised. Rotating is cheap; not rotating is a decision you may have to explain.

## Scanning, because humans miss things

```bash
# pre-commit, locally
pip install detect-secrets
detect-secrets scan > .secrets.baseline

# in CI, on every push
gitleaks detect --source . --verbose
trivy fs --scanners secret .
```

A scan in CI is the only control that catches the secret a tired engineer commits at 23:00. Add it before the code review, so the review never sees it.

If a secret is already in git history, rotating it is mandatory and rewriting history is optional. Rotate first: history rewriting does not un-leak a value that has been cloned.

## Configuration drift, and how to see it

Three environments will diverge. That is normal and dangerous. You keep it manageable with two practices:

- **One source of truth.** Config in a repository (or a parameter store) with a review, not typed into a console by hand. If it must be typed, record it.
- **A diff script.** Compare the effective config of staging and production weekly and read the differences.

```bash
diff <(ssh staging 'env | sort' ) <(ssh prod 'env | sort')
```

Yes, it prints secrets. Run a redacted version, comparing keys not values, and only the keys whose values should match.

## Feature flags, briefly

A flag is configuration that changes behaviour. It lets you deploy code without releasing it. Two rules keep flags from becoming a second codebase: every flag has an owner and an expiry date, and flags are removed after the release settles. A system with 200 permanent flags is unreadable and untestable.

## The startup check

Every service should do this at boot and log the result:

1. Required settings present and well-formed (fail fast).
2. Secret fetched successfully (log the key name, never the value).
3. Dependency reachable (with a timeout).
4. Print the version/commit and the environment name.

That four-line log entry answers "which version is running where, with what configuration" — the first question of every incident review.

:::resources
WATCH | The Twelve-Factor App Explained | https://www.youtube.com/results?search_query=twelve+factor+app+explained | 25 min; config, secrets, and deployment
WATCH | Secrets Management Explained | https://www.youtube.com/results?search_query=secrets+management+explained+vault | 30 min; stores, rotation, injection
READ | OWASP — Secrets Management Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | the checklist you will reuse
:::

:::practice "Make a leak, find a leak"
1. Commit a fake secret to a scratch repository and catch it with `gitleaks` in a pre-commit hook.
2. Show a secret in `/proc/PID/environ` and in `ps` output. Then fix both by using a file.
3. Write a settings loader that fails at startup on a missing variable, and prove the failure message names the variable.
4. Add the four-line startup log to a service and read it after a restart.
:::

:::checklist
- I know the three kinds of setting and where each lives.
- Rotation does not need a rebuild.
- I never put a secret in a command line or a log.
- Secret scanning runs in CI, before review.
- My services log version, environment and config health at boot.
:::
