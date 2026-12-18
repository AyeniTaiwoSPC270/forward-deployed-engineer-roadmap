# Model answers

> Mark in whole marks only. Where an answer is defensible but differs from this book, award the marks and note the difference — the exam tests understanding, not memorisation.

## Section A (20 marks, 2 each)

**A1.** Listen, build, deploy, teach. Listen: requirements you did not hear are requirements you will get wrong. Build: a design nobody can see cannot be criticised. Deploy: software that is not in the customer's environment has not delivered anything. Teach: if nobody can use it after you leave, the work dies. *Award 2 for all four verbs and one reason each; 1 for four verbs and vague reasons; 0 for fewer than four.*

**A2.** "Who does this today, and how long does it take them?" (or: "show me your screen and do it while narrating"). The point: "slow" is a symptom, and the time is being spent somewhere specific — usually in a step nobody would guess. *2 for a question about the workflow or the person; 1 for "what do you mean by slow" alone.*

**A3.** A program is a file of instructions; a process is that program loaded into memory and running, with a PID, state and resources. *2 for both halves; 1 for "a program that is running" without the file/loaded distinction.*

**A4.** Because RAM holds everything currently running, and those three things together want more than 4 GB; when memory runs out the operating system swaps to disk and the machine becomes unusable. *2 if it names memory pressure or swapping.*

**A5.** DNS translates a hostname into an IP address. On failure the browser reports the server could not be found ("DNS_PROBE_FINISHED_NXDOMAIN", "server not found"), not a timeout and not a 404. *2 for translation plus the name-resolution error; 1 for translation only.*

**A6.** A closed port produces a hang and then a timeout ("connection timed out", `curl: (28)`); a wrong password produces a fast `401` or "invalid credentials". One never reaches the application; the other does. *2 for timeout-versus-response; 1 for "it fails" with no distinction.*

**A7.** `401` means not authenticated — no valid credentials supplied. `403` means authenticated but not permitted. *2 for both; 1 for `403` alone.*

**A8.** Syntax (parse), runtime (exception), logic. Logic errors have no message. *2 for all three and the correct attribution; 1 for two of three.*

**A9.** stdout carries normal output; stderr carries errors and diagnostics. Mixed together, a log cannot be filtered for failures, and an error can be hidden among progress messages (or break a pipeline that parses stdout). *2 for the distinction plus one concrete consequence.*

**A10.** Binary floating point cannot represent most decimal fractions exactly, so arithmetic drifts: `0.1 + 0.2 != 0.3`. Money should be integer minor units (kobo, cents) or `Decimal`. *2 for the example plus the fix; 1 for either alone.*

## Section B (25 marks)

**B1. 8 marks.** DNS (name → IP; failure: name not resolved) · TCP (open connection to port 443; failure: refused or timeout) · TLS (certificate and shared key; failure: expired or untrusted certificate) · HTTP (request and response; failure: 4xx/5xx) · Render (parse HTML, fetch assets, paint; failure: broken CSS or a JS exception). *2 marks per stage with its failure: 1 for the stage, 1 for a correct failure. Cap at 8.*

**B2. 6 marks.** Two of: (a) the certificate expired — browsers with a cached session or an open tab may keep showing content until reload; `curl` and `requests` fail immediately. (b) The certificate is valid for a different hostname (`www` vs bare domain) — a browser that followed a redirect may still load, while direct API calls fail. (c) A corporate proxy or antivirus re-signs traffic with its own root — the browser trusts it, a Python client does not. (d) Mixed content: the page is HTTPS but loads some resources over HTTP, so "the site loads" while parts are blocked. *3 marks each, awarded for naming the situation and who notices.*

**B3. 6 marks.** Any correct examples: syntax — missing bracket, caught before anything ran, found by the caret and the parse error; runtime — `KeyError` on a missing column, found by reading the traceback bottom-up; logic — a summary that omits rejected rows but reports the full count, found by comparing with a hand calculation or a test. *2 per kind, 1 for the example and 1 for how it was found.*

