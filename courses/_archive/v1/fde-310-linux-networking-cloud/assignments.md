# FDE-310 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-310/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include the **evidence command** next to every claim — a diagnosis without `dig`/`curl`/`journalctl` output behind it is an opinion.

🧪 Written diagnoses are machine-checked:

```bash
python -m pytest tests/ -v
```

---

## `A1` · Assignment — Six broken scenarios · 20 pts · set W54 · due W54 Sun

**Do this:** the provided container (`docker run -it fde310-broken`) has six faults:

| # | Symptom |
|---|---|
| 1 | `curl localhost:8080` → connection refused, but the process is running |
| 2 | A service starts then exits within a second |
| 3 | `ping 8.8.8.8` works, `curl https://example.com` fails |
| 4 | A script fails only when run by the cron-like timer, not by hand |
| 5 | A write fails with "No space left on device" but `df -h` looks fine |
| 6 | `chmod 777` on a file still gives "Permission denied" |

For each: **cause**, **the one command that proves it**, **the fix**, and **how you would have prevented it**.

**Submit:** `A1/diagnoses.yaml` (structured: `id`, `cause`, `evidence_command`, `evidence_output`, `fix`, `prevention`), `A1/NOTES.md`.

**Rubric (20):** 12 causes correct (2 each) · 4 evidence commands are the right ones · 2 fixes are real fixes not `chmod 777` · 2 `NOTES.md`.

---

## `L1` · Lab — Provision and harden a VM, 60 min · 10 pts · set W55 · due W55 Fri

**Do this,** timed, from an empty cloud console:
1. Create the smallest free-tier VM with a key pair generated locally.
2. Create a non-root sudo user.
3. Disable root SSH and password auth.
4. Enable the firewall with only 22/80/443 open.
5. Install a service and make it start on boot.
6. Set a billing alert at the lowest threshold available.

**Submit:** `L1/PROOF.md` with the command outputs: `sshd -T | grep -E 'permitroot|passwordauth'`, `ufw status` (or equivalent), `systemctl is-enabled <service>`, and a screenshot of the billing alert.

**Rubric (10):** 6 all six steps done · 3 proof outputs actually prove it · 1 nothing left running that costs money.

**Rule:** tear down or stop the VM within 24 h of submitting, and say so in `PROOF.md`.

---

## `A2` · Assignment — Deploy OpsBoard behind TLS · 20 pts · set W55 · due W56 Sun

**Do this:**
1. Deploy `opsboard-api` + Postgres on the VM (containers or systemd — your choice, document it).
2. nginx in front: reverse proxy, `/api` → app, `/` → static build of `opsboard-web`.
3. Real TLS via Let's Encrypt, auto-renewal enabled and tested (`--dry-run` output).
4. Environment via a `systemd` unit or compose file with secrets in a file, not in the repo.
5. Health endpoint reachable, logs going to `journalctl` (or container logs), log rotation configured.
6. A deploy log: every command, in order, that a second person could follow.

**Submit:** `A2/DEPLOY-LOG.md`, `A2/nginx.conf`, `A2/unit-or-compose.yml`, `A2/PROOF.md` (`curl -I https://...` showing 200 and the cert), `A2/NOTES.md`.

**Rubric (20):** 7 service works end to end over HTTPS · 5 deploy log is reproducible · 4 TLS + renewal proven · 2 secrets and logs handled properly · 2 notes.

---

## `Q1` · Quiz — 10 pts · due W56 Fri

12 questions: A vs CNAME vs AAAA, TTL, 301 vs 302, 401 vs 403 vs 502 vs 504, `ss` output, file permissions and umask, what `systemctl status` exit codes mean.

---

## `E1` · Exam — 20 pts · due W57 Fri

75 min: three incident packs (logs, `curl -v` output, a topology diagram). For each: state the failing layer, the evidence, the next command, and the fix.

**Rubric (20):** 6 + 6 + 5 for the three diagnoses · 3 for "next command" being correct and cheap.

---

## `P1` · Project — `opsboard-infra-notes` · 20 pts · set W53 · due W57 Sun

**Goal:** portfolio artefact **#9** — the runbook, in its first real form.

**Deliverables:**
1. **`TOPOLOGY.md`** — diagram + prose: every host, port, and what talks to what.
2. **`RUNBOOK.md`** — "OpsBoard is down": ordered checks with exact commands, what each result means, and at what point you escalate.
3. **`DEPLOY.md`** — from bare VM to live, reproducible.
4. **`COSTS.md`** — a table of every resource and its monthly cost, plus what you'd change at 10× the traffic.
5. **`FAILURES.md`** — 5 things you broke during the course and what the symptom looked like.

**Requirements:** no step says "configure nginx" without the actual config; every command is copy-pasteable.

**Submit:** the five docs, `P1/NOTES.md`.

**Rubric (20):** 6 runbook is usable under pressure · 5 topology is accurate and complete · 4 deploy doc reproducible · 3 costs realistic · 2 `FAILURES.md` is specific and honest.
