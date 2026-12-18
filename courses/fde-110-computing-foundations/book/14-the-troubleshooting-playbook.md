# The troubleshooting playbook

> Diagnosis is not intuition. It is an ordered list of questions, each with a command, each eliminating a layer. The order is what makes it fast.

Every engineer eventually develops a routine. This chapter is the routine, written down, so you can use it before you have earned it. It works for a laptop, a server, an API, a page, and a customer's "nothing works".

## The four rules

**1. Reproduce before you theorise.** A problem you cannot reproduce is a problem you cannot verify a fix for. Get the exact URL, the exact time, the exact user, the exact error text — a screenshot if you can.

**2. Divide the space in half.** Every test should eliminate roughly half the remaining possibilities. "Is it DNS or is it the app?" eliminates the entire network stack or the entire application in one command.

**3. Change one thing at a time.** Two changes and a working system teach you nothing about which one mattered. This is slower for ten minutes and much faster for an hour.

**4. Write down what you find, as you find it.** Timestamps, commands, outputs. The incident note is not bureaucracy; it is how the next person — including you tomorrow — avoids repeating the search.

## The ladder

Work top to bottom, stop at the first failure:

```
0. Is it real?          reproduce, read the exact error
1. Name                 does the name resolve, from here, now?
2. Reachability         can you reach the address and port?
3. Trust                is TLS valid, for this name, from this client?
4. Protocol             what status and body came back?
5. Application          what do the server's logs say for that request?
6. Resources            cpu, memory, disk, connections — which is saturated?
7. Client               cache, extension, proxy, old version?
8. Change               what changed in the last 24 hours?
```

Step 8 is last because it is the most seductive: "what changed" feels like the answer, and it is often a coincidence. Do the ladder first, then check the change log — and check it properly, including dependency updates, certificate renewals and DNS TTLs.

## The commands, by rung

```bash
# 0. Is it real
curl -i <url>                      # the actual response, not the browser's rendering
curl -v <url> 2>&1 | head -30      # the handshake, the request, the response

# 1. Name
nslookup <host>
dig +short <host> @1.1.1.1         # a second opinion from another resolver

# 2. Reachability
ping -c 3 <host>
curl -v --connect-timeout 5 telnet://<host>:<port>   # or: nc -vz <host> <port>

# 3. Trust
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates

# 4. Protocol
curl -i -H 'Accept: application/json' <url> | sed -n '1,20p'

# 5. Application
ssh <server> 'tail -n 100 /var/log/<app>.log'
ssh <server> 'journalctl -u <service> --since "10 min ago"'

# 6. Resources
ssh <server> 'uptime; free -h; df -h; ss -s'

# 7. Client
# a private window, cache disabled, and a different device
```

That is the entire toolkit for the first hour of almost any incident. Everything else is refinement.

## The timing table

`curl -w` turns a vague complaint into a number per phase. Keep this in your notes:

```bash
curl -s -o /dev/null -w \
'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' \
  https://example.com
```

| Largest phase | Means | Look at |
|---|---|---|
| `dns` | resolver slow or failing | local resolver, VPN, TTL |
| `connect` | TCP handshake slow or blocked | firewall, distance, wrong IP |
| `tls - connect` | TLS handshake expensive | certificate chain size, distance, CPU |
| `ttfb - tls` | server thinking | application logs, database |
| `total - ttfb` | transfer | payload size, bandwidth, compression |

One line, five possible diagnoses. This is the highest-value command in the book.

## Three worked incidents

### Incident 1 — "The dashboard is slow since Monday"

Reproduce: it is slow for the customer, fast for you. Divide: does it start slow or get slow? It starts fast and becomes slow after a minute, which suggests a resource that fills up rather than a slow request.

Ladder: names fine, reachability fine, TLS fine, 200s with normal bodies. Resources on their server: `free -h` shows 3.8 of 4 GB used and swap in use; `uptime` shows load 12 on 4 cores. Application logs show nothing wrong. Conclusion: the reporting job and the dashboard share a 4 GB VM, and the job's working set has grown with the data. Fix: move the job to a schedule with a memory cap, or give it its own 2 GB. Note in the ticket: **the dashboard did not slow down; the machine ran out of memory**.

### Incident 2 — "The API works in Postman, fails in the app"

Reproduce: the app's error is a CORS message. Divide: `curl -i` shows the endpoint returns 200 with no `Access-Control-Allow-Origin`. So the endpoint is fine; the browser is enforcing a policy the server never satisfies.

Ladder: steps 0–4 all pass. Step 5: the server never sends the header because nobody configured it. Step 7: the browser blocks the read, and the console says so. Conclusion: the fix is a server-side header (`Access-Control-Allow-Origin: https://app.example.com`, plus `Vary: Origin`), not a frontend change. Note: **"CORS error" is a server configuration bug reported by the client**.

### Incident 3 — "The nightly report is empty"

Reproduce: run the script by hand, as the same user, from the same directory. It works. Divide: the difference between your run and cron's is the environment.

Ladder: step 5 (application) shows `report generated: 0 rows` in the log; the source file exists but is 0 bytes. Step 8: the upstream export started failing at 02:00 because its token expired; the report script faithfully reported nothing. Conclusion: two bugs, one cause — no check on input size, and no alert on a zero-row result. Note: **a job that succeeds on empty input is a job that hides failures**.

## Writing the incident note

Four fields, no prose:

```
Symptom:   what the user sees, in their words
Scope:     who and what is affected, and what is not
Cause:     the mechanism, once known ("not yet known" is allowed early)
Next:      the next action and the time you will report again
```

The "scope" line is the one customers care about most, and the one beginners omit. "The report is empty; no data was lost; other reports are unaffected" is worth more than a paragraph of apology.

## The anti-patterns

Five habits that make debugging slow, all common:

1. **Changing several things and reloading.** You learn nothing and you cannot roll back.
2. **Debugging in production without a hypothesis.** Read-only first: logs, metrics, one `curl`.
3. **Trusting the dashboard.** A metric that says "healthy" while users fail is a broken metric, and finding that out is part of the incident.
4. **Restarting before capturing evidence.** The restart destroys the state that explains the crash. Copy the log first.
5. **Fixing the symptom the customer named.** They said "slow"; the machine is out of disk; the two are related but not the same, and the fix is the disk.

:::box blue "The 10-minute rule"
If ten minutes of the ladder has not produced a hypothesis, stop and ask for help — with the four-part question from FDE-105: what I expected, what happened, what I tried, what I think it is. A colleague with context will often see it in a minute, and the cost of asking is far lower than the cost of an hour of guessing.
:::

## Practice, deliberately

The ladder is a skill, and skills need reps. Three cheap ones:

- Break your own static site: rename `index.html`, then diagnose from a phone. You will meet a 404 and learn that the server is fine.
- Point a hosts-file entry at the wrong IP and diagnose the "site down" from the browser. You will meet a timeout.
- Run `python -m http.server` and kill it while a page is loading. You will meet a connection reset, and you will recognise it next time.

Each one costs two minutes and installs a pattern. That is the whole method: small, safe failures, deliberately caused, diagnosed in order.

The appendix that follows is the reference version of this chapter — the numbers, the ladder and the vocabulary on two pages. Print it.

:::resources
WATCH | The troubleshooting playbook — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+troubleshooting+playbook | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
