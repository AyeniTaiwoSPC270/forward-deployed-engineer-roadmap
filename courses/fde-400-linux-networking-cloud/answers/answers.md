# FDE-400 — Model answers

**Answer book · 100 marks · pass 70**

Marks are for the reasoning and the evidence, not for the wording. Where a command is asked for, any command that proves the same fact earns the mark.

---

## Section A — Concepts

### A1. The three layers (5)

**Machine, wire, platform**, checked in that order.

| Layer | Command | What it proves |
|---|---|---|
| Machine | `systemctl status app` or `ss -tulpn` | the process exists, is running, and is bound where you think |
| Wire | `ip route get 10.60.4.8` or `nc -zv 10.60.4.8 5432` | a route exists and the port answers |
| Platform | `aws sts get-caller-identity` plus the security group | the identity and the policy permit the action at all |

The order matters because each layer is cheaper than the one above it, and a fact from the machine removes whole families of platform hypotheses. A layer may only be blamed when the layer beneath it is proven healthy.

*Marking: 1 for the three layers, 1 for the order, 3 for three commands with what each proves.*

### A2. Permission order and the `----rw----` trap (5)

The kernel checks in order and stops at the first match: if your uid owns the file, only the **owner** bits count; else if your gid matches the file's group or the file's group is in your supplementary groups, only the **group** bits count; else only the **other** bits count.

A file `----rw----` owned by you has empty owner bits. The check stops at the owner rule, so the group bits are never consulted, and you are denied.

The correct fix for a shared directory is one group for the team, the directory owned by that group with **setgid** (`chmod 2775`) so new files inherit the group, and `umask 027` for the members. `chmod 777` lets every process on the host write to the path, including a compromised web app, and it is a finding in any audit.

*Marking: 2 for the order, 1 for the trap, 2 for group plus setgid and the reason `777` is wrong.*

### A3. Refused versus timed out (5)

- **Refused** means a packet came back with a TCP RST: the host is reachable, the port is closed, or a policy is actively rejecting. The network path works.
- **Timed out** means no answer at all: the SYN was dropped or the route is wrong. You cannot tell from the client whether the host exists.
- A **silent firewall drop** produces a timeout, which is why a timeout sends people to the wrong layer. `tcpdump` on the server settles it: packets arriving and ignored is a host firewall; nothing arriving is upstream.

*Marking: 2 for refused, 2 for timeout, 1 for the drop and the tcpdump test.*

### A4. Security groups (5)

**Stateful**: the reply to an allowed inbound connection is automatically allowed, so you do not write a rule for the return traffic. Consequence: a missing outbound rule is easy to overlook, and an instance that suddenly cannot call an API may have a restrictive egress rule rather than an inbound problem.

**No deny rule**: the group is an allow-list; everything not allowed is denied, and you cannot block one address while allowing the rest. Consequence: to exclude a source you must allow the complement, which is usually a sign that the design should use a separate group or a network ACL.

*Marking: 2 for stateful plus a consequence, 2 for allow-list plus a consequence, 1 for a correct example.*

### A5. RPO, RTO and the chain (5)

**RPO** is how much data you can lose, in time: a 15-minute RPO means a restore may be missing the last 15 minutes. **RTO** is how long you may be down. Both are requirements agreed with the customer, and both cost money.

An untested restore is not a backup because the failure modes are invisible until you try: wrong retention, a missing role, an extension the restored instance lacks, a schema version the app cannot use. The drill is the evidence.

The two chain failures: a **full backup that has aged out** while incrementals still depend on it, and an **incremental older than the backup before it** (out of order), which makes the chain unusable.

*Marking: 1 each for RPO and RTO, 1 for why testing matters, 2 for the two chain failures.*

### A6. Alerts with a consequence (5)

An alert is read by a tired person who needs to know whether to act and what to do first. Without a consequence they cannot judge urgency; without a first action they start from zero.

Bad: `ApiErrorRateHigh — error rate above 1%`.

Good: `API error rate above 1% for 5 minutes. Users see 503 on checkout. Check deploy status, then follow runbook step 2 (rollback).`

*Marking: 2 for the reasoning, 2 for a good example with consequence and action, 1 for the bad example being genuinely unhelpful.*

---

## Section B — Applied

