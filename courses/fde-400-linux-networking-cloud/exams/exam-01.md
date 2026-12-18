# FDE-400 — Linux, Networking & Cloud

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. Show arithmetic with units. A number without units earns no mark. Where a question asks for commands, give the exact command and say what its output would prove.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the three layers of a production failure and the order you check them in. Give one command per layer and say what each command proves.

**A2.** Explain the kernel's permission check order, and why a file `----rw----` owned by you is unreadable by you. What is the correct fix for a shared team directory, and why is `chmod 777` not it?

**A3.** Distinguish `Connection refused` from `timed out` at the TCP level. What does each imply about the network and the process, and which one does a silent firewall drop produce?

**A4.** A security group is stateful and has no deny rule. Explain both facts and give one operational consequence of each.

**A5.** Explain what a backup's RPO and RTO are, and why a restore that has never been tested is not a backup. Name the two chain failures that ruin restores.

**A6.** Why does an alert need a consequence and a first action in its text? Give a bad alert and a good one for the same condition.

---

## Section B — Applied (25 marks)

**B1.** (5 marks) A VPC is `10.42.0.0/16`. You must divide it into `/20` subnets.
(a) How many `/20` subnets fit? (b) How many usable addresses does each have in a cloud that reserves five? (c) Which subnet contains `10.42.7.19`? (d) Give the network and broadcast address of that subnet.

**B2.** (5 marks) A data volume is 500 GB with 320 GB used and grows 6 GB per day.
(a) How many days until it is full? (b) How many days until it crosses an 80% alert? (c) The team adds 200 GB. Recompute (a). (d) State one reason a single percentage is not a forecast.

**B3.** (5 marks) A client retries with base 0.5 s, cap 30 s, no jitter.
(a) Give the delay for attempts 1 to 8. (b) How many retries fit inside a 20 s deadline? (c) Why is jitter added, and what does it prevent? (d) Which statuses would you retry, and which would you not?

**B4.** (5 marks) A file is `-rw-r-----`, owned `app:app` (uid 1000, gid 1000). User `bob` is uid 1002, gid 1002, with supplementary group 1000.
(a) May bob read it? May he write it? Show the check order. (b) A second file is `-------rw-`, owned by bob. May bob read it? Explain. (c) What mode and group setting would you use for a directory shared by a team?

**B5.** (5 marks) An account has 12 unattached 100 GB volumes at $0.08 per GB-month, 3 idle instances at $0.096 per hour, and pulls a 1 GB container image on 50 boots a day through a NAT gateway at $0.045 per GB (730 hours per month, 30 days).
(a) Cost of the volumes per month. (b) Cost of the instances. (c) NAT data cost. (d) Total, and the one change you would make first.

---

## Section C — Diagnosis (25 marks)

For each: state the most likely cause, the first two commands you would run, and the fix. 5 marks each.

**C1.** `df -h` reports 100% on `/var`. `du -xh --max-depth=1 /var` accounts for only 40% of the volume. The application is still running and writing errors.

**C2.** Users see `502` from the load balancer. The application log shows `200 OK` for every request in the same window. The application is healthy on all three instances.

**C3.** A new service in VPC A cannot reach a database in VPC B. From VPC B, the same service can reach VPC A. The peering connection shows `active`.

**C4.** At 09:00 every client of `api.customer.com` fails. `curl` reports a TLS error. Browsers show a warning but some users click through. Nothing was deployed.

**C5.** Requests hang for 30 seconds and then fail. The database CPU is 8%. `SHOW max_connections` is 200. The service has 12 instances, each with a 20-connection pool.

---

## Section D — Design (25 marks)

A customer runs a small inventory service for 40 internal users and one partner API. They have one cloud account, no infrastructure team, and a security review before go-live. The service must survive the loss of one availability zone, keep 30 days of point-in-time database recovery, and cost under $400 a month. They will operate it themselves after you leave.

**D1.** (7 marks) Network: the VPC CIDR, the subnets and their purpose, the route tables, and where the load balancer, application and database sit. Justify each choice in one line.

**D2.** (6 marks) Identity: the identities involved (human, deploy, workload), what each may do, and how secrets reach the application. Name one thing you would refuse to create and why.

**D3.** (6 marks) Running it: compute choice, backup and restore plan with RPO and RTO, the four alerts, and the runbook you would write first.

**D4.** (6 marks) Review: the three risks you would raise in writing before go-live, the cost estimate with its largest line, and what you would deliberately not build in version one.

---

*End of paper. Total 100 marks. Pass 70.*
