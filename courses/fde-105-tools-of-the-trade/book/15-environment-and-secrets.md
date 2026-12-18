# Environment variables, secrets, and a setup that survives

> Configuration is everything that differs between your laptop, the test server and the customer's machine. If it lives in code, you have three programs pretending to be one.

## The three places a value can live

Every setting in a program comes from one of three places, and choosing the wrong one is a category error that shows up months later.

**In the code** is right for things that never differ: the number of days in a week, the name of a table that is part of the schema, a constant that defines a protocol. If changing it would require a code review, it belongs here.

**In configuration** is right for things that differ per environment: the database host, the port, the log level, the feature flag, the API base URL. These change without a code change, often without a deploy.

**In secrets** is right for credentials: passwords, tokens, private keys, connection strings that embed a password. Secrets are configuration with an extra rule: they must never be committed, never logged, never printed in an error, and never baked into an image.

The failure mode is a value that drifts between categories. A database password pasted into a test file is a secret in the code. A hard-coded staging URL that someone edits by hand before a release is configuration in the code. Both work until they do not, and both are found by an audit rather than a test.

## Environment variables, precisely

An environment variable is a string in a process's environment, inherited by its children. That inheritance is the useful part and the dangerous part.

```bash
$ export API_URL=http://localhost:8000
$ python -c 'import os; print(os.environ["API_URL"])'
http://localhost:8000
$ bash -c 'echo $API_URL'          # children inherit
http://localhost:8000
```

Three properties matter. Everything is a **string**: `PORT=8000` is not a number until you parse it, and `DEBUG=false` is a non-empty string and therefore true in `if os.environ.get("DEBUG")`. Parse at the boundary, once, into a typed settings object. Everything is **process-local**: setting a variable in one terminal does not affect another, which is exactly what you want and a constant source of "but it works in my shell". And everything is **visible**: any process that can read `/proc/<pid>/environ` on Linux, any crash reporter, any `print(os.environ)`, any child process sees it. An environment variable is private in the sense that a diary is private, not in the sense a vault is.

The naming convention that has stuck is `SCREAMING_SNAKE_CASE` with a prefix: `APP_DATABASE_URL`, `STRIPE_SECRET_KEY`. The prefix prevents collisions with the hundred variables the operating system and your tooling already set, and it makes `env | grep APP_` a useful command.

## `.env` files and the one rule

A `.env` file is a local convenience: a list of `KEY=value` lines that your program or your tooling loads into the environment at startup.

```bash
# .env — never committed
APP_DATABASE_URL=postgresql://localhost:5432/dev
APP_LOG_LEVEL=debug
STRIPE_SECRET_KEY=sk_test_...
```

The one rule: **`.env` is gitignored, and `.env.example` is committed.** The example carries every key with a safe placeholder and a comment explaining where the real value comes from. A new engineer copies it, fills it in, and runs the app. A reviewer can see when a new required setting appears, because the example changed in the diff.

```bash
# .env.example — committed, no real values
APP_DATABASE_URL=postgresql://localhost:5432/dev
APP_LOG_LEVEL=debug
STRIPE_SECRET_KEY=sk_test_replace_me
```

Two more rules that prevent real incidents. Add `.env` to `.gitignore` *before* the first commit that could contain it, and add a check that refuses to commit a file matching `*.env` or a value that looks like a live key. Git remembers: a secret committed and then deleted is still in the history, and rotating it is the only fix. Assume any secret that touched a repository is compromised.

## Settings objects, not scattered lookups

`os.environ["X"]` in eleven files is not configuration, it is a scavenger hunt. Read the environment once, validate it, and pass a typed object.

```python
# app/settings.py
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    database_url: str
    log_level: str = "info"
    debug: bool = False

def load() -> Settings:
    url = os.environ.get("APP_DATABASE_URL")
    if not url:
        raise RuntimeError("APP_DATABASE_URL is required; copy .env.example to .env")
    return Settings(
        database_url=url,
        log_level=os.environ.get("APP_LOG_LEVEL", "info").lower(),
        debug=os.environ.get("APP_DEBUG", "").lower() in {"1", "true", "yes"},
    )
```

This does four things at once. It fails at startup with a message that names the missing variable, instead of at 3 a.m. when the first query runs. It parses booleans correctly. It gives tests a single place to inject a fake. And it makes the complete configuration of the program a list you can read in one screen, which is the beginning of a deployment document.

