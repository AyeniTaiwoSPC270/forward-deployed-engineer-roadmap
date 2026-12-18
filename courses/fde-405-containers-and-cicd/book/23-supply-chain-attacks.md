# 23 · Supply-chain attacks, worked through

> The pipeline is where code, credentials and the ability to deploy meet. That makes it the highest-value target in the company, and the locks are usually open.

## Why this is a real risk, not a hypothetical

A supply-chain attack does not break your code. It inserts itself into the path between your code and your customer: a dependency, a build tool, a base image, a pipeline step, or a registry.

Three patterns, each seen repeatedly:

- **A compromised dependency version** that runs code during install or import.
- **A compromised publish credential** that pushes a new version of a package you trust.
- **A compromised CI configuration** that exfiltrates secrets or alters the artefact during the build.

None requires breaking cryptography. All exploit a trust decision made once and never revisited.

## Walkthrough: the dependency that runs on install

A package you depend on publishes version 2.4.1. Its install script executes:

```json
"postinstall": "node ./scripts/setup.js"
```

`setup.js` reads `process.env`, sends anything matching `/KEY|TOKEN|SECRET/` to a URL, and continues normally. The install takes 200 ms longer than usual.

What stops it:

- **`npm ci --ignore-scripts`** in CI, if the package does not need install scripts (most do not).
- **A lockfile with integrity hashes**, committed, and `npm ci` rather than `npm install`.
- **Network egress allow-list** for CI: the exfiltration request fails.
- **Short-lived credentials** in the environment: nothing valuable to steal.
- **Scanning that flags new post-install scripts** in an updated lockfile.

What does not stop it: `npm audit` alone, a private registry without review, or "we trust this maintainer".

## Walkthrough: the pipeline step that changes the artefact

A workflow uses an action pinned to a tag:

```yaml
- uses: some-org/build-helper@v2
```

The tag is a pointer. Its owner can change what it points at, and the next run executes different code with your deploy credentials.

The fix is one line, and it looks ugly on purpose:

```yaml
- uses: some-org/build-helper@8f4e2c1d9b7a6f5e4d3c2b1a0f9e8d7c6b5a4f3e   # v2.3.1
```

Pin to a commit SHA. Add a comment with the version for the human. Update deliberately, with a diff of the changes.

Repeat for base images: `FROM python:3.12-slim` moves. `FROM python:3.12.7-slim@sha256:…` does not.

## Walkthrough: the pull-request escape

A workflow triggered by `pull_request_target` runs with the base repository's secrets, and if it checks out the pull request's code, that code can read them. The pattern is common because it looks like the way to comment on a PR from a fork.

```yaml
on: pull_request_target
jobs:
  comment:
    steps:
      - uses: actions/checkout@v4
        with: { ref: "${{ github.event.pull_request.head.sha }}" }   # attacker code
      - run: npm install && npm test                                  # and now it runs with secrets
```

The safe shapes: use `pull_request` (no secrets, read-only token), or run the untrusted code in a job with no secrets and no write permissions, then pass only artefacts to a privileged job.

## The controls, ordered by return

1. **No long-lived cloud credentials in CI.** OIDC, short-lived, branch-scoped. (Chapter 20.)
2. **Pin every third-party action and image to a digest or SHA.**
3. **Least privilege on the pipeline token.** `permissions: contents: read` by default, and add only what a job needs.
4. **Lockfiles committed, installs reproducible, install scripts disabled where possible.**
5. **Egress allow-list from CI runners**, so exfiltration has nowhere to go.
6. **Signed artefacts, verified at admission**, so a tampered image cannot deploy. (Chapter 13.)
7. **Protected branches for workflow files**, so a single compromised account cannot rewrite CI.
8. **Separate identities per environment**, so a build compromise cannot reach production.

Eight controls, each one a small change. The order matters: the first three remove most of the risk, and the rest add depth.

## The review that takes an hour

For the pipeline you run:

- List every `uses:` line and whether it is pinned to a SHA.
- List every `FROM` and whether it is pinned by digest.
- Grep for `pull_request_target` and read each occurrence.
- Check the default `permissions:` block.
- List the secrets, and ask which job and which event can read each one.
- Check whether a fork can trigger anything with a secret.

Six checks, and a list of fixes. Repeat quarterly; the drift is real, because new workflows are added by people in a hurry.

## When you are the vendor

A client's procurement team may ask you to complete a security questionnaire about your build. The answers that satisfy them are specific:

> Dependencies are installed from a committed lockfile with integrity hashes; install scripts are
> disabled in CI. Third-party actions are pinned to commit SHAs and reviewed on update. Base images
> are pinned by digest and rebuilt weekly. The pipeline holds no long-lived cloud credentials and
> uses short-lived OIDC tokens scoped to the main branch. Every image carries an SBOM and provenance
> attestation, and is deployed by digest.

Seven sentences, each one verifiable in the repository. That is a strong answer for a small vendor, and it takes a day to make true.

## The uncomfortable part

You cannot secure what you cannot see. If your build runs in a system you cannot read the configuration of, or installs dependencies from a registry you do not control, you are trusting somebody, and you should say so plainly rather than implying a control you do not have.

Honesty about a gap, with a date and a plan, is a professional answer. A questionnaire filled with aspirations is the kind of answer that ends a contract after the first incident.

:::resources
WATCH | Supply chain attacks explained | https://www.youtube.com/results?search_query=software+supply+chain+attack+explained+solarwinds | 25 min; how these attacks actually work
WATCH | Securing GitHub Actions | https://www.youtube.com/results?search_query=github+actions+security+pin+actions+permissions+pull_request_target | 25 min; the specific foot-guns
READ | OWASP CI/CD security risks | https://owasp.org/www-project-top-10-ci-cd-security-risks/ | ten risks and their controls
:::

:::practice "Pin one thing"
1. Take a workflow with an unpinned action, pin it to a commit SHA, and record how you found the SHA.
2. Add an egress allow-list demo: run a job that tries to reach an unlisted host and show it fails.
3. Write the seven-sentence questionnaire answer for your own pipeline, marking the gaps honestly.
:::

:::checklist
- No cloud credential in my CI settings is long-lived.
- Every action and base image is pinned to a SHA or digest.
- The default token permission is read-only.
- I can say which job can read which secret, and why.
:::
