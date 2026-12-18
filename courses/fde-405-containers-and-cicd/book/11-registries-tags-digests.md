# 11 · Registries, tags and digests

> A tag is a name somebody can change. A digest is a fact. Deploy the fact.

## What a registry is

A registry is a content-addressed blob store with an HTTP API and an authorisation model. It holds:

- **blobs**: layers and configs, named by the SHA-256 of their content;
- **manifests**: which blobs make an image;
- **tags**: pointers from a human-readable name to a manifest digest;
- **an auth model**: who may push to which repository, and who may pull.

```bash
docker tag app:ci registry.example.com/team/app:git-9f21c4e
docker push registry.example.com/team/app:git-9f21c4e
docker inspect --format '{{index .RepoDigests 0}}' registry.example.com/team/app:git-9f21c4e
```

That last command is the one to keep. It returns `registry.example.com/team/app@sha256:…`, which is what a deployment should record.

## The tag strategy that survives an incident

| Tag | Purpose | Deploy it? |
|---|---|---|
| `git-<sha>` | one per commit, immutable in practice | yes |
| `1.4.2` | human version, for releases | yes, with the digest recorded |
| `prod` / `staging` | points at what is deployed now | no, it is a result, not an input |
| `latest` | local convenience | never |
| date-based `2028-02-01` | daily builds, easy to prune | sometimes |

The important habit: **the pipeline pushes `git-<sha>`, records the digest, and the deployment uses the digest.** Then "what is running in production" has an answer that does not depend on anyone's memory.

Multi-arch images complicate this: one tag points to a manifest *list*, and each platform has its own digest. Pin the platform digest when the platform is fixed; pin the list when it is not, and know which you did.

## Immutable tags, and the accident they prevent

Most registries can enforce immutability per repository: a tag cannot be overwritten. Turn it on for production repositories. The accident it prevents is real: a nightly build pushes `app:1.4.2` a second time with a broken commit, and an unrelated rebuild picks it up.

If you cannot set immutability, make the tag content-derived (`git-<sha>`), and treat a re-push as an error.

## Pull policies and the cache

A deployment that pulls `app:staging` gets whatever that tag means at that moment. On one node the pull is cached, on another it is not, so two nodes run two different images under one tag. This is the classic "works on two of three instances" bug in a container platform.

```bash
# kubernetes: the pull policy matters
imagePullPolicy: IfNotPresent    # a digest makes this safe
imagePullPolicy: Always          # needed for a mutable tag, and slow
```

With a digest, `IfNotPresent` is correct and fast. With a mutable tag, you are choosing between stale images and slow pulls, and neither is a design.

## Registry hygiene

- **Retention:** keep the last N tags plus all release tags. An unbounded registry is a slow, expensive repository with a security bill.
- **Scope:** one repository per service, not one per team. Access control and retention both depend on it.
- **Access:** push rights for the pipeline identity only; pull rights for the runtime identity, scoped to the repositories it needs.
- **Mirrors:** a client with a slow or blocked internet connection needs a mirror or an in-network registry. Test a pull from inside their network before the go-live, not during it.
- **Audit:** who pushed what, when. If the registry cannot tell you, you have no supply-chain story.

## The air-gapped client

Some clients cannot reach Docker Hub at all. The pattern that works:

1. Build and push to your registry in CI.
2. Export the image as a tar: `docker save app@sha256:… -o app.tar`.
3. Transfer by whatever channel is approved.
4. Load and tag in their registry: `docker load -i app.tar`.
5. Deploy by digest from their registry.

This is not elegant, and it is what half of enterprise deployments actually require. Write the procedure down once, test it, and reuse it: it is a differentiator in a client conversation, because most engineers have never done it.

## Verifying what you pulled

```bash
docker pull registry.example.com/team/app@sha256:abc...
docker image inspect registry.example.com/team/app@sha256:abc... --format '{{.RepoDigests}}'
```

If the digest you pulled does not match the one you recorded, stop and find out why. A mismatch means either the wrong reference or something worse. It takes ten seconds to check and has caught real incidents.

## What to put in the handover

> Images are pushed to `registry.example.com/team/app` as `git-<sha>` and a release tag. Production
> deploys `@sha256:…`, recorded in the release note. Tags are immutable; retention keeps 30 days of
> builds and every release. The runtime identity can pull only from this repository.

Four sentences, and the next person can answer any question about what is running.

:::resources
WATCH | Container registry explained | https://www.youtube.com/results?search_query=container+registry+tags+digests+explained | 20 min; tags, digests, manifests
WATCH | Docker image digest and pinning | https://www.youtube.com/results?search_query=docker+image+digest+sha256+pin+deployment | 15 min; why a digest is safer
READ | Registry API | https://distribution.github.io/distribution/ | the mental model behind every registry
:::

:::practice "Pin it and prove it"
1. Build an image, tag it `app:v1`, push it to a local registry (`docker run -d -p 5000:5000 registry:2`).
2. Record the digest with `docker inspect`.
3. Rebuild with one changed line, push the same tag, and show that the digest changed while the tag did not. Write two sentences on what that means for a deployment that used the tag.
:::

:::checklist
- I push a commit-derived tag and record the digest.
- Production deploys a digest, not a floating tag.
- I know whether my tag is immutable.
- I have a written procedure for an air-gapped client.
:::
