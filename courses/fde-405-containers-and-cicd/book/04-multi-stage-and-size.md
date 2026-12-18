# 4 · Multi-stage builds and images that stay small

> Image size is not vanity. It is pull time in a deployment, disk on every node, and a long list of packages a security reviewer has to approve.

## Why multi-stage exists

The tools that build software are not the tools that run it. A compiler, a package manager's cache, a test runner, and the git history are all needed at build time and are all useless — or dangerous — at runtime.

A multi-stage build uses one stage to build and another to run, and copies only what is needed across.

```dockerfile
# stage 1: build
FROM golang:1.23 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -o /out/api ./cmd/api

# stage 2: run
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/api /api
USER nonroot:nonroot
ENTRYPOINT ["/api"]
```

The result is a few megabytes instead of a gigabyte, with no compiler, no shell, and nothing to install. For an interpreted application the same idea moves the dependency installation into a stage and copies the site-packages across, which chapter 3 already showed.

## What "size" costs you

| Cost | Where it shows up |
|---|---|
| pull time | a deploy that takes 4 minutes instead of 20 seconds |
| node disk | nodes fill, and the platform evicts pods |
| cache pressure | fewer images fit in the registry cache, so more pulls |
| attack surface | every package is a CVE you have to answer for |
| review time | a security team that must approve each layer's contents |

The pull-time effect is the one clients notice. On a slow link — a customer's office, a shared VPN — a 1.2 GB image can take longer to pull than the service takes to start, and a rolling deploy becomes a 20-minute outage with a healthy application behind it.

```bash
docker build -t app:small .
docker image ls app:small
docker run --rm --entrypoint sh app:small -c 'du -sh /' 2>/dev/null || echo "no shell: that is a feature"
```

## Choosing a base: the honest trade

| Base | Size | Gives you | Costs you |
|---|---|---|---|
| `ubuntu` / `debian` | 70–120 MB | familiarity, a shell, apt | size, packages you do not need, CVEs |
| `-slim` variants | 30–80 MB | most of the above, trimmed | some tools missing |
| `alpine` | 5–10 MB | small, fast pulls | musl libc surprises, weak defaults for DNS |
| `distroless` | 2–20 MB | almost nothing to attack | no shell, harder to debug |
| scratch | bytes | the minimum | you supply everything, including CA certificates |

The rule for a client environment: pick the smallest base that does not make the team's life worse. A distroless image with no shell is excellent until an engineer needs to look inside at 03:00; then it is `kubectl debug` with an ephemeral container, which works but must be known before it is needed.

Write the choice down in the README with one sentence of reason. A base image that nobody can justify becomes a base image nobody dares change.

## What to leave out

- **The git directory.** `COPY . .` after a `.gitignore` that excludes nothing ships your history, and sometimes your old secrets.
- **Test-only dependencies.** Split `requirements.txt` and `requirements-dev.txt`.
- **Compilers and headers.** Runtime needs shared libraries, not `gcc`.
- **Caches.** `pip`, `npm`, `apt` and `go` caches belong in a build stage or a cache mount.
- **Docs and examples** in a runtime image, unless the image is a tool.
- **Anything ephemeral**: logs, coverage reports, `.env` files.

`.dockerignore` is the tool, and it is not optional:

```
.git
.github
node_modules
__pycache__
*.pyc
.pytest_cache
coverage
*.log
.env*
```

Two of those lines prevent a secret leak. `COPY . .` with a stray `.env` is the most common way a credential reaches a registry, and the image stays in that registry long after the leak is fixed.

## Debugging a fat image

Work from evidence, not guesses.

```bash
docker history --no-trunc app:fat | sort -k5 -h | tail -5      # the biggest layers
docker sbom app:fat | head -50                                 # what is inside, package by package
docker run --rm -it --entrypoint sh app:fat -c 'du -xh -d1 / | sort -h | tail -10'
```

Common findings, in order of frequency: the base image, a package cache, build tools left in the runtime layer, a copied data file, and duplicated dependencies from a bad layering order.

Fix one at a time and measure after each. A size reduction that breaks a build on a customer's machine is not a win, and you will not be thanked for the 300 MB you saved.

## The size budget

Set one, and enforce it in the pipeline:

```bash
size=$(docker image inspect app:ci --format '{{.Size}}')
[ "$size" -lt 400000000 ] || { echo "image is $((size/1000000)) MB, budget is 400 MB"; exit 1; }
```

A budget turns a slow drift into a failed build with a reason. Without it, images grow by 5 MB a month for two years and nobody notices until a deploy times out.

## When multi-stage is the wrong answer

If the build takes two minutes and the image is 200 MB with no compilers in it, splitting the Dockerfile adds complexity for little gain. The test is: does the build stage contain anything the runtime should not have? If no, one stage is honest.

The mistake to avoid is cargo-culting a four-stage build into a project that installs one library, then spending a day debugging a missing shared library. Complexity must be bought with a measured problem.

:::resources
WATCH | Multi-stage Docker builds | https://www.youtube.com/results?search_query=multi+stage+docker+build+tutorial | 25 min; build stage, runtime stage, copy
WATCH | Distroless container images | https://www.youtube.com/results?search_query=distroless+container+images+explained | 20 min; what you give up and why
READ | Multi-stage builds | https://docs.docker.com/build/building/multi-stage/ | the reference, with examples
:::

:::practice "Halve it, then prove it still works"
1. Take an image over 500 MB and record `docker history` and the total size.
2. Convert it to a multi-stage build, moving dependencies into a stage and dropping the toolchain from the runtime.
3. Prove the new image still serves a request, then write three lines: original size, new size, and the pull time you measured for each on a cold cache (`docker rmi` first).
:::

:::checklist
- I can say what my build stage contains that the runtime must not.
- I have a `.dockerignore` that excludes `.git`, caches and `.env*`.
- I know the size of my image and why it is that size.
- My pipeline fails if the image grows past a number I chose.
:::
