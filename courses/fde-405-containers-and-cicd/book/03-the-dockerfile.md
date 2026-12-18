# 3 · The Dockerfile: cache, order and the instruction that matters

> There are fifteen instructions. Four of them decide whether your builds are fast, small, and correct. The rest are typing.

## The four that matter

**FROM** — the base. Pin a version, prefer a slim or distroless base you understand, and expect a security review to ask why that base.

**RUN** — happens at build time. Every `RUN` is a layer, so merge related commands and clean up in the same one. `RUN` is where the size and the cache are won or lost.

**COPY** — brings files in. Order decides cache behaviour. `.dockerignore` decides what can even be sent.

**CMD / ENTRYPOINT** — how the container starts, and therefore what receives signals. This is the instruction that causes the most production mystery.

Everything else (`ENV`, `ARG`, `WORKDIR`, `USER`, `EXPOSE`, `HEALTHCHECK`, `LABEL`, `VOLUME`, `SHELL`, `ONBUILD`, `STOPSIGNAL`) is supporting cast. Learn them once, then stop thinking about them.

## CMD, ENTRYPOINT, and the shell form trap

```dockerfile
CMD python -m app          # shell form: /bin/sh -c "python -m app"
CMD ["python", "-m", "app"]  # exec form: python is PID 1
```

Shell form starts `/bin/sh`, which starts your program as a child. The runtime sends SIGTERM to PID 1, which is the shell. Many shells do not forward signals; your process keeps running, ignores the shutdown, and is killed hard after the grace period. In-flight requests die. Writes are lost.

Exec form makes your program PID 1, so it receives SIGTERM and can finish. That is why almost every production Dockerfile uses JSON arrays.

The exception worth knowing: a program that is not written to handle signals (some interpreted scripts) needs a tiny init, such as `tini`, as PID 1:

```dockerfile
ENTRYPOINT ["/sbin/tini", "--", "python", "-m", "app"]
```

`docker run --init` does the same thing without changing the image. Either way, the question to answer is: **who is PID 1, and what does it do when it gets SIGTERM?**

## A Dockerfile you can defend

```dockerfile
# syntax=docker/dockerfile:1.7
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

FROM base AS deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM base AS runtime
RUN useradd --create-home --uid 10001 app
COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --chown=app:app . .
USER app
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["python", "-m", "app"]
```

Why each line is there:

- **unbuffered output**: logs appear when they happen, not when the buffer fills. A container whose logs are empty during an incident is usually missing this.
- **no bytecode**: less clutter, smaller layer.
- **deps stage**: dependencies cached separately from source.
- **non-root user**: the single highest-value security line in the file.
- **`--chown`**: files owned by the user that will run them.
- **healthcheck**: the runtime can tell "running" from "working".
- **exec form**: signals reach the application.

## ARG versus ENV, and the secret mistake

`ARG` is available during the build. `ENV` is baked into the image and visible at runtime.

Neither is a place for secrets. `ARG DB_PASSWORD` is visible in `docker history` and in the build cache. Anyone who can pull the image can read it. Secrets arrive at runtime, from a secret store or the platform, not from the build.

```dockerfile
# wrong, and still common
ARG API_KEY
ENV API_KEY=$API_KEY
```

What `ARG` is good for: a version, a target platform, a build flag. Anything you would put in a commit.

## The cache, precisely

The builder checks each instruction against a cache key. If the instruction text and its inputs match, it reuses the layer. `RUN` cache keys include the command and the parent layer. `COPY` keys include a checksum of the copied files.

Three practical rules follow:

1. **Copy lockfiles first, then install, then copy source.**
2. **Use a cache mount for package managers**, so the download cache survives between builds:
   ```dockerfile
   RUN --mount=type=cache,target=/root/.cache/pip pip install --no-cache-dir -r requirements.txt
   ```
3. **Never `COPY . .` before installing.** One changed README invalidates every dependency.

In CI, the cache is often empty on a fresh runner. That is why remote cache (chapter 14) exists: it makes the local build speed and the pipeline speed the same thing.

## What a reviewer will ask

Five questions, in this order. Have answers before the review, not during it.

1. Why this base image, and how do you get security updates for it?
2. Is the container non-root, and can it run with a read-only root filesystem?
3. What happens to in-flight requests when the container stops?
4. How big is the image, and what is the largest layer?
5. Where do the build tools go, and what is left in the runtime stage?

If a Dockerfile cannot survive those five, no amount of labels or comments will save it in front of a client's security team.

## The instruction you should almost never use

`VOLUME` in a Dockerfile looks convenient and causes a subtle problem: it makes the runtime create an anonymous volume on first run, which then persists and accumulates, and it silently changes where data goes. Declare volumes in the compose file or the platform manifest, where a human can see and name them.

Similarly, avoid `ONBUILD`. It makes a base image do things to other people's builds. Convenience now, confusion later, and it is nearly impossible to debug when it goes wrong.

:::resources
WATCH | Dockerfile CMD vs ENTRYPOINT | https://www.youtube.com/results?search_query=dockerfile+cmd+vs+entrypoint+explained | 15 min; the shell form trap, clearly shown
WATCH | Docker build cache explained | https://www.youtube.com/results?search_query=docker+build+cache+layer+caching+explained | 25 min; cache keys and invalidation
READ | Dockerfile reference | https://docs.docker.com/reference/dockerfile/ | the instruction list you will keep coming back to
:::

:::practice "Break the shutdown, then fix it"
1. Write a small HTTP server that finishes in-flight requests on SIGTERM. Containerise it with shell-form `CMD`, deploy it, and send SIGTERM during a slow request. Watch the request die.
2. Change to exec form and repeat. Record the difference.
3. Add `--init` to the run command as a third variant. Explain in one sentence why it also works.
:::

:::checklist
- I use exec form and can say who PID 1 is in my image.
- I know `ARG` and `ENV` are both visible, and neither holds a secret.
- Dependencies are cached before source is copied.
- My container runs as a non-root user.
:::
