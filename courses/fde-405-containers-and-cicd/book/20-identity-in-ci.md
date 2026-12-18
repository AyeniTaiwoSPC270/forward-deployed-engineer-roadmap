# 20 · Identity in CI: OIDC, least privilege, and the credential you should not create

> Every long-lived cloud key in a CI system is a bet that nobody will ever read the environment. Stop taking that bet.

## The problem with static keys

A classic setup: a cloud access key in a CI secret, used by the deploy job. It works, and it has four problems:

1. **It never expires.** A leak is permanent until someone notices.
2. **It is over-privileged**, because scoping it precisely is work and nobody redoes it.
3. **It is shared** across every job in the repository, including the one running a pull request from a fork.
4. **It cannot be attributed** — a year later, the audit log shows a key, not a job.

The fourth is the one that ruins an incident review: you cannot tell whether a change came from the pipeline, a developer's laptop, or an attacker.

## Workload identity: how it works

The pipeline asks its platform for a short-lived identity token. The platform signs a statement about *which workflow, in which repository, on which branch* is asking. The cloud provider verifies that statement against a trust policy and issues temporary credentials, valid for minutes.

GitHub Actions:

```yaml
permissions:
  id-token: write      # the token that makes OIDC possible
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/gh-deploy-api
          aws-region: eu-west-2
      - run: ./scripts/deploy.sh
```

The trust policy is where the security is:

```json
{
  "Effect": "Allow",
  "Principal": { "Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com" },
  "Action": "sts:AssumeRoleWithWebIdentity",
  "Condition": {
    "StringEquals": { "token.actions.githubusercontent.com:aud": "sts.amazonaws.com" },
    "StringLike": { "token.actions.githubusercontent.com:sub": "repo:org/api:ref:refs/heads/main" }
  }
}
```

Note `ref:refs/heads/main`. Without it, any branch — including a pull request from a fork, if the workflow is misconfigured — can assume the deployment role. This single string is the difference between a real control and a checkbox.

## Least privilege, in practice

The deploy role needs to change a deployment and read what it changed. It does not need to create databases, read every bucket, or modify IAM.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["eks:DescribeCluster"], "Resource": "*" },
    { "Effect": "Allow", "Action": ["ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage"],
      "Resource": "arn:aws:ecr:eu-west-2:123456789012:repository/api" }
  ]
}
```

Then test it: run the pipeline with the policy and check what it actually calls (`CloudTrail`, or the provider's equivalent). A policy written from memory is usually too broad; a policy tested against the real calls is not.

## Separate identities per phase

| Phase | Identity | May |
|---|---|---|
| pull request | none, or a read-only identity | read the repository, run tests |
| build | registry push only | push to one repository |
| deploy staging | staging role | deploy one workload in one namespace |
| deploy production | production role, gated | deploy one workload, after approval |
| scheduled scan | read-only | read the registry and the cloud inventory |

Four roles instead of one. The cost is a page of configuration; the benefit is that a compromised pull request cannot reach production, which is the thing every supply-chain attacker wants.

## Secrets that must stay static

Some credentials cannot be replaced by identity — a third-party API key, a legacy system's password. For those:

- store them in the platform's secret store, scoped to one environment;
- inject them only into the job that needs them, never at workflow level;
- never echo them; mask them (`::add-mask::` in GitHub, or the equivalent);
- rotate them on a schedule and on any suspicion;
- record the owner and the expiry in the inventory.

One page of inventory is worth more than a policy document, because it names the person to call.

## The audit of a CI system

Six questions, in order of how often the answer is bad:

1. **Which long-lived credentials exist?** List every secret, with an owner.
2. **Which jobs can reach production?** Any job that runs on a pull request and can deploy is a critical finding.
3. **What does each cloud identity actually do?** Compare the policy with the audit log.
4. **Can a fork run the deploy workflow?** `pull_request_target` with a checkout of the fork's code is the classic foot-gun.
5. **Are secrets printed anywhere?** Search the last 30 days of logs for the first four characters of each known key.
6. **Who can change the workflow files?** If the answer includes everyone, branch protection is missing.

## The client answer

> The pipeline authenticates with short-lived OIDC tokens; no cloud key is stored anywhere. The
> deployment role can only be assumed from the main branch of this repository and can only update
> one workload. Production requires a human approval. The inventory of the three remaining static
> secrets, with owners and rotation dates, is in the handover pack.

Five sentences. That is a materially better security posture than most small vendors have, and it costs a day to build.

:::resources
WATCH | GitHub Actions OIDC AWS | https://www.youtube.com/results?search_query=github+actions+oidc+aws+assume+role+no+secrets | 25 min; the trust policy, built live
WATCH | CI CD security pitfalls | https://www.youtube.com/results?search_query=ci+cd+pipeline+security+secrets+pull_request_target | 20 min; the attack patterns
READ | About security hardening with OIDC | https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect | the exact claims and conditions
:::

:::practice "Remove one static key"
1. Take a pipeline with a static cloud key and replace it with OIDC.
2. Scope the trust policy to one branch and one role, then prove a workflow on another branch is refused.
3. Write the six-question audit for that repository, including the answer to "can a fork deploy".
:::

:::checklist
- No long-lived cloud credential sits in my CI settings.
- The trust policy names the repository and the branch.
- Each phase has its own identity, and production needs approval.
- I have an inventory of the static secrets that remain, with owners.
:::
