# 17 · Build once, deploy many

> If staging and production have different images, you are testing something you will not ship, and shipping something you did not test.

## The rule, and the three reasons it holds

**One image per commit. Every environment runs that same digest. Environment differences arrive as configuration and secrets.**

It holds because:

- **The artefact tested is the artefact shipped.** No "it was fine in staging" that turns out to be a different build.
- **A rollback is a change of reference, not a rebuild.** Rebuilds take minutes and can produce a different result.
- **Provenance means something.** The digest's SBOM, scan result and signature apply to production too, not only to a staging build.

The anti-pattern is a pipeline with `build-staging` and `build-prod` jobs. It is always a bug, even when it appears to work, because the two builds will eventually differ — a dependency resolution, a timestamp baked into a build, a different base image pulled at a different minute.

## Promotion: moving a reference, not an artefact

```
build (main) → image git-9f21c4e → staging deploy → verify → production deploy (same digest)
```

The production deploy job does not build. It reads the digest from the staging verification, checks it, and applies it:

```yaml
  promote:
    needs: [verify-staging]
    environment: production
    steps:
      - run: |
          digest=$(cat digest.txt)
          kubectl set image deploy/api api=${{ vars.REGISTRY }}/app@${digest} -n prod
          kubectl rollout status deploy/api -n prod --timeout=120s
```

Two properties matter: the digest is an explicit input, and the rollout is waited on and can fail.

## Environments, and what may differ

| May differ | Must not differ |
|---|---|
| connection strings, hostnames | the image |
| secrets | the application code |
| resource limits, replica counts | the dependency versions |
| log level, feature flags | the migration set |
| TLS certificates, domains | the runtime version |

If a difference is not on the left, it belongs in the image. If it is on the left, it belongs in configuration that is versioned and reviewable.

## Configuration promotion

The stage that trips people: production config drift. Three habits keep it honest.

1. **Config lives in git**, per environment, with the same schema. A PR changes staging config and production config separately, and both are reviewed.
2. **A schema check** validates every environment's config at deploy time: same keys, same types, no extra keys.
3. **A diff before apply** (`terraform plan`, `helm diff`, a config diff) is printed in the deploy log. If someone changed production by hand, this is where it shows.

## Migrations: the part that cannot be promoted

A database migration changes state, not a reference. It needs its own rules:

- **Backwards compatible, one release behind.** Add the column, deploy code that writes both, then remove the old column in a later release. Never drop and deploy in the same step.
- **Runs before the new code, and must be safe to run twice** (idempotent), because a failed deploy will rerun it.
- **Tested against the previous release's schema**, in the pipeline, not only from empty.
- **Reversible or forward-only with a plan.** A rollback of code must not require a rollback of the schema unless you have tested that too.

The sequence for a safe deploy with a migration:

1. run migration (additive) against production;
2. deploy new image;
3. verify;
4. in a later release, remove the old path.

This is slower by one release and prevents the outage class where a rollback cannot happen because the schema moved.

## The handover of a promotion

A promotion script is a runbook in code. It should print:

```
promoting sha256:9f21... (commit 9f21c4e)
  source: staging, verified 2028-02-01T09:12Z
  scan: 0 critical, 3 high (accepted)
  previous production digest: sha256:7a03...
  applying...
  rollout: 3/3 ready in 41s
  smoke: /healthz 200, /api/items 200, login 200
  done. rollback: kubectl rollout undo deploy/api -n prod
```

Six lines, and anyone in the company can read what happened. This is what "deployments are boring" actually looks like in a log.

## When you cannot do build-once

Two real exceptions:

**Native builds per platform.** A multi-arch image is several artefacts under one manifest list; pick the platform, or pin the list digest and let the runtime choose. The rule holds at the level of "the digest you tested is the digest you shipped".

**Regulated environments that rebuild from source.** Some clients require building inside their environment from a verified source archive. Then the equivalence check is the SBOM diff: same components, same versions, or a written explanation. That is weaker than build-once, and it is the honest alternative when the constraint is real.

## The audit question

Ask of any deployment: **can I show that the digest running in production is the digest that passed staging, and that both came from this commit?**

If the answer needs three tools, a screenshot and a person, the deployment has no provenance and every future incident review will be slower than it needs to be. Fix that before adding another environment.

:::resources
WATCH | Build once deploy many | https://www.youtube.com/results?search_query=build+once+deploy+many+artefact+promotion+ci+cd | 20 min; the promotion model
WATCH | Zero downtime database migrations | https://www.youtube.com/results?search_query=zero+downtime+database+migration+expand+contract | 25 min; the expand/contract pattern
READ | Deploying with immutable artefacts | https://kubernetes.io/docs/concepts/configuration/overview/ | the configuration side of the rule
:::

:::practice "Promote a digest"
1. Build once on main, push with a commit tag, and write the digest to a file.
2. Deploy to staging by digest, run a smoke test, then deploy the same digest to a second environment.
3. Prove with `docker inspect` on both hosts that the image ID is identical, and write the promotion log for the release.
:::

:::checklist
- Every environment runs the same digest.
- My production deploy job does not build anything.
- Migrations are additive, idempotent and tested against the previous schema.
- I can show the digest, the commit and the staging verification in one place.
:::
