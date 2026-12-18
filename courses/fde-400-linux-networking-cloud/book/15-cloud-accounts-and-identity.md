# 15 · Cloud accounts and identity

> In a cloud, the first question is not "what is the password" but "which identity is this code running as, and what is that identity allowed to do".

## The account is the boundary

A cloud account (AWS account, GCP project, Azure subscription) is the blast radius. Everything inside it shares a billing relationship, a set of quotas, and usually a set of default permissions.

Most customers have several:

- **production**, where the data lives;
- **staging**, a copy that should resemble production and usually does not;
- **development**, where engineers work;
- **shared services**, for CI, logging, container registries;
- **sandbox**, where experiments happen and bills surprise people.

Your first task in any engagement is to know which account you are talking to. The command line will happily run against production because you exported the wrong variable an hour ago.

```bash
aws sts get-caller-identity
gcloud config list
az account show
```

Put that output at the top of your notes, and re-run it before every change. Engineers have deleted production databases with a correct command and the wrong `AWS_PROFILE`.

## Identities, in ascending order of danger

| Identity | Lifetime | Use |
|---|---|---|
| Human user with password + MFA | session | interactive work, console |
| Federated role (SSO) | 1–12 hours | the modern way; no long-lived keys |
| Instance / workload role | automatic, rotating | code running on compute |
| Long-lived access key | forever | legacy; a finding in every audit |

The last row is the one you will meet in older customer systems, and the one to remove if you can. A key in a `.env` file, copied into a wiki and a Slack message, is how breaches start.

For your own work: never create a long-lived key when a role exists. If a customer insists, ask for a role with a session limit instead, and write the reason in the engagement log.

## Policies, read as sentences

An AWS IAM policy is a list of statements: effect, action, resource, condition.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::customer-uploads/*"
    },
    {
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": "arn:aws:s3:::customer-restricted/*"
    }
  ]
}
```

Read it as: "may read and write objects in the uploads bucket, except in the restricted prefix". Now you know two things: what the code can do, and what it must never attempt.

`Deny` always wins. An explicit allow elsewhere does not override a deny. That is why a service that "has the permission" can still get `AccessDenied` — some other policy, or a permissions boundary, or a service control policy at the organisation level, is denying it.

The three failure modes:

1. **Missing allow.** Straightforward; add the narrowest statement you can.
2. **Conflicting deny.** The console shows allow, the request fails. Use the policy simulator or check for SCPs and boundaries.
3. **Resource-level mismatch.** The action is allowed on `arn:...:bucket/uploads/*` and the code writes to `bucket/tmp/`. The policy is fine and the path is wrong. This is the most common of the three and the least obvious.

## Roles and trust

A role is an identity that something else may assume, given a trust policy. It is how a service on EC2 talks to S3 without a key, and how your CI pipeline deploys without a human.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "ec2.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
```

The trust policy is where security reviews focus. `"Principal": {"AWS": "*"}` is an open door; a role trusted by any account is a finding. When you write one, scope it to the exact account and, where possible, a condition.

## Credentials on a machine

Order of preference for code running on compute:

1. **Workload identity** — instance profile, service account, managed identity. Nothing to store.
2. **Short-lived tokens from a broker** — Vault, Secrets Manager, an identity provider.
3. **A secret file** at mode `600`, owned by the service user, mounted at boot.
4. **An environment variable** — visible in `ps e`, `/proc/PID/environ`, crash dumps, and child processes. Acceptable only when the platform forces it.
5. **A key in the repository** — never.

That fourth point deserves a demonstration:

```bash
sudo cat /proc/$(pgrep -f 'app.server' | head -1)/environ | tr '\0' '\n' | grep -i key
```

If a secret appears there, anyone with read access to `/proc` on that host — which is most local users — has it. It is a real exposure, not a theoretical one.

## The audit questions you should ask on day one

1. Which account am I in, and is it production?
2. Which identity does the application use, and where does it come from?
3. Are there long-lived keys, and who owns them?
4. Who can assume the deploy role, and is MFA required?
5. What is the retention on the audit log, and can I read it?

Question 5 is the one that saves you. When something changes unexpectedly, the cloud's own audit trail (CloudTrail, Cloud Audit Logs, Activity Log) records who did it and when. Knowing on day one that it exists and how to query it turns a mystery into a fact.

```bash
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=DeleteDBInstance --max-items 5
```

## Least privilege is a process, not a setting

Start with a role that is too broad, then narrow it using evidence. The evidence comes from the audit log: which actions were actually called in the last 30 days. A policy generated from observed calls is narrow, justified, and reviewable. A policy written from imagination is either broken or too wide.

Then verify:

```bash
aws iam simulate-principal-policy --policy-source-arn <role> \
  --action-names s3:PutObject --resource-arns arn:aws:s3:::bucket/uploads/x
```

Simulation is cheap. A production failure at 02:00 because you removed a permission nobody knew was used is not.

:::resources
WATCH | AWS IAM Explained | https://www.youtube.com/results?search_query=aws+iam+explained+roles+policies | 35 min; users, roles, policies, trust
WATCH | Cloud Identity and Least Privilege | https://www.youtube.com/results?search_query=least+privilege+cloud+iam | 25 min; how permissions are narrowed in practice
READ | AWS — IAM policy evaluation logic | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html | deny always wins, and why
:::

:::practice "Read three policies"
1. Print your own identity from each cloud CLI you have. Note the account and the identity type.
2. Write a policy allowing `s3:GetObject` on one prefix and prove it fails on another prefix with the simulator.
3. Find a role's trust policy and answer: who can assume it, and from where?
4. Check whether any process on a machine exposes a secret in `/proc/PID/environ`.
:::

:::checklist
- I check the account before every change.
- I know the four credential placements and their risks.
- I can read a policy as a sentence and spot a deny.
- I know where the audit log is and how to query it.
- I prefer roles to keys, always.
:::
