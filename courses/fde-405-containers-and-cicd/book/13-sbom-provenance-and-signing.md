# 13 · Software bills of materials, provenance and signing

> "What is in this image, who built it, and can you prove it" is now a question a customer's procurement team asks before a pilot, not after an incident.

## The three artefacts

**SBOM — software bill of materials.** A machine-readable list of every component in the image, with versions. Formats: SPDX and CycloneDX. It answers "what is in it".

**Provenance / attestation.** A signed statement of how the image was built: which repository, which commit, which builder, which pipeline run, which inputs. It answers "who built it and from what".

**Signature.** A cryptographic proof that the image digest you pulled is the one the builder produced, and that it has not been retagged by someone else. It answers "is this the thing you say it is".

Together they are supply-chain evidence. Separately, each is a partial answer that a reviewer will notice is partial.

## Producing an SBOM

```bash
# at build time, next to the image
docker build -t app:ci .
syft app:ci -o cyclonedx-json > app.sbom.json
# or with the builder's own support
docker buildx build --sbom=true --push -t registry.example.com/team/app:git-9f21c4e .
```

Store the SBOM with the release, named after the digest. A SBOM generated on demand six months later from a rebuilt image is a different SBOM, and a reviewer who understands the tooling will say so.

What to do with it:

- **Diff two SBOMs** to see what a release added. This is how you catch a new transitive dependency you did not intend.
- **Answer a CVE question fast**: "does our image contain log4j-core, and which version" is a query, not an archaeology project.
- **Give it to the client** when they ask. Many will.

## Provenance

With a modern builder, provenance is a flag:

```bash
docker buildx build \
  --provenance=mode=max \
  --sbom=true \
  --push -t registry.example.com/team/app:git-9f21c4e .
```

The attestation records the source repository, the commit, the build arguments, the builder identity, and the timestamps. Anyone with the image can inspect it:

```bash
docker buildx imagetools inspect registry.example.com/team/app:git-9f21c4e
cosign verify-attestation --type slsaprovenance registry.example.com/team/app@sha256:...
```

This is the difference between "we built it in CI" and evidence that a particular pipeline run produced this exact digest from that commit.

## Signing, in one page

Keyless signing with a workload identity (OIDC) is the modern default: the pipeline proves who it is to an identity provider, a certificate is issued for the build, the signature is recorded in a transparency log, and no long-lived private key exists.

```bash
cosign sign --yes registry.example.com/team/app@sha256:abc...
cosign verify --certificate-identity-regexp '.*ci.*' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  registry.example.com/team/app@sha256:abc...
```

Then enforce it at the point of admission: a cluster that refuses unsigned images. That is the step that turns signing from a checkbox into a control — and the step most teams skip, which is why their signatures prove nothing operationally.

## What this costs, honestly

For a two-person team and a small client, full signing plus admission control is a day of setup and a permanent maintenance tax: certificate identities change, policies need exceptions, and a broken admission controller blocks every deploy.

The proportionate version, for most of the work in this programme:

1. SBOM generated per build and stored with the release — cheap, useful, answers real questions.
2. Provenance enabled in the builder — one flag.
3. Signing only if the client's review asks for it, or the platform already supports it. When it does, add admission enforcement in the same change, or the signature is decoration.

Write the decision down with the reason. A client reviewer respects "we do SBOM and provenance, and signing is planned for Q2 with admission control" more than a signature that nothing verifies.

## The incident this prevents

A registry credential leaks. An attacker pushes a modified image under an existing tag. A deployment picks up the tag and runs code that looks like yours. Without signing or digests, nobody notices for weeks.

With a digest pin, the deployment never picks up the new image. With a signature and admission control, the tampered image is rejected at the door. With provenance, the investigation answers "what did they push, and from where" in minutes.

Each control is one line in a pipeline and one paragraph in a runbook. That is a good trade.

## The answer to the procurement question

> Every image carries an SBOM (CycloneDX) and a build provenance statement, stored with the release
> and available on request. We deploy by digest, so a retagged image cannot reach production. The
> registry enforces immutable tags. Image signing and admission control are scheduled for the next
> quarter, with the policy written in advance.

Four sentences, all checkable, and one honest gap with a date. That is what "mature" looks like in a small team.

:::resources
WATCH | What is an SBOM | https://www.youtube.com/results?search_query=what+is+an+sbom+software+bill+of+materials+explained | 20 min; the format and the purpose
WATCH | Cosign and sigstore keyless signing | https://www.youtube.com/results?search_query=cosign+sigstore+keyless+image+signing+tutorial | 25 min; sign, verify, and the transparency log
READ | SLSA specification | https://slsa.dev/spec/v1.0/ | the levels, and what each one really requires
:::

:::practice "Prove one image"
1. Generate an SBOM for an image you built, and find the three most surprising components in it.
2. Enable provenance and inspect the attestation of the pushed image. Name the commit it records.
3. Write the four-sentence procurement answer for your own project, with the gaps you would honestly admit.
:::

:::checklist
- I generate an SBOM per build and store it with the release.
- I know the digest, the commit, and the pipeline run behind every image I deploy.
- I can verify an image's provenance, or I know exactly why I do not.
- I do not claim signing as a control unless something enforces it.
:::
