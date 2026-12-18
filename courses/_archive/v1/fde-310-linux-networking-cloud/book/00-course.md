# Linux, Networking & Cloud Foundations

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2.5 (60 hours) |
| **Weeks** | 53–57 · 22 Nov – 26 Dec 2027 |
| **Prerequisites** | FDE-250 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

From here on, every bug you debug is either your code or something underneath it. Without the layer underneath — the process, the port, the DNS record, the firewall rule, the IAM policy — you cannot tell which, and you will spend your deployments blaming the wrong thing. This course builds the mental model that makes the next four courses possible.

## Learning outcomes

1. Navigate a Linux filesystem and diagnose a service from the shell (`ps`, `systemctl`, `journalctl`, `ss`, `df`, `top`).
2. Reason about a request end-to-end: DNS → TCP → TLS → HTTP → app.
3. Explain what a subnet, port, security group and reverse proxy each do, and where they fail.
4. Provision a Linux VM in a cloud free tier, harden it (SSH keys, firewall, non-root user), and run a service on it.
5. Read a log line and a `curl -v` trace and form a hypothesis.
6. Write a runbook for "the site is down" that another person could follow.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **53** | Shell, permissions, processes, systemd | MIT **Missing Semester** L1–L4 · Linux Journey (linuxjourney.com) | — |
| **54** | Networking: DNS, TCP/IP, TLS, HTTP, `curl`, `dig`, `ss` | Missing Semester L5–L6 · MDN "How the web works" · Julia Evans zines (free posts) | `A1` |
| **55** | Cloud basics: VMs, VPC, IAM, storage, billing; free tiers | AWS Skill Builder "Cloud Practitioner Essentials" (free) · GCP free-tier docs | `L1` |
| **56** | Deploy from scratch: VM → nginx → app → TLS → firewall | DigitalOcean community tutorials · Let's Encrypt docs | `A2`, `Q1` |
| **57** | Troubleshooting method + exam + runbook | Google SRE Book ch. 12–13 | `E1`, `P1` |

## Method

- **Never deploy by copy-paste.** Type every command; you learn what each flag does or you learn nothing.
- **Bisect the stack.** When something is broken, prove each layer works before the next (`dig` → `curl -vk` → `journalctl`). Halve the search space every step.
- **Break it on purpose.** Stop nginx. Close a port. Point DNS at nothing. Cheapest way to learn the symptoms.
- **Cost guard:** set a billing alert on day one of week 55. Use free tier only; tear down anything not needed.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W54 | W54 Sun | Diagnostic report: given 6 broken scenarios in a provided container, write the cause + the one command that proves it |
| `L1` | Lab | 10 | W55 | W55 Fri | Timed 60-min: provision a free-tier VM, create a non-root user, key-only SSH, firewall on |
| `A2` | Assignment | 20 | W56 | W56 Sun | Deploy `opsboard-api` to a VM behind nginx with TLS, documented in a step-by-step deploy log |
| `Q1` | Quiz | 10 | W56 | W56 Fri | 12 questions: DNS records, status codes, ports, permissions |
| `E1` | Exam | 20 | W57 | W57 Fri | 75 min: given logs + `curl` output + a topology diagram, diagnose 3 incidents |
| `P1` | Project | 20 | W53 | W57 Sun | **`opsboard-infra-notes`** — a runbook + topology diagram + cost sheet for the deployed OpsBoard |
| | | **100** | | | |

## Auto-graded tests

`tests/` validates your written diagnoses against expected root causes (structured YAML/JSON answers) and checks the lab config files (sshd config, firewall rules, nginx conf) with a parser:

```bash
python -m pytest tests/ -v
```

## Passing criteria

- ≥70/100, **and**
- OpsBoard reachable over HTTPS on a public hostname at submission time (screenshot + `curl -I` output in the deploy log), **and**
- root SSH login disabled and password auth off (`sshd -T` output proves it).

## Portfolio artefact

**`opsboard-infra-notes`** — the runbook. Customer teams judge FDEs on whether they leave behind something the customer's own team can operate. This is that thing, in its first form.

## Next

`FDE-320 Containers & CI/CD` — week 58.