### B1. Subnets (5)

(a) `2**(20-16) = 16` subnets.
(b) `2**12 = 4096` addresses, minus 5 reserved = **4091** usable.
(c) Third octet 7, and `7 // 16 = 0`, so `10.42.7.19` is in **`10.42.0.0/20`**.
(d) Network `10.42.0.0`, broadcast **`10.42.15.255`**.

*Marking: 1 per part, 1 for the correct subnet.*

### B2. Disk growth (5)

(a) `(500 - 320) / 6 = 180 / 6 = 30 days`.
(b) 80% of 500 = 400 GB, so `(400 - 320) / 6 = 13.3 days`.
(c) `(700 - 320) / 6 = 63.3 days`.
(d) A percentage says nothing about rate. 60% growing 4% a week is a dated incident; 85% stable for a year is not. The forecast is the difference between two measurements, not one reading.

*Marking: 1 each for (a), (b), (c); 2 for (d).*

### B3. Backoff (5)

(a) 0.5, 1, 2, 4, 8, 16, 30, 30 seconds.
(b) `0.5 + 1 + 2 + 4 + 8 = 15.5 s` fits; adding 16 gives 31.5 s, which exceeds 20 s. So **5 retries**.
(c) Jitter spreads retries so that many clients do not retry in lockstep. It prevents a **retry storm** that re-creates the outage the moment the dependency recovers.
(d) Retry 408, 425, 429, 500, 502, 503, 504. Do not retry 400, 401, 403, 404, 409, 422: the request is wrong and will stay wrong.

*Marking: 1 for the sequence, 1 for the count, 1 for jitter and the storm, 2 for the status split.*

### B4. Permissions (5)

(a) Bob is not the owner (1002 ≠ 1000). His gid 1002 does not match the file's gid 1000, but the file's group 1000 **is** in his supplementary groups, so the group bits apply: `r--`. He **may read**, he **may not write**.
(b) Bob owns the second file, so only the owner bits count. They are `---`, so he **may not read it**, even though the other bits allow it.
(c) One group for the team, directory group-owned by it, `chmod 2775` (setgid), members with `umask 027`.

*Marking: 2 for (a) with the order shown, 2 for (b) with the reason, 1 for (c).*

### B5. Cost (5)

(a) `12 × 100 × $0.08 = $96.00` per month.
(b) `3 × 730 × $0.096 = $210.24` per month.
(c) `50 × 30 = 1500 GB × $0.045 = $67.50` per month.
(d) Total **$373.74** per month. First change: **delete the 12 unattached volumes** — $96 saved, no service affected, no risk, and nobody defends an unattached disk. Then add a VPC endpoint for the registry to remove the NAT cost.

*Marking: 1 each for (a), (b), (c); 1 for the total; 1 for choosing the zero-risk change first.*

---

## Section C — Diagnosis

### C1. Disk full but `du` disagrees (5)

**Cause:** deleted files still held open by a running process. The space is not returned until the last file descriptor closes.

**Commands:** `sudo lsof +L1 | head` and `df -i` (to rule out inodes).

**Fix:** restart or reload the process that holds the file, or `truncate -s 0` the log if it is a log. Then add rotation with retention, put logs on a separate volume, and alert at 80%.

*Marking: 2 for the cause, 2 for the commands, 1 for the durable fix.*

### C2. `502` with `200 OK` in the app (5)

**Cause:** the proxy in front of the app. A `502` is produced by the gateway, not the application: a read timeout, a connection reset, or a health check failing while the app still answers. The app logs success because it did succeed; the client never received the response.

**Commands:** read the load balancer's access log for the failing window, and compare the balancer idle/read timeout with the slowest endpoint (`curl -w` timings).

**Fix:** raise the timeout or make the slow endpoint asynchronous, and align the health check path and expected status with the app.

*Marking: 2 for the cause, 2 for the commands, 1 for the fix.*

### C3. One-way peering (5)

**Cause:** the route table on one side has no entry for the other VPC's CIDR. Peering is `active` but routing is asymmetric, so one direction works.

**Commands:** `ip route get <db-ip>` on the client, and the route table for the subnet in VPC B.

**Fix:** add the route in the missing direction, then confirm the security group allows the source CIDR or group.

