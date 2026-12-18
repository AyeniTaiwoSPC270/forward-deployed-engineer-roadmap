# 2 · Images as layered build artefacts

> An image is not a folder. It is a stack of diffs and an index, addressed by content, and the day you understand that is the day image size stops being a mystery.

## What is actually stored

An image is three things:

1. **A config JSON**: environment, entrypoint, working directory, the ordered list of layer digests, and history.
2. **A manifest**: which config and which layers, with their media types and sizes.
3. **Blobs**: the layers themselves, each a tar archive, each addressed by the SHA-256 of its content.

The tag is a fourth thing: a pointer in a registry from a name like `app:1.4.2` to a manifest digest. The digest never changes. The tag can, silently, and that is the source of a whole family of incidents.

```bash
docker image inspect app:1.4.2 --format '{{.Id}}'
docker manifest inspect registry.example.com/app:1.4.2 | head -30
```

## Layers are diffs, and diffs are permanent

Each Dockerfile instruction that changes the filesystem creates a layer. Layers are read-only and immutable. The container gets one writable layer on top.

The consequence that catches everyone: **deleting a file in a later layer does not remove it from the image.** The bytes stay in the earlier layer, and the image stays fat.

```dockerfile
RUN curl -o big.tar https://example.com/big.tar
RUN tar -xf big.tar && make install && rm -rf big.tar   # the tar is still there
```

The fix is one instruction, so it is one layer:

```dockerfile
RUN curl -o big.tar https://example.com/big.tar \
 && tar -xf big.tar \
 && make install \
 && rm -rf big.tar
```

Everything that creates then deletes must live in the same `RUN`.

## The cache is the reason build order matters

The builder reuses a layer if the instruction and its inputs are unchanged. Change one line and every following layer is rebuilt. So order instructions from least to most frequently changed:

```dockerfile
FROM python:3.12-slim
WORKDIR /app

# 1. dependencies: change rarely
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. source: changes every commit
COPY . .

CMD ["python", "-m", "app"]
```

With that order, an everyday code change rebuilds from the `COPY . .` line onward: fast. With `COPY . .` first, every commit reinstalls every dependency: slow, and the pipeline gets slower as the project grows.

`COPY` also has a cache trap: the builder hashes file *contents* and metadata. A file touched by a build script invalidates the layer even if nothing meaningful changed. A `.dockerignore` that excludes `.git`, `node_modules`, logs and test output keeps both the cache and the context small.

## What belongs in an image

An image is a build artefact. Treat it like a compiled binary.

**In:** the application code, its runtime, its dependencies at exact versions, and a default configuration that is safe.

**Out:** secrets, environment-specific config, data, tests you do not run in production, build tools, the git history, and anything that differs per environment.

If a value differs between staging and production, it is configuration, not an image. If it must not be published, it is a secret, not an image layer. Publish one image per commit and configure it per environment — that is the rule that keeps "works in staging" from being a separate build.

## Tags, digests, and the mutability problem

Three tagging habits, in order of quality:

| Habit | Example | What it gives you |
|---|---|---|
| tag by commit | `app:git-9f21c4e` | traceable to source, immutable in practice |
| tag by digest | `app@sha256:…` | exactly one artefact, forever |
| tag by floating name | `app:latest` | nothing. It is a pointer that moves |

A pipeline should push a commit-derived tag, record the digest, and deploy the digest. When an incident review asks "what exactly was running", a digest is an answer and a tag is a rumour.

`latest` is not evil, it is just not information. Use it only for a local convenience tag you never deploy.

## Reading someone else's Dockerfile

Four passes, each with one question.

1. **What is the base?** `FROM` lines. A huge or unpinned base (`node:latest`) is the first risk: it changes under you.
2. **What gets installed, and does it stay?** Look for build tools installed in the runtime stage. That is size and attack surface.
3. **What runs as PID 1?** Look at `USER` and the final `CMD`/`ENTRYPOINT`. Root, and a shell wrapper that eats signals, are the two classic faults.
4. **What is copied in?** `COPY . .` after a `.env` file, or a copied `.git`, tells you what is in the image that should not be.

A five-minute read with those four questions finds most of what a security review would find a week later.

## The size audit you can do in a minute

```bash
docker history --no-trunc app:1.4.2 | head -20        # which layer is big
docker run --rm -it --entrypoint sh app:1.4.2 -c 'du -xh -d1 / | sort -h | tail'
```

Then answer: what is the largest layer, is it the application or the base, and would a smaller base break anything? Most first-time audits find 60–80% is the base image and package caches.

:::resources
WATCH | Docker image layers explained | https://www.youtube.com/results?search_query=docker+image+layers+explained+overlay2 | 20 min; what each layer is and how they stack
WATCH | Dockerfile best practices | https://www.youtube.com/results?search_query=dockerfile+best+practices+multi-stage | 30 min; cache order, size, and users
READ | Building best practices | https://docs.docker.com/build/building/best-practices/ | the official list, worth one careful read
:::

:::practice "Audit an image you own"
1. Build the smallest app you have, then run `docker history` and list the three largest layers with their sizes.
2. Reorder the Dockerfile so dependencies are installed before the source is copied. Measure the rebuild time for a one-line code change, before and after.
3. Create a layer that deletes a 50 MB file, prove the image did not shrink, then fix it by merging the instructions.
:::

:::checklist
- I can name the three parts of an image and the fourth thing a tag is.
- I know deleted files stay in earlier layers.
- I order my Dockerfile least-to-most volatile.
- I deploy a digest, not a floating tag.
:::
