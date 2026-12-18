# 26 · Five classic outages, worked

> These five account for most of the infrastructure incidents you will meet. Learn the shape of each and the first three commands for it.

## 1. The disk filled up

**Symptom.** Writes fail. The database refuses connections. Logs stop. Sometimes the app returns 500 with a vague error about a temporary file.

**First commands.**

```bash
df -h
df -i
du -xh --max-depth=1 /var | sort -h | tail -5
sudo lsof +L1 | head
```

**The likely causes**, in order: log files without rotation; a backup written to the same volume; deleted-but-open files; inodes exhausted by millions of small files.

**The quick fix.** Remove or compress the largest safe thing, never a database file. `truncate -s 0 big.log` frees space instantly if a process holds the file open.

**The real fix.** Rotation with retention, a separate volume for logs, a backup target that is not local, and an alert at 80% rather than 95%.

**The lesson.** A percentage is not a trend. Disk at 60% growing 4% a week is a dated incident.

## 2. The certificate expired

**Symptom.** Every client fails at once with a TLS error. `curl` says `certificate has expired`. Browsers may show a warning and let people through, which hides the scale.

**First commands.**

```bash
openssl s_client -connect api.customer.com:443 -servername api.customer.com </dev/null 2>&1 | openssl x509 -noout -dates
date -u
```

**The likely causes.** Renewal automation was never set up; it broke silently months ago; the certificate renewed but the load balancer still serves the old one; the renewal wrote to one instance of two.

**The quick fix.** Renew and deploy. This is why the procedure must exist before the expiry.

**The real fix.** Automate renewal, monitor expiry at 30 and 7 days, and test the renewal path by revoking a staging certificate on purpose.

**The lesson.** This outage is 100% avoidable and happens constantly, usually at a weekend.

## 3. The connection pool ran out

**Symptom.** Requests hang and then fail with `timeout` or `too many connections`. The database is idle, or busy doing nothing. Latency is fine for some requests and infinite for others.

**First commands.**

```sql
SELECT state, count(*) FROM pg_stat_activity GROUP BY state;
SHOW max_connections;
```

```bash
ss -tan state established '( dport = :5432 )' | wc -l
```

**The likely causes.** A new instance of the service with its own pool; a leak where connections are not returned on error; a long-running query holding a connection; a serverless function opening one per invocation.

**The quick fix.** Restart the leaking service to release connections, and raise the limit temporarily if the platform allows.

**The real fix.** A bounded pool with a timeout, `pool_pre_ping`, explicit closing in `finally`, and a pooler in front for many small clients.

**The lesson.** More database is not the fix for an unbounded pool.

## 4. The deploy that broke the world

**Symptom.** Error rate jumps minutes after a deploy. Sometimes the app is fine and one endpoint is not; sometimes it fails at startup on every instance.

**First commands.**

```bash
kubectl rollout history deploy/app
kubectl rollout status deploy/app
journalctl -u app --since '10 min ago' -p err
```

**The likely causes.** A config that assumed an environment; a migration that ran but the code did not expect it; a new dependency that is not installed on the image; an incompatible API change with a client.

**The quick fix.** Roll back. Not "fix forward at 02:00" unless the rollback is impossible.

**The real fix.** A canary or staged rollout with automatic rollback on error rate; migrations that are backwards compatible for one release; a smoke test after deploy that hits the real endpoints.

**The lesson.** Rollback is a feature. If it has not been tested, you do not have one.

## 5. The DNS or routing change

**Symptom.** Works from inside, fails from outside, or the reverse. Or some clients work and some do not, for exactly one hour.

**First commands.**

```bash
dig +short api.customer.com @1.1.1.1
getent hosts api.customer.com
ip route get 10.60.4.8
curl -sv --max-time 5 https://api.customer.com/healthz 2>&1 | head -12
```

**The likely causes.** A record changed with a long TTL; split-horizon making internal and external views differ; a route table missing one direction; a security group changed without the egress side.

**The quick fix.** For DNS, wait out the TTL and confirm from several resolvers. For routing, add the missing route.

**The real fix.** Lower TTLs before changes, keep the four boxes (chapter 9) current, and have a rollback for network changes as well as code.

**The lesson.** "It works for me" is information about your network, not about the bug.

## The shared pattern

All five have the same structure:

1. A change or a limit.
2. A symptom that appears somewhere far from the cause.
3. A first command that narrows fast.
4. A quick mitigation and a different real fix.

The professional difference is not knowing the five stories. It is having the first three commands ready, and separating the mitigation from the fix so the incident ends twice: once for users, once for the cause.

## The drill

Once per term, pick one of these and cause it on a staging system. Fill the disk, expire a certificate, exhaust a pool, deploy a broken image, break a route. Then time yourself from alert to fix, and write the number down.

You cannot learn incident response by reading it. You learn it by doing it where nobody is harmed.

:::resources
WATCH | Postmortem of a Real Outage | https://www.youtube.com/results?search_query=postmortem+outage+analysis+engineering | 40 min; a public incident taken apart
WATCH | Debugging Production Systems | https://www.youtube.com/results?search_query=debugging+production+systems+talk | 45 min; a practitioner working live
READ | The AWS Post-Event Summaries | https://aws.amazon.com/premiumsupport/technology/pes/ | real outages, explained by the provider
:::

:::practice "Cause one, fix one"
1. Fill a disk on a VM and recover it in under five minutes, without losing the largest file.
2. Break a connection pool with a script, prove the symptom, and fix it with a bounded pool.
3. Write the timeline for one public postmortem, with the first three commands you would have run.
:::

:::checklist
- I know the first three commands for each of the five.
- I mitigate before I diagnose, when users are affected.
- I know the difference between the quick fix and the real fix.
- I have caused at least one of these on purpose.
:::
