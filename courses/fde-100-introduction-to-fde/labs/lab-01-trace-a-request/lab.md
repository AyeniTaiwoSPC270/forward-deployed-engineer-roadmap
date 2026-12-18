# Lab 1 — Trace a request end to end

**Time:** 4 hours · **Weight:** 30% of the lab mark · **Due:** Sunday of week 1

## Goal

Take one real URL and document what actually happens between pressing Enter and seeing the
page, using evidence you collected yourself rather than a diagram you copied.

This is the lab where you discover that the five moves in chapter 5 are real, and that each
one fails in its own way.

## What you need

- A browser with developer tools (F12).
- A terminal with `curl` (installed on Windows 10+, macOS and Linux).
- A text editor.
- Your notes folder, `notes/week-01.md`.

You do **not** need Python for this lab.

## The task

Choose a real, working URL. Not `example.com`; something with a login page, images and at
least one API call — a news site, a bank's landing page, an airline. It must be a site you
have no account on and no permission to do anything beyond load.

Create `submission/report.md` with exactly these seven sections.

### 1. The URL

The full URL, and why you chose it.

### 2. DNS

The name, the IP address your machine resolved, and the command you used. Include one sentence
about what would happen if this step returned nothing.

`nslookup example.com` or `dig example.com` will do. Paste the output in a code block.

### 3. The connection

Which port was used and why. What a "connection refused" would have looked like at this
stage, and how it differs from a timeout.

### 4. TLS

The certificate's issuer, its expiry date, and the name it is valid for. From the browser:
the padlock, then "Connection is secure", then the certificate. From the terminal:
`curl -v https://... 2>&1 | grep -A2 "Server certificate"`, or `openssl s_client -connect`.

State what would happen if the certificate expired. One sentence, but be precise about who
sees what: the browser, `curl`, and a Python `requests` call behave differently.

### 5. HTTP

The status code of the first request, three response headers, and their values. Explain what
each of the three tells the client to do.

### 6. Render

The total page weight in MB, the number of requests, and the single slowest request. From the
Network tab: sort by size, then by time.

### 7. Break it

Request a URL on the same site that does not exist. Record the status code, and explain in one
sentence whether the failure came from the site's application or from something in front of
it. Then request a domain that does not resolve, and record the exact browser error.

## Acceptance criteria

Your submission passes when all of these are true:

1. `submission/report.md` exists and contains all seven numbered sections.
2. It contains at least one real IPv4 address and one real TLS expiry date.
3. It contains at least one HTTP status code from a request you made and one from a 404.
4. Every command you ran appears in a code block with its output.
5. Section 7 distinguishes a DNS failure from an HTTP 404 in your own words.
6. No section is copied from a blog post; the evidence is from your own machine.

## How it is marked

| Criterion | Points |
|---|---|
| All seven sections present and specific | 20 |
| DNS and connection evidence accurate and reproduced | 20 |
| TLS section names issuer, expiry and the failure mode | 20 |
| HTTP section explains the three headers correctly | 20 |
| Section 7 correctly separates DNS failure from 404 | 20 |

You need 70 to pass. A section that says "the certificate was valid" without the issuer and
date scores zero: the point is evidence.

## Hint ladder

Use these in order. Do not open `tests/` until you have tried all four.

1. **Nothing resolves.** Check the URL for a typo, then try the same host in a browser.
2. **`curl` says "SSL certificate problem".** You are probably behind a corporate proxy or
   the site uses a certificate your machine does not trust. Try a different site and note it.
3. **The Network tab is empty.** Open it *before* reloading, and ensure "Preserve log" is on.
4. **You cannot find the status code.** The first row in the Network tab is the document;
   its "Status" column is the code. Click it for headers.

## Running the tests

From this folder:

```bash
python -m pytest tests/ -v
```

The tests check structure and evidence, not prose quality. Prose quality is judged in the oral
defence, where you will be asked to explain section 5 without notes.

## What good looks like

A report a stranger could use to reproduce your findings on their own machine, with every
claim traceable to a command they could run. That is also what an incident report looks like,
which is why this is the first lab.
