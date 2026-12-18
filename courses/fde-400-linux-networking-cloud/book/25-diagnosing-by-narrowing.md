# 25 · Diagnosing by narrowing

> A good debugger does not know more than you. They change one thing at a time and write down what they learned.

## The method

Six steps, in order. Skipping step one is why incidents take three times as long.

1. **State the symptom precisely.** "The export button returns 502 after 30 seconds, for all users, since 09:12." Not "it is broken".
2. **State what changed.** Deploys, config, certificates, traffic, a dependency's release, a certificate rotation, a DNS change.
3. **Form two or three hypotheses**, not one. A single hypothesis becomes a belief and you stop looking.
4. **Choose the cheapest discriminating test.** The test whose result splits the remaining hypotheses in half.
5. **Record the result**, including the negative ones.
6. **Repeat** until one hypothesis survives, then fix and verify.

The discipline is in step 4. Testing the most likely hypothesis is slower than testing the one that eliminates the most possibilities.

## The bisections that pay

**Time.** When did it start, exactly? Compare with a timeline of changes. A log line at 09:12:04 and a deploy at 09:11:50 is a fact, not a coincidence.

**Space.** One host or all? One zone or all? One customer or all? If it is one of four instances, the difference between them is the answer. Diff their configs, their packages, their start times.

**Layer.** Machine, wire, platform (chapter 1). Each layer you can prove healthy removes a family of causes.

**Input.** Small request works, large fails → a size limit somewhere. Fast request works, slow fails → a timeout. One user fails → data, not code.

**Version.** Previous release works? Roll back in staging and see. That one test can eliminate an entire category.

## The table you fill in

```
Symptom:       ...
Started:       ...
Scope:         1 host / 1 zone / all
Last change:   ...
Hypotheses:    H1 ... H2 ... H3 ...
Test 1:        ... result ... eliminates H1
Test 2:        ... result ... eliminates H3
Remaining:     H2
Fix:           ...
Verified by:   ...
```

This is a five-minute page that turns panic into work. During incidents, write it in the chat channel so everyone shares one picture instead of four.

## The tools of narrowing

```bash
# what changed on this host recently
find /etc /srv -newermt '-2 hours' -type f 2>/dev/null | head -20
ls -lt /var/log/app/ | head

# when did it start (from logs, per minute)
grep -c 'error' app.log | head
journalctl -u app --since '2028-01-31 08:00' | awk '{print $3}' | cut -c1-5 | uniq -c

# is it one host?
for h in web1 web2 web3; do echo -n "$h "; curl -s -o /dev/null -w '%{http_code}\n' http://$h/healthz; done

# is it the app or the platform?
curl -sv --max-time 5 http://localhost:8000/healthz 2>&1 | tail -5
```

Those four commands cover a remarkable share of real incidents: what changed, when it started, how wide it is, and where the failure is in the stack.

## Traps that cost hours

**Assuming the last change caused it.** It usually did, and sometimes it did not. Check, do not assume; the deploy that hides a slow leak is a classic.

**Chasing the loudest symptom.** A database at 100% CPU may be the victim of an application that lost a cache. Find what changed first.

**Fixing before understanding.** A restart clears the symptom and destroys the evidence. If nobody is harmed by waiting ten minutes, capture the state first: `ps`, `ss`, thread dump, logs, `dmesg`.

**Trusting the dashboard.** Dashboards are computed and can be wrong. The log and the wire are closer to the truth.

**Two changes at once.** Then you cannot tell which one worked, and you may have added a new fault.

## Communicating while you diagnose

Three sentences, repeated every 20–30 minutes:

- What users are experiencing now.
- What I am doing.
- When I will next update.

That is all. It costs a minute and it stops five people from investigating in parallel and making conflicting changes. If you are the incident lead, also name who is doing what, out loud, once.

## After the fix

1. Prove the fix: same test as the symptom, same command, now green. Not "it looks better".
2. Remove the temporary change (the debug flag, the extra instance, the firewall rule you opened).
3. Write the one-paragraph cause and the timeline while it is fresh.
4. Add the test that would have caught it, if there is one.

Step 2 is the one people skip, and temporary firewall rules have a way of becoming permanent.

:::resources
WATCH | How to Debug Anything | https://www.youtube.com/results?search_query=how+to+debug+systematically+engineering | 30 min; hypotheses, bisection, evidence
WATCH | Incident Response Walkthrough | https://www.youtube.com/results?search_query=incident+response+walkthrough+sre | 40 min; a real incident, narrated
READ | Julia Evans — Debugging: you can only debug what you understand | https://jvns.ca/ | short, practical writing on diagnosis
:::

:::practice "Narrow a real fault"
1. Take a broken script or service (break one on purpose) and use the table. Do not skip step 3.
2. For a real incident, write the timeline from logs only, before reading anyone's account.
3. Time how long it takes you to answer "one host or all" on a small system. Reduce that time.
:::

:::checklist
- I state the symptom before I touch anything.
- I hold two or three hypotheses at once.
- I choose tests that eliminate the most.
- I write down negative results.
- I remove temporary changes after the fix.
:::
