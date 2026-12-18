# 10 · DNS in practice

> DNS is a distributed cache with a 30-year-old user interface. Most of its failures are staleness, not resolution.

## The lookup, step by step

For `api.customer.com`:

1. The application asks the system resolver (`/etc/resolv.conf` names it).
2. The resolver checks `/etc/hosts` and its own cache.
3. If it must, it asks a recursive resolver, which walks from the root, through `.com`, to the customer's nameservers.
4. An answer comes back with a **TTL** — how long anyone may cache it.

Record types you need:

| Type | Meaning | Example |
|---|---|---|
| `A` | IPv4 address | `api → 203.0.113.10` |
| `AAAA` | IPv6 address | `api → 2001:db8::10` |
| `CNAME` | alias to another name | `www → api.customer.com` |
| `MX` | mail server | mail routing |
| `TXT` | arbitrary text | SPF, domain verification |
| `NS` | nameserver for the zone | delegation |
| `SRV` | host and port for a service | some internal discovery |

A `CNAME` cannot coexist with other records at the same name, and cannot be used at the zone apex (`example.com`). That rule breaks a surprising number of "just point it at the load balancer" requests.

## The commands

```bash
dig api.customer.com A +short
dig api.customer.com @1.1.1.1 +short      # ask a specific resolver
dig api.customer.com +trace                # walk the delegation yourself
dig -x 203.0.113.10                        # reverse lookup
dig api.customer.com ANY                   # usually refused; don't rely on it
dig SOA customer.com                       # the zone's serial and TTLs
nslookup api.customer.com                  # old but universal, e.g. on Windows
getent hosts api.customer.com              # what this machine actually uses
```

`+trace` is the teaching tool: it shows each referral. When a customer says "the record is there", `+trace` shows whether the world can see it or only their internal view can.

## TTL, and the day you wish you had lowered it

A record with TTL 3600 stays in caches for an hour after you change it. Migration day, this means: some clients hit the new address, some the old, for up to an hour, and any that hit the old one see a closed port.

The professional move: **lower the TTL to 60 seconds a day before the change, make the change, verify, then raise it again.** Write this into the runbook. It is two days of patience that prevents one hour of an outage you will otherwise explain to a customer.

## The five DNS failures

**1. Stale cache.** The change is correct in the zone and wrong in the resolver. Test with `dig @1.1.1.1` and `dig @8.8.8.8` to see different views. Flush where you can (`systemd-resolve --flush-caches`, `resolvectl flush-caches`).

**2. Split horizon.** Internal clients see `10.42.7.10`; external clients see a public address. A laptop on the VPN gets the internal answer, the office network gets the public one, and a service that "works for me" fails for the customer. Always ask which network the failing client is on.

**3. `/etc/hosts` overriding DNS.** A leftover line from an old debug session. `getent hosts` shows which answer wins. This is the highest-value 10-second check in the whole chapter.

**4. Expired or wrong certificate for the name.** Resolution is fine and TLS fails, because the certificate is for `*.customer.com` and the name is `api.customer-api.com`. `curl -v` names it in one line.

**5. The resolver is unreachable.** `/etc/resolv.conf` points at a server that the network no longer permits (common after a firewall change). Symptom: everything is slow, then timeouts, then nothing. Test with `dig @<resolver> example.com`; if that fails, resolution is the outage, not the application.

There is a sixth, rarer, and nastier: a resolver that responds but returns `SERVFAIL` for one domain because the authoritative nameservers are down. `dig +trace` finds it; nothing else will.

## The reverse zone

Reverse DNS maps an address to a name and is used by mail servers, some log pipelines, and some access policies. In a cloud, the reverse record for a public address is set at the provider, not in your zone. If a partner says "your IP has no PTR record", that is a support ticket with the provider, not a DNS edit.

## Internal names

Large customers use internal zones (`db.internal`, `svc.cluster.local`) served by private resolvers. Two rules keep you sane:

- **Never hardcode IP addresses when a name exists**, because the address will change and the name will not.
- **Never rely on a name that only resolves inside one VPC** without saying so in your map. Cross-VPC access needs a peering plus a resolver rule, which is a change, which is a ticket.

Kubernetes adds one more layer: service names resolve inside the cluster only, and a pod asking for `postgres` gets a `ClusterIP` that may or may not route where you expect. When a Kubernetes service cannot reach a database by name, check whether the name is a cluster service or an external one, and whether the namespace is the one you think.

## A verification habit

Before you declare a name fixed, prove all three:

```bash
dig +short api.customer.com @1.1.1.1     # the public view
getent hosts api.customer.com            # this host's view
curl -sv --max-time 5 https://api.customer.com/healthz 2>&1 | head -20
```

Resolution, local view, and an actual TLS request. Three commands, twenty seconds, and it separates "DNS is wrong" from "DNS is fine and something else is wrong" — which is the only distinction that matters when a customer is waiting.

:::resources
WATCH | DNS Explained | https://www.youtube.com/results?search_query=dns+explained+how+it+works | 25 min; the resolution path, visually
WATCH | dig command tutorial | https://www.youtube.com/results?search_query=dig+command+tutorial | 20 min; every query you will need
READ | Cloudflare Learning — What is DNS? | https://www.cloudflare.com/learning/dns/what-is-dns/ | clear, short, accurate
:::

:::practice "Reproduce all five"
1. Add an `/etc/hosts` entry for a public domain and prove `getent` differs from `dig`.
2. Change a TTL on a domain you own (or watch a real one) and observe cache behaviour with two resolvers.
3. Break `/etc/resolv.conf` in a container and record the exact failure mode of `curl`.
4. Use `dig +trace` on a real domain and follow the delegation from the root.
:::

:::checklist
- I can explain TTL to a customer in two sentences.
- I compare `getent`, `dig`, and `curl` before concluding.
- I know to lower TTLs before a migration.
- I can name split horizon and say why it causes "works for me".
:::