*Marking: 2 for the cause, 2 for the commands, 1 for the fix.*

### C4. TLS failure at 09:00 (5)

**Cause:** the certificate expired. Nothing was deployed because nothing needed to be.

**Commands:** `openssl s_client -connect api.customer.com:443 -servername api.customer.com </dev/null 2>&1 | openssl x509 -noout -dates` and `date -u`.

**Fix:** renew and deploy to every terminating endpoint (load balancer and any instance that terminates TLS). Then automate renewal and alert at 30 and 7 days.

*Marking: 2 for the cause, 2 for the commands, 1 for prevention.*

### C5. Pool exhaustion (5)

**Cause:** `12 × 20 = 240` connections against a limit of 200. The database is idle because the work is queued in the application, waiting for a connection.

**Commands:** `SELECT state, count(*) FROM pg_stat_activity GROUP BY state;` and `SHOW max_connections;`.

**Fix:** bound the pool below `max_connections / instances`, add a pool timeout and `pool_pre_ping`, close connections in `finally`, and put a pooler in front if the instance count grows.

*Marking: 2 for the arithmetic and the cause, 2 for the commands, 1 for the fix.*

---

## Section D — Design

### D1. Network (7)

- **VPC `10.20.0.0/16`** — room for growth without re-addressing, which cannot be fixed later.
- **Two public subnets, `/24` each, in two zones** — the load balancer only.
- **Two private application subnets, `/24` each** — the service, no public addresses.
- **Two private data subnets, `/24` each** — the database, reachable only from the application security group.
- **Route tables:** public → internet gateway; private → NAT gateway for outbound only; data → no internet route.
- **Security groups:** load balancer accepts 443 from the partner's CIDR and the office range; application accepts traffic only from the load balancer group; database accepts 5432 only from the application group.
- **Two zones** satisfy the zone-failure requirement; the database is multi-AZ.

*Marking: 2 for the CIDR plan, 2 for the subnet layout, 2 for the policies, 1 for the zone argument.*

### D2. Identity (6)

- **Humans** authenticate through SSO into a role with MFA; no long-lived keys.
- **Deploy role** assumed by CI, allowed to push an image and update one service, not to change the network.
- **Workload role** attached to the compute, allowed to read its own secret and write its own bucket prefix.
- **Secrets** live in the managed secret store, injected as a file at mode 600, fetched at boot; rotation does not need a rebuild.
- **Refuse:** a long-lived access key in a config file, and a shared admin account. Both are audit findings and both are unnecessary when roles exist.

*Marking: 1 per identity type, 1 for the secret path, 1 for a refusal with a reason.*

### D3. Running it (6)

- **Compute:** two small managed VMs or two container tasks across zones; the customer has no infrastructure team, so the least-operable option that meets the requirement.
- **Backups:** managed snapshots plus point-in-time recovery, 30 days. **RPO 5 minutes** (continuous WAL), **RTO 1 hour**, measured once by a restore drill into a separate instance.
- **Four alerts:** availability from outside, error rate above 1% for 5 minutes, p99 latency above the promise, disk or connections above 85%. Plus certificate expiry as a ticket.
- **First runbook:** "service is down" — check deploy status, check database connections, restart, verify `/readyz`, roll back if the restart does not fix it.

*Marking: 2 for compute with a reason, 2 for RPO/RTO and the drill, 2 for alerts and the runbook.*

### D4. Review (6)

**Risks to raise in writing:**

1. One account for production and staging: a mistake in staging can reach production data. Ask for a second account or, at minimum, separate credentials and a guardrail.
2. No infrastructure team: the runbook and the alerts must be usable by the 40 internal users' support person, or the service will be maintained by nobody.
3. Partner API credentials: the partner's key is a shared secret with a third party; it needs rotation and an audit trail, and it must not be in the repository.

**Cost:** roughly $250–350 per month. The largest line is compute (two instances plus the database), then the load balancer's hourly charge, then storage and snapshots. NAT data is the line that grows without anyone noticing.

**Not in version one:** autoscaling, a second region, a data warehouse, custom dashboards, and a service mesh. Each adds operational surface the customer cannot staff.

*Marking: 2 per risk up to 3, 1 for the cost line, 1 for the not-yet list with a reason.*