The same idea in other languages: `pydantic-settings` in Python if you want validation and types for free, `zod` plus `process.env` in TypeScript, `viper` or `envconfig` in Go. The library is not the point; the single boundary is.

## Shell configuration: the order that bites

Environment variables and shell startup files interact in an order that surprises almost everyone. For bash:

- A **login** shell reads `/etc/profile`, then the first of `~/.bash_profile`, `~/.bash_login`, `~/.profile`.
- An **interactive non-login** shell reads `~/.bashrc`.
- A **non-interactive** shell (a script, a CI step, `ssh host 'command'`) reads neither, unless `BASH_ENV` points at a file.

This is why `export PATH=...` added to `.bashrc` works in your terminal and not in the cron job, and why a script that relies on an alias works for you and fails in CI: aliases are not expanded in non-interactive shells at all. The durable fix is to put environment setup in one file and source it from both, or better, not to depend on shell state for anything a program needs.

`~/.bash_profile` on macOS and Git Bash often needs the line `[ -f ~/.bashrc ] && . ~/.bashrc`, because the terminal starts a login shell. On Ubuntu's desktop terminal, the default is the opposite. Two machines, two behaviours, one class of bug.

## PATH, and the version you think you are running

`PATH` is a colon-separated list of directories searched in order for a command name. `which python3` tells you which one wins. On a machine with the system Python, a Homebrew Python, a `pyenv` shim and a virtual environment, four programs answer to the same name, and the one that runs depends on the order.

```bash
$ which -a python3
/Users/you/.pyenv/shims/python3
/usr/local/bin/python3
/usr/bin/python3
```

The rule for projects: never rely on the ambient interpreter. A virtual environment makes the choice explicit, and `make setup` creates it. When something behaves impossibly — a package "installed" but not importable — run `which python3` and `python3 -c 'import sys; print(sys.executable)'` before anything else. Half of all environment bugs die at that question.

## Secrets in a real deployment

On your laptop, `.env` is fine. In production, it is usually the wrong mechanism, because filesystem contents end up in images, backups and support bundles. The ladder, from least to most robust:

1. **Environment variables injected by the platform** (a container platform's secret store, a systemd `EnvironmentFile` with restrictive permissions). Simple, and visible to every process in the container.
2. **A secrets manager** (cloud parameter store, Vault, 1Password CLI, SOPS-encrypted files in the repo). The application fetches at startup with an identity, and rotation does not require a redeploy.
3. **Short-lived credentials** issued per workload. The strongest, and the most work.

Whatever the mechanism, three habits matter more than the choice. Never log a secret: redact known keys in the logging formatter, and never log the whole environment. Never put a secret in a URL that gets logged: `?api_key=` ends up in access logs and browser history. And rotate on a schedule you have actually tested, because a rotation procedure nobody ran is a document, not a capability.

## The test

The same test as the last chapter, sharpened: clone the repository on a machine that has never seen it, copy `.env.example` to `.env`, fill in the values from the README, and run `make test`. If that fails, the project has an environment bug, and it will fail for the customer too.

:::practice "Make configuration explicit"
1. Take a script you wrote that reads three settings. Move them into a `.env` file and a settings loader that fails with a named message when one is missing.
2. Add `.env` to `.gitignore` and commit `.env.example` with placeholders.
3. Break it deliberately: delete `.env`, run the program, and confirm the error names the missing key rather than raising `KeyError` deep in a library.
4. Run `env | grep -i key` and decide whether you would be comfortable with that output in a screenshot.
5. Search your repositories for `password`, `secret`, `token` and `api_key`. For each hit, decide: remove, move to `.env`, or rotate.
6. Write the three-line deployment note: which variables are required, where their values live in production, and who can read them.
:::

:::resources
WATCH | Environment variables, secrets, and a setup that survives — lecture (search: linux command line git) | https://www.youtube.com/results?search_query=linux+command+line+git+environment+variables+secrets+setup+survives | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I know which of my values are code, which are configuration, and which are secrets.
- `.env` is ignored, `.env.example` is committed, and startup fails loudly on a missing key.
- I can explain why `.bashrc` does not run in a cron job.
:::
