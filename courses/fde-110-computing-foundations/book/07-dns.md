# DNS: names into numbers

> "It's always DNS" is not a joke about DNS being fragile. It is a joke about DNS being the first thing every request touches, and the last thing anyone checks.

Humans remember names; routers need addresses. DNS is the distributed database in between: a hierarchy of servers, each authoritative for a slice of the namespace, cooperating to answer one question — "what is the address for this name?" — in tens of milliseconds.

When DNS fails, nothing works, and the error messages are unhelpful. When DNS is merely slow, everything is slow, and the symptoms look like a slow application. Learning to read DNS is the highest-leverage diagnostic skill in this book.

## The hierarchy

```
        . (root)
        |
   +----+----+
  com       org        ...   each is a zone, with authoritative servers
   |
 example
   |
  www                    a name inside the zone
```

Resolution happens in two modes:

- **Recursive** — your resolver (the one in your router, ISP, or `1.1.1.1`) does the walking: asks a root server, then the `.com` server, then `example.com`'s authoritative server, and caches the answer.
- **Iterative** — each server returns a referral to the next, and the asker continues.

Your machine only ever talks to a **recursive resolver**. That resolver's cache is why the second lookup of a name is instant, and why a change you made five minutes ago may not be visible yet.

## The records that matter

| Type | Answers | Example |
|---|---|---|
| `A` | IPv4 address | `example.com → 93.184.216.34` |
| `AAAA` | IPv6 address | `example.com → 2606:2800:...` |
| `CNAME` | another name (alias) | `www → example.com` |
| `MX` | mail servers | `example.com → 10 mail.example.com` |
| `TXT` | arbitrary text | SPF, domain verification |
| `NS` | which servers are authoritative | `example.com → ns1.example.com` |

**TTL** (time to live) is how long a resolver may cache an answer, in seconds. A TTL of 300 means changes propagate in about five minutes; 86400 means a day. This is why "DNS propagation" takes as long as it takes: there is no propagation, only caches expiring. Before a migration, engineers lower the TTL a day in advance, then raise it again.

## Reading DNS from the command line

```bash
$ nslookup example.com
Server:  UnKnown
Address:  192.168.1.1

Non-authoritative answer:
Name:    example.com
Addresses:  2606:2800:220:1:248:1893:25c8:1946
            93.184.216.34
```

`Non-authoritative` means the answer came from a cache — normal. `dig` gives the same information with more control, and is the tool to learn if you have it:

```bash
$ dig +short example.com A
93.184.216.34
$ dig +short www.example.com
example.com.
$ dig +trace example.com    # walks the hierarchy; long, and educational
$ dig @1.1.1.1 example.com  # ask a specific resolver
```

`dig @8.8.8.8 name` is the single most useful DNS command: it asks a *different* resolver. If your machine fails but `@1.1.1.1` works, the problem is your local resolver (router, VPN, corporate DNS), not the domain.

## The hosts file, and the override that hides bugs

Before DNS, the operating system checks a local file:

```
# C:\Windows\System32\drivers\etc\hosts  (Windows)
# /etc/hosts                             (Linux, macOS)
127.0.0.1   localhost
127.0.0.1   myapp.local
```

This is how "local development with a real domain name" is faked, and how people accidentally create bugs that only exist on their laptop. If a name resolves to `127.0.0.1` on your machine and to a real server everywhere else, check this file first.

```bash
$ getent hosts myapp.local     # Linux; Git Bash may not support it
$ ping -c 1 myapp.local
```

## The six DNS failures, and what each looks like

| Symptom | Likely cause | First check |
|---|---|---|
| `NXDOMAIN` / "server not found" | name does not exist, or wrong domain | `nslookup name` — typo? |
| Resolves, but to the wrong address | stale cache, or hosts file | `dig @1.1.1.1 name` |
| Works on mobile data, fails on Wi-Fi | local resolver or VPN DNS | `nslookup` on both networks |
| Works in browser, fails in `curl`/Python | proxy settings, or resolver differs | `curl -v`, check `HTTP_PROXY` |
| Everything is slow, then fine | resolver timeouts, then fallback | `dig` timing |
| Internal names fail after connecting to VPN | split-horizon DNS | ask IT for the internal resolver |

Two of those deserve a paragraph.

**The browser is not the network.** Browsers have their own DNS caches, their own proxy settings, and on some systems their own secure DNS (DoH). A browser can reach a name that `curl` cannot, and vice versa. When they disagree, you have learned that the two are not using the same resolver — which is exactly the kind of fact an incident report needs.

**Split-horizon DNS** means the same name resolves differently inside and outside a network: `db.internal` resolves to a private address for employees, and does not exist publicly. This is normal in companies and a common source of "the VPN broke my build" — the build machine is outside, the name is inside.

:::box blue "DNS is the first 20 ms of every request"
Before a single byte of HTTP is sent, the client resolves the name. That lookup can be cached (0 ms), answered locally (1–5 ms), or require a full recursive walk (20–200 ms). On a page with resources from five different domains, that cost multiplies. This is why moving assets to one domain, or using a CDN with a warm cache, is a real optimisation — and why "the site is slow" sometimes means "the DNS is slow".
:::

## TTL, caching, and the migration that goes wrong

The classic incident: a team moves a service to a new server, updates the `A` record, and half the users still reach the old machine for a day. Nothing is broken; the old record is cached, with a TTL of 24 hours, in thousands of resolvers nobody controls.

The professional sequence is:

1. A day before: lower the TTL to 300 seconds and wait for the old TTL to expire.
2. Change the record.
3. Verify with `dig @1.1.1.1` and `dig @8.8.8.8` — two independent caches.
4. Keep the old server running until the TTL has passed everywhere.
5. Raise the TTL back.

This is a five-step procedure that takes two days of patience and prevents a two-day outage. It is also the first example in this programme of a change whose risk is in the *timing*, not the configuration.

## DNS in your own projects

Three practical patterns you will use before Term 2:

- **Local names for local services.** Put `127.0.0.1 api.local` in your hosts file and develop against `http://api.local:8000`, so the URL in your code matches the shape of production.
- **A free subdomain for demos.** Services like `sslip.io` and `nip.io` resolve `192-168-1-42.sslip.io` to that IP, which lets you point a phone at your laptop without editing its hosts file.
- **A real domain, eventually.** A `.dev` or `.com` domain costs about $10–15 a year and is the difference between a demo and a portfolio piece. It is the only purchase this programme recommends.

:::practice "Two resolvers, one name"
Run `nslookup example.com` and `nslookup example.com 1.1.1.1`. Then create a name in your hosts file pointing at `127.0.0.1`, and watch `ping` use it while `dig @1.1.1.1` does not. Explain the difference in one sentence. If you can, you understand the resolution order that every operating system follows: hosts file, cache, resolver.
:::

## The FDE habit

Put the DNS answer in every incident note. Not because DNS is usually the cause, but because it is the cheapest thing to rule out, and because "resolved to the correct address, at this time, from this resolver" is a fact that ends an argument. Chapter 14 turns that instinct into a checklist; here it is enough to know that the first question about any unreachable name is not "is the server down" but "what does the name resolve to, and from where".

TCP is next: the handshake that turns an address into a conversation, and the TLS layer that makes it private.

:::resources
WATCH | DNS: names into numbers — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+dns+names+numbers | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
