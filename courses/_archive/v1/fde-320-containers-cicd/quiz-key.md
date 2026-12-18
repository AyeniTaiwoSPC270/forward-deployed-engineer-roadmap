# FDE-320 · Answer Key

## `Q1` (10 × 1)

1. Any change to a layer's inputs (a copied file's content, a changed command, a base image). Copying the whole repo before installing dependencies means any code edit busts the dependency layer, so pip reinstalls every build.
2. An image is the immutable filesystem + metadata; a container is a running (or stopped) instance of an image, with its own writable layer.
3. Volume: managed by Docker, portable, correct for database data. Bind mount: a host path mapped in, correct for live code in development.
4. The container's life is the main process's life; when PID 1 exits, the container stops. Use a long-running process as the entrypoint, not a script that returns.
5. Killed by SIGKILL — usually the OOM killer, or `docker stop` after the grace period.
6. It actively runs a check inside the container and marks the container unhealthy; `depends_on` only waits for the container to start, not to be ready.
7. A container escape or a compromised process should not have root on the host; also required by many cluster policies. Prove it with `docker inspect --format '{{.Config.User}}'`.
8. Any three: `ARG`/`ENV` with the value in the Dockerfile, secrets baked into a layer (visible in `docker history`), `echo $SECRET` in a CI step (masking failed), `.env` copied in, secrets in the image metadata.
9. It moves: the same tag points at different images over time, so a deploy is not reproducible. Pin a digest or an immutable version tag.
10. That the dependency's healthcheck passed before starting this service. Not that the dependency will stay healthy, and not that migrations ran.

---

## `E1` (15)

**Part A (8, 2 each):** pin the base (`python:3.12-slim@sha256:…`) — reproducibility and smaller surface; copy `requirements.txt` and install before `COPY . .` — the dependency layer caches and builds take seconds not minutes; add a non-root `USER` — least privilege; add `.dockerignore` — smaller context, no secrets or `.git` in the image.

**Part B (7):** 3 for the correct error line, 2 for the failing step, 1 for real-vs-infrastructure, 1 for the fix.

**Total 15.** Below 10 → redo `A1` after reading Docker's best-practices page.
