# 12 · Vulnerability scanning and base-image hygiene

> A scanner tells you which of your dependencies have a known hole. It does not tell you whether you are exposed. Both halves of that sentence are the job.

## What a scan actually does

A scanner reads the packages in an image, matches them against a vulnerability database (by package name and version), and reports candidates. It does not run the software, so it cannot know:

- whether the vulnerable function is reachable from your code;
- whether the service is exposed to the network;
- whether the configuration makes the bug exploitable.

That is why an unscanned image is careless, and a wall of 400 CVEs is not automatically an emergency. The work is triage.

```bash
docker scout cves app:1.4.2
trivy image --severity HIGH,CRITICAL app:1.4.2
grype app:1.4.2 -o table
```

Any of the three is enough. The tool matters less than doing it on every build and recording the result.

## The four numbers that matter

For each image, keep four numbers in the release note:

| Number | Why it matters |
|---|---|
| critical findings | the ones that stop a release |
| high findings | the ones that need a decision and a date |
| images behind on base updates | the drift you are carrying |
| oldest unpatched finding (days) | the answer to "how fast do you patch" |

A client's security team will ask for the fourth. "We scan every build" is a process answer; "our oldest unpatched high finding is 11 days" is an answer to the question they asked.

## Triage that survives a review

For each finding, three questions:

1. **Is the package in the runtime stage?** A compiler in a build stage that never ships is not your problem; the same CVE in the runtime stage is.
2. **Is the vulnerable path reachable?** A CVE in an image-parsing library is irrelevant to a service that never parses images. Write that down.
3. **Is there a fix, and what does it cost?** Upgrade the base, upgrade the package, or accept the risk in writing with an expiry date.

The output of triage is not a shorter list, it is a list with reasons. "Accepted: no fix available, package not reachable, review on 2028-03-01" is a professional answer. Deleting the finding from the report is not.

## Base image hygiene

Most CVEs in a well-built image come from the base. Three habits remove most of them.

**1. Rebuild on a schedule, not only on code change.** A nightly build with a refreshed base picks up patches you did not write. Without it, an image from six months ago stays in production with six months of known bugs.

```yaml
on:
  schedule:
    - cron: "0 3 * * *"
```

**2. Pin the base to a minor version, and update deliberately.** `python:3.12-slim` is a moving target inside 3.12; `python:3.12.7-slim` is not. Pinning by digest is stricter still, and means an automated update is the only way it changes — which is good if you have the automation.

**3. Use the smallest base that works.** Distroless or a slim base removes whole categories of package, and with them whole categories of finding. See chapter 4.

## What a scan gate should do

A gate that fails the build on any CVE produces a team that disables the gate. Make it specific:

```yaml
- name: scan
  run: |
    trivy image --exit-code 1 --severity CRITICAL \
      --ignore-unfixed --ignorefile .trivyignore app:ci
```

- **CRITICAL only**, so the gate is about things that matter today.
- **`--ignore-unfixed`**, so you are not blocked by a fix that does not exist.
- **An ignore file with reasons and dates**, reviewed weekly.

A HIGH finding can be a warning with a ticket. A CRITICAL finding in the runtime stage with a fix available should stop the build. Everything in between is a written decision.

## The rebuild test

The cheapest way to see your drift:

```bash
docker pull python:3.12-slim
docker build --no-cache -t app:today .
trivy image --severity CRITICAL,HIGH app:today
```

Compare with the last release. If the fresh build has fewer findings, your drift is base-image age. If it has the same, your application dependencies are the problem, and no amount of base updating will help.

## Answering the client's question

> We scan every build for critical and high findings. A critical finding in the runtime stage with
> an available fix blocks the release. Our base images are rebuilt nightly, and the oldest high
> finding we are carrying is 11 days, accepted because the package is not reachable and no fix
> exists; it is reviewed monthly.

Three sentences, each one checkable. That is what a security review wants, and most candidates cannot produce it.

:::resources
WATCH | Container image scanning explained | https://www.youtube.com/results?search_query=container+image+vulnerability+scanning+trivy+explained | 20 min; what a scanner can and cannot see
WATCH | Base image updates and rebuilds | https://www.youtube.com/results?search_query=docker+base+image+update+rebuild+security+patches | 15 min; the drift problem
READ | Trivy documentation | https://trivy.dev/latest/docs/ | flags, formats and ignore files
:::

:::practice "Triage ten findings"
1. Scan an image you built and take the ten highest-severity findings.
2. For each, write one line: runtime or build stage, reachable or not, fix available or not, decision.
3. Set a gate that fails only on critical findings with a fix, and prove it fails on a deliberately old base.
:::

:::checklist
- Every build is scanned, and the counts are recorded.
- My gate fails on critical findings with a fix, and nothing else.
- My base image is rebuilt on a schedule.
- I can say my oldest unpatched finding in days.
:::