**B4. 5 marks.** Because a crash stops the process and someone investigates; a plausible wrong number is copied into a decision — an order, a tax filing, a stock purchase — and the error is discovered later or never. The reader trusts a report that looks well-formed. *Award 5 for the decision-consequence link; 3 for "wrong data is bad" without the mechanism.*

## Section C (20 marks, 5 each)

**C1.** DNS or network path: the site resolves and connects on mobile data but not on the current network, so suspect the local resolver, a captive portal, or a proxy. First action: `nslookup <host>` and then `curl -v` on the same machine. *5 if the stage is DNS/local network and the action matches; 3 for "network problem" with a reasonable command.*

**C2.** Application or HTTP layer: the page and template rendered, but the data was not passed or the API call failed silently and a fallback was shown. First action: the Network tab, looking for the data request and its status; then the server log for that request. *5 for application/data with a data-request check; 3 for "backend bug" only.*

**C3.** The proxy or load balancer reached the backend and got no valid response: process down, crashed, or not listening. First action: check whether the backend process is running and whether the health endpoint answers locally. *5 for load balancer/backend with a liveness check; 3 for "server error".*

**C4.** TLS trust store: Python's `certifi` bundle does not include the corporate or self-signed root that the operating system trust store has. First action: inspect the chain (`openssl s_client -connect host:443`) and either add the root explicitly or use the system store. *5 for trust store with inspection; 3 for "certificate issue" with `verify=False` (which is not a fix — note it).*

## Section D (20 marks)

**D1. 4 marks.** `totals()` returns a dict; iterating over a dict yields its **keys**, so `for day, total in totals(rows)` tries to unpack a string key into two names. It raises `ValueError: too many values to unpack` unless every date happens to be exactly two characters. Fix: `.items()`. *4 for keys-versus-items with the unpacking consequence; 2 for "needs .items()" only.*

**D2. 4 marks.** `ValueError: could not convert string to float: ''`, raised inside `totals` on the line `result[row["date"]] += int(row["qty"]) * float(row["unit_price"])`. *2 for `ValueError`, 2 for the correct line.*

**D3. 6 marks.**

```python
for day, total in sorted(totals(rows).items()):
    print(day, total)
```

*3 for `.items()`, 3 for sorting. A `sorted(totals(rows).items())` one-liner earns full marks.*

**D4. 6 marks.** `list(csv.DictReader(fh))` materialises the entire file in memory; 400,000 rows of dicts will exceed 2 GB. Change `load` to a generator (`yield` each row) and process rows one at a time. *3 for naming the `list(...)` line, 3 for streaming/generator.*

## Section E (15 marks)

**E1. 10 marks.**

```python
def daily_summary(rows):
    from collections import defaultdict
    acc = defaultdict(lambda: [0, 0.0])
    for row in rows:
        try:
            qty = int(row["qty"])
            price = float(row["unit_price"])
        except (KeyError, ValueError):
            continue
        if qty <= 0 or price <= 0:
            continue
        acc[row["date"]][0] += 1
        acc[row["date"]][1] += qty * price
    return [(day, n, rev) for day, (n, rev) in sorted(acc.items())]
```

*Marks: conversion guard 3, positivity rule 2, accumulation 2, ordering and return shape 3. A version that raises on bad rows scores at most 4.*

**E2. 5 marks.**

```python
def test_daily_summary_skips_zero_and_sums():
    rows = [
        {"date": "2026-11-23", "qty": "3", "unit_price": "1500"},
        {"date": "2026-11-23", "qty": "0", "unit_price": "900"},
    ]
    assert daily_summary(rows) == [("2026-11-23", 1, 4500.0)]
```

*3 for the zero-row assertion, 2 for asserting the revenue on the same call. A test that only checks length scores 2.*

## Grade boundaries

| Score | Meaning |
|---|---|
| 85–100 | You can start FDE-105 with confidence; reread chapter 6 anyway |
| 70–84 | Pass. Note every question you lost marks on; those are your week-4 revision list |
| 55–69 | Resit after rereading chapters 4–7 and redoing Lab 2. This is normal, not a verdict |
| Below 55 | Do not start FDE-105 yet. Spend one week on chapters 5–7 and Lab 3, then resit |
