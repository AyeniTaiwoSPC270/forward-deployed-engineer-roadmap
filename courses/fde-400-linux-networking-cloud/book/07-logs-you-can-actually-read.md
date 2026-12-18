# 7 · Logs you can actually read

> A log is not for the person who wrote the code. It is for a stranger at 03:00 with no context, and that stranger is usually you.

## Four questions a log must answer

When something goes wrong, four things must be findable:

1. **When** — a timestamp with a timezone.
2. **Where** — service, host, instance.
3. **What** — the event, in a form you can grep.
4. **Which request** — a correlation id, so you can follow one request across services.

A log line that answers all four is worth ten that answer none. `INFO: something happened` is noise. `2028-01-31T02:14:07Z web1 req=8f3c order=9921 error="payment declined" code=402` is evidence.

## Where logs live

| Location | Source | How to read it |
|---|---|---|
| journal | systemd services | `journalctl -u name` |
| `/var/log/syslog`, `/var/log/messages` | system | `less`, `grep` |
| `/var/log/auth.log`, `/var/log/secure` | logins, sudo | `grep -i 'invalid user'` |
| `/var/log/nginx/access.log` | web server | `awk`, `goaccess` |
| application directory | the app's own choice | read the config to find out |

On a container host, the application log may only exist in the journal or in the orchestrator's log store. Asking "where do the logs go?" is a first-hour question, and the answer belongs in your map.

## Rotation

Logs grow. `logrotate` renames, compresses, and deletes on a schedule.

```bash
cat /etc/logrotate.d/app
```

```
/var/log/app/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
    su app app
}
```

The classic bug: `copytruncate` is used for a process that keeps the file open (it copies then truncates, so no restart is needed), but a program that tracks its own offset in the file will skip or duplicate lines after truncation. The alternative is `create` plus a `postrotate` reload:

```
    postrotate
        systemctl reload app > /dev/null 2>&1 || true
    endscript
```

If `df -h` says the disk is full and `du` says it is not, see chapter 3: a deleted file held open by a process.

## Reading a log without drowning

```bash
# the shape of the file
head -3 app.log; wc -l app.log

# error volume per hour
grep -i error app.log | cut -c1-13 | sort | uniq -c

# the first occurrence of anything new
journalctl -u app --since '2 hours ago' | head -40

# what changed just before it broke
journalctl --since '2028-01-31 01:50' --until '2028-01-31 02:20' --no-pager
```

The last one is the highest-value command in this chapter. Take the failure time, look at the window before it, across all units. Deploys, certificate reloads, cron jobs, and OOM kills all appear there.

## Structured logs, and why JSON wins

```json
{"ts":"2028-01-31T02:14:07Z","level":"error","svc":"orders","req":"8f3c","msg":"payment declined","code":402,"ms":118}
```

Now `jq` can answer questions that a regex cannot:

```bash
jq -r 'select(.level=="error") | .msg' app.jsonl | sort | uniq -c | sort -rn | head
jq -r 'select(.ms>1000) | .req' app.jsonl | wc -l
```

Python's `logging` does this with one formatter, or `structlog` does it with less fiddling. Either is fine; what matters is that the fields are stable and named the same way across services, so a query written for one works for all.

## What not to log

Logs leave the machine. They go to a vendor, a shared bucket, a support ticket.

- **Never** passwords, tokens, session cookies, full card numbers, or API keys.
- **Rarely** full request bodies. Redact known secret fields at the logger, not at the reader.
- **Carefully** personal data. On a customer engagement, log retention and location are contract terms.

A redaction function that runs on every structured log call is cheap insurance:

```python
SECRET = {"password", "token", "authorization", "cookie"}

def redact(fields: dict) -> dict:
    return {k: ("***" if k.lower() in SECRET else v) for k, v in fields.items()}
```

Test it. A redaction function with no test is a comment.

## Levels, with a rule

`DEBUG` for developers, `INFO` for events that happened, `WARNING` for something recoverable and interesting, `ERROR` for something that needs a person, `CRITICAL` for "the service cannot work".

The rule: **if nobody would act on it, it is not an error.** A log full of `ERROR: retrying` trains everyone to ignore the level, and then a real error hides in the noise.

Set the level by environment variable, not by editing code, so you can turn on `DEBUG` for ten minutes on one host without a deploy.

## The support trick

When a customer says "it does not work", the answer is not in the log yet. It is in a question: *what did you do, at what time, and what did you see?* Then you search the window. Nine times out of ten the window contains a 401, a 500, or a timeout, and the rest of the conversation is about which.

:::resources
WATCH | Linux Log Files and journalctl | https://www.youtube.com/results?search_query=linux+log+files+journalctl+explained | 30 min; where logs go and how to query them
WATCH | Structured Logging in Python | https://www.youtube.com/results?search_query=structured+logging+python+json | 20 min; fields instead of sentences
READ | Google SRE Book — Monitoring Distributed Systems | https://sre.google/sre-book/monitoring-distributed-systems/ | the reasoning behind what is worth a signal
:::

:::practice "Thirty minutes of evidence"
1. Take any log file on your machine. Produce: error count per hour, top five messages, and the busiest minute.
2. Add a correlation id to a small script's log lines and follow one request from start to finish with `grep`.
3. Write a redaction function and a test proving a password never reaches the log line.
:::

:::checklist
- I know where each kind of log lives on the hosts I use.
- I can find the window before a failure and read it.
- My logs are structured, timed in UTC, and correlated.
- My logs contain no secrets, and I tested that claim.
:::
